from copy import deepcopy
import pytest
from amaply_api.kpi_calc import calculate_kpis
from amaply_api.routers import kpis
from support_rodrigo import Env


def allocation(identifier="a1", **changes):
    return {"_id":identifier,"amap_id":"amap-1","period_id":"period","producer_id":"p1",
        "coproducer_id":"c1","delivery_date":"2026-12-01","collection_point":"Porto",
        "expected_quantity":"2.5","agreed_unit_price":{"amount":"2.35","currency":"EUR"},
        "status":"active",**changes}


def test_values_round_per_line_and_average_distinct_members():
    a=allocation()
    b=allocation("a2",coproducer_id="c2")
    c=allocation("a3",delivery_date="2026-12-08")
    snapshot=deepcopy([a,b,c])
    result=calculate_kpis([a,b,c],[{**a,"actual_quantity":"3.125"},{**b,"actual_quantity":"0"}])
    total=result['summary'][0]
    assert total['subscribed_value']=='17.64'
    assert total['average_subscribed_value']=='8.82'
    assert total['delivered_value']=='7.34'
    assert total['coproducer_count']==2
    assert total['unrecorded_count']==1
    assert total['recorded_count']==2
    assert len(result['deliveries'])==2
    assert [a,b,c]==snapshot


def test_no_data_and_delivery_only_have_no_fabricated_average():
    assert calculate_kpis([],[])=={key:[] for key in ('summary','deliveries','producers','producer_deliveries')}
    result=calculate_kpis([],[{**allocation(),"actual_quantity":"0"}])['summary'][0]
    assert result['average_subscribed_value'] is None
    assert result['delivered_value']=='0.00'


def test_producers_locations_and_currencies_do_not_mix():
    rows=[allocation(),allocation('a2',producer_id='p2',collection_point='Other'),
        allocation('a3',agreed_unit_price={'amount':'1','currency':'USD'})]
    result=calculate_kpis(rows,[])
    assert len(result['summary'])==2
    assert len(result['producer_deliveries'])==3
    assert result['summary'][0]['currency']=='EUR'
    assert result['summary'][0]['average_subscribed_value']=='11.76'


@pytest.mark.parametrize('quantity',['-1','NaN','Infinity'])
def test_invalid_source_is_not_silently_counted(quantity):
    with pytest.raises(ValueError):
        calculate_kpis([allocation(expected_quantity=quantity)],[])


@pytest.fixture
def env(monkeypatch):
    e=Env(monkeypatch)
    monkeypatch.setattr(kpis,'get_db',lambda:e.db)
    e.app.include_router(kpis.router,prefix='/api')
    e.login('coordinator','manager')
    return e


def test_api_is_scoped_read_only_and_excludes_cancelled_subscriptions(env):
    period=env.add_period()
    source=allocation(period_id=period)
    env.run(env.db.subscription_allocations.insert_many([source,allocation('foreign',amap_id='other',period_id=period),allocation('cancelled',status='cancelled',period_id=period)]))
    result=env.client.get('/api/kpis',params={'period_id':period})
    assert result.status_code==200
    assert result.json()['summary'][0]['allocation_count']==1
    assert env.run(env.db.deliveries.count_documents({}))==0
    assert env.run(env.db.settlements.count_documents({}))==0
    assert env.client.get('/api/kpis',params={'period_id':env.add_period(amap='other')}).status_code==404
    assert env.client.get('/api/kpis',params={'period_id':'invalid'}).status_code==404
    assert env.client.get('/api/kpis').status_code==422


@pytest.mark.parametrize('role',['producer','coproducer'])
def test_nonmanagers_are_rejected(env,role):
    env.login(role,'member')
    assert env.client.get('/api/kpis',params={'period_id':'anything'}).status_code==403


def test_authentication_required(env):
    env.app.dependency_overrides.clear()
    assert env.client.get('/api/kpis',params={'period_id':'anything'}).status_code==401


def test_bad_data_yields_clear_error(env):
    period=env.add_period()
    env.run(env.db.subscription_allocations.insert_one(allocation(period_id=period,expected_quantity='NaN')))
    assert env.client.get('/api/kpis',params={'period_id':period}).json()=={'detail':'invalid_kpi_data'}
