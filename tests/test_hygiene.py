"""연락처가 한 곳에서만 정해지는지, SQL 식별자 검사가 동작하는지 확인한다."""
import pytest

from ai_workers import factsheet, guardrail
from core import brand_seed
from core.db import ident


def test_contact_comes_from_brand_seed():
    assert brand_seed.PHONE in guardrail.AUDIT_SYSTEM_PROMPT
    assert brand_seed.PHONE in brand_seed.TONE_AND_MANNER
    assert brand_seed.EMAIL in brand_seed.TRACK_B_TONE
    for sheet in (factsheet.NOTICE, factsheet.PRODUCT):
        assert any(brand_seed.PHONE in placeholder for _, _, placeholder in sheet.fields)


@pytest.mark.parametrize("name", ["campaigns", "brand_kit_new", "_x1"])
def test_ident_accepts_plain_names(name):
    assert ident(name) == name


@pytest.mark.parametrize("name", ["a; drop table x", "a b", "1abc", "", "a-b", None])
def test_ident_rejects_unsafe_names(name):
    with pytest.raises(ValueError):
        ident(name)
