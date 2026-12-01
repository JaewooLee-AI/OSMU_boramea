"""글 유형(단지·현장 임장기·칼럼·소식 안내): 구조 지시, 제목 힌트, 문의 푸터(조건부 등록번호), 낡은 태그 걸러내기."""
from ai_workers import post_types, prompt_builder
from core import repo

KIT = {
    "brand_name": "보라매자이더포레스트 | 탑공인중개사사무소",
    "phone": "010-4108-3268",
    "address": "서울시 동작구 여의대방로22길 121 (단지내상가 1207호)",
}


def test_prompt_has_structure_only_when_type_chosen():
    plain = prompt_builder.build_blog_system_prompt(KIT)
    typed = prompt_builder.build_blog_system_prompt(KIT, post_type="review")
    assert "단지·현장 임장기" not in plain and "글쓰기 안전 규칙" not in plain
    assert "단지·현장 임장기" in typed and "최고의 인연이자 가장 든든한 부동산 파트너 보라매자이더포레스트 | 탑공인중개사사무소입니다" in typed
    assert "미래 수익이나 가격 상승을 단정하는 표현" in typed
    assert "번호" in prompt_builder.build_blog_system_prompt(KIT, post_type="column")
    assert prompt_builder.build_blog_system_prompt(KIT, post_type="nope") == plain


def test_footer_uses_kit_values_only_once():
    body = "본문입니다."
    out = post_types.apply_footer(body, KIT, "review")
    assert "010-4108-3268" in out and "여의대방로22길 121" in out and out.startswith(body)
    assert "등록번호:" not in post_types.footer_text(KIT)
    assert post_types.apply_footer(out, KIT, "review") == out          # 두 번 붙지 않음
    assert post_types.apply_footer(body, KIT, "") == body              # 유형이 없으면 그대로
    assert post_types.apply_footer(body, {"brand_name": "x"}, "review") == body   # 킷에 값이 없으면 지어내지 않음
    assert "위치" not in post_types.apply_footer(body, {"phone": "010-0000-0000"}, "notice")

    # 중개사무소 등록번호는 입력된 경우에만 저장·푸터에 노출된다
    repo.save_company_profile(registration_no="11590-2026-00001")
    try:
        assert "등록번호: 11590-2026-00001" in post_types.footer_text(repo.get_brand_kit())
    finally:
        repo.save_company_profile(registration_no="")


def test_post_type_is_saved_on_campaign():
    cid = repo.insert_campaign("manual", memo="메모")["id"]
    repo.update_campaign(cid, post_type="column")
    assert repo.get_campaign(cid)["post_type"] == "column"


def test_stale_hashtag_filtered(monkeypatch):
    from ai_workers import naver_hashtag_writer as w
    monkeypatch.setattr(w, "STALE_TAGS", ("예비사회적기업",))   # 거르는 동작만 시험(기본 목록은 비어 있음)
    monkeypatch.setattr(w, "generate_text", lambda **k: '{"hashtags": ["#탑공인중개사", "#예비사회적기업", "#보라매자이더포레스트"]}')
    assert w.write_naver_hashtags("t", "c", [], "x") == ["#탑공인중개사", "#보라매자이더포레스트"]


def test_seed_has_blog_id():
    from core import brand_seed
    assert brand_seed.NAVER_BLOG_ID == "commiso"
    assert brand_seed.PHONE == "010-4108-3268"
    assert brand_seed.REGISTRATION_NO == ""
