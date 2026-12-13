"""Opt-in live Atlas verification; never part of ordinary pytest collection.

Run from app/backend: python tests/atlas_bendik.py [--browser]
Requires DB_NAME=amaply_bendik_test. Creates a unique test AMAP/users, exercises
real login and US1 -> US3 -> US4 -> US6 -> US7 APIs, and removes only its own
documents/images in finally. --browser requires Vite on 5173 and free port 8000.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from datetime import datetime, timedelta, timezone
from io import BytesIO
import secrets
from uuid import uuid4
from PIL import Image
from pymongo import MongoClient
from fastapi.testclient import TestClient
from amaply_api.config import settings
from amaply_api.main import app
from amaply_api.security import hash_password
from amaply_api.routers.catalogue import IMAGES


def browser_check(email,password):
    import socket,subprocess,time
    from urllib.request import urlopen
    from playwright.sync_api import sync_playwright,expect
    with socket.socket() as sock:
        if sock.connect_ex(('127.0.0.1',8000))==0:
            raise RuntimeError('Port 8000 must be free for browser verification')
    server=subprocess.Popen([sys.executable,'-m','uvicorn','amaply_api.main:app','--host','127.0.0.1','--port','8000'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(100):
            try:
                urlopen('http://127.0.0.1:8000/openapi.json').close();break
            except OSError: time.sleep(.1)
        else: raise RuntimeError('Verification API did not start')
        with sync_playwright() as pw:
            browser=pw.chromium.launch()
            page=browser.new_page(viewport={'width':1280,'height':900},reduced_motion='reduce')
            errors=[]
            page.on('pageerror',lambda e: errors.append(str(e)))
            page.goto('http://127.0.0.1:5173/kpis')
            page.locator('input[type=email]').fill(email)
            page.locator('input[type=password]').fill(password)
            page.get_by_role('button',name='Sign in',exact=True).click()
            expect(page.locator('article').first).to_contain_text('7.34')
            expect(page.locator('article').first).to_contain_text('5.88')
            screenshots=Path(__file__).resolve().parents[3]/'docs/sprint1/screenshots'
            screenshots.mkdir(parents=True,exist_ok=True)
            page.screenshot(path=str(screenshots/'us7-atlas.en.png'),full_page=True)
            page.set_viewport_size({'width':360,'height':800})
            page.get_by_role('button',name='PT',exact=True).click()
            expect(page.get_by_role('heading',name='Totais do período')).to_be_visible()
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
            page.screenshot(path=str(screenshots/'us7-atlas-mobile.pt.png'),full_page=True)
            assert not errors,errors
            browser.close()
            print('Atlas browser check passed: real login, KPI values, EN/PT, 360px, no page errors.')
    finally:
        server.terminate();server.wait(timeout=10)


def check():
    if settings.db_name!='amaply_bendik_test':
        raise RuntimeError('This opt-in check only runs against amaply_bendik_test')
    tag='verify-'+uuid4().hex
    password=secrets.token_urlsafe(24)
    ids=[]
    image=None
    before={p.name for p in IMAGES.glob('*.webp')}
    with MongoClient(settings.mongo_url,serverSelectionTimeoutMS=10000) as mongo:
        db=mongo[settings.db_name]
        try:
            accounts={}
            for role in ('coordinator','producer','coproducer'):
                email=f'{tag}-{role}@example.com'
                oid=db.users.insert_one({'email':email,'name':'Atlas test '+role,'role':role,'amap_id':tag,
                    'password_hash':hash_password(password)}).inserted_id
                ids.append(oid);accounts[role]=email
            with TestClient(app) as client:
                def call(method,path,role='producer',**kwargs):
                    response=client.request(method,'/api'+path,headers=headers[role],**kwargs)
                    assert response.status_code in (200,201,204),f'{method} {path}: {response.status_code}'
                    return response.json() if response.status_code!=204 else None
                headers={}
                for role,email in accounts.items():
                    response=client.post('/api/auth/login',json={'email':email,'password':password})
                    assert response.status_code==200
                    headers[role]={'Authorization':'Bearer '+response.json()['access_token']}
                output=BytesIO()
                Image.new('RGB',(16,16),tuple(secrets.randbelow(256) for _ in range(3))).save(output,'PNG')
                uploaded=call('POST','/catalogue/images',content=output.getvalue())
                image=IMAGES/uploaded['image_path'].rsplit('/',1)[1]
                product=call('POST','/catalogue',json={'kind':'simple','name':'Atlas carrots','description':'Disposable live verification fixture',
                    'image_path':uploaded['image_path'],'delivery_unit':'kg','reference_price':{'amount':'2.35','currency':'EUR'},'components':[]})
                call('POST','/catalogue',json={'kind':'composite','name':'Atlas basket','description':'Disposable composite',
                    'image_path':uploaded['image_path'],'delivery_unit':'basket','reference_price':{'amount':'15','currency':'EUR'},
                    'components':[{'product_id':product['id'],'quantity':'1.5','unit':'kg'}]})
                today=datetime.now(timezone.utc).date()
                period=call('POST','/periods','coordinator',json={'name':'Atlas verification period','start_date':str(today-timedelta(days=1)),
                    'end_date':str(today+timedelta(days=7)),'delivery_dates':[str(today)]})
                offer=call('POST','/offers',json={'period_id':period['id'],'collection_point':'Atlas test point',
                    'items':[{'product_id':product['id'],'product_version':1,'delivery_dates':[str(today)]}],
                    'payment_methods':['transfer'],'installment_options':[1]})
                call('PATCH','/catalogue/'+product['id'],json={'expected_version':1,'reference_price':{'amount':'9.99','currency':'EUR'}})
                call('POST','/subscriptions','coproducer',json={'offer_id':offer['id'],
                    'lines':[{'product_id':product['id'],'deliveries':[{'delivery_date':str(today),'quantity':'2.5'}]}],
                    'payment':{'method':'transfer','installments':1}})
                allocation=call('GET','/deliveries')['items'][0]['allocation']
                assert allocation['agreed_unit_price']['amount']=='2.35'
                first=call('PUT','/deliveries/'+allocation['id'],json={'actual_quantity':'3.125'})
                assert first['notification_pending'] is False
                call('PUT','/deliveries/'+allocation['id'],json={'actual_quantity':'3.125'})
                result=call('GET','/kpis?period_id='+period['id'],'coordinator')
                row=result['summary'][0]
                assert row['delivered_value']=='7.34' and row['subscribed_value']=='5.88'
                assert row['average_subscribed_value']=='5.88' and row['recorded_count']==1
                assert db.deliveries.count_documents({'amap_id':tag})==1
                assert client.get('/api/kpis',params={'period_id':period['id']},headers=headers['producer']).status_code==403
                print('Live Atlas flow passed: real login, US1 simple/composite/edit, offer snapshot, subscription, US6 delivery/retry and US7 exact values/access.')
            if '--browser' in sys.argv:
                browser_check(accounts['coordinator'],password)
        finally:
            for collection in ('products','periods','offers','subscriptions','subscription_allocations','deliveries'):
                db[collection].delete_many({'amap_id':tag})
                assert db[collection].count_documents({'amap_id':tag})==0
            db.notifications.delete_many({'user_id':{'$in':[str(i) for i in ids]}})
            db.users.delete_many({'_id':{'$in':ids}})
            if image and image.name not in before:
                assert image.parent.resolve()==IMAGES.resolve()
                image.unlink(missing_ok=True)
            print('Removed only this run\'s temporary documents and image; database/indexes retained.')


if __name__=='__main__':
    check()
