"""party_role: role of a user in settlements of one AMAP, from memberships only."""
from amaply_api.routers.billing import party_role


def test_single_role():
    doc = {"memberships": [{"amap_id": "a1", "roles": ["producer"]}]}
    assert party_role(doc, "a1") == "producer"


def test_role_depends_on_the_amap():
    doc = {"memberships": [{"amap_id": "a1", "roles": ["producer"]},
                           {"amap_id": "a2", "roles": ["coproducer"]}]}
    assert party_role(doc, "a1") == "producer"
    assert party_role(doc, "a2") == "coproducer"


def test_both_roles_listed_as_coproducer():
    doc = {"memberships": [{"amap_id": "a1", "roles": ["producer", "coproducer"]}]}
    assert party_role(doc, "a1") == "coproducer"
