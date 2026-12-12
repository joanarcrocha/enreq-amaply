"""Active AMAP / role resolution (SRS FR-02 several roles, FR-03 several AMAPs)."""

import pytest
from fastapi import HTTPException

from amaply_api.deps import members_filter, memberships_of, resolve_context, roles_in

MEMBERSHIPS = [
    {"amap_id": "amap-porto", "roles": ["producer", "coordinator"]},
    {"amap_id": "amap-braga", "roles": ["coproducer"]},
]


def test_default_context_is_first_amap_and_role():
    assert resolve_context(MEMBERSHIPS, None, None) == ("amap-porto", "producer")


def test_second_role_in_same_amap():
    assert resolve_context(MEMBERSHIPS, "amap-porto", "coordinator") == ("amap-porto", "coordinator")


def test_other_amap_defaults_to_its_role():
    assert resolve_context(MEMBERSHIPS, "amap-braga", None) == ("amap-braga", "coproducer")


@pytest.mark.parametrize("amap, role", [("amap-lisboa", None), ("amap-braga", "producer"), ("amap-porto", "coproducer")])
def test_context_the_user_does_not_hold_is_refused(amap, role):
    with pytest.raises(HTTPException) as err:
        resolve_context(MEMBERSHIPS, amap, role)
    assert err.value.status_code == 403


def test_user_without_membership_has_no_context():
    assert resolve_context([], None, None) == (None, None)


def test_legacy_single_amap_document_is_read_as_one_membership():
    doc = {"amap_id": "amap-porto", "role": "producer"}
    assert memberships_of(doc) == [{"amap_id": "amap-porto", "roles": ["producer"]}]
    assert roles_in(doc, "amap-porto") == ["producer"]
    assert roles_in(doc, "amap-braga") == []


def test_members_filter_matches_new_and_legacy_documents():
    f = members_filter("amap-porto", "producer")
    assert f == {"$or": [
        {"memberships": {"$elemMatch": {"amap_id": "amap-porto", "roles": "producer"}}},
        {"amap_id": "amap-porto", "role": "producer"},
    ]}
