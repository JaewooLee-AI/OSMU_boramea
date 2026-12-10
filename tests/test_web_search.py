"""웹 검색·생각 설정 시험 — 실제 API는 부르지 않고 응답을 흉내 냅니다."""
from __future__ import annotations

from types import SimpleNamespace as NS

import pytest

from ai_workers import multi_llm_router as router
from ai_workers import web_search
from core import repo


# --- 인용 표시 제거 ---------------------------------------------------------------

def test_strip_citations_removes_marks_but_keeps_text_and_image_tags():
    raw = (
        "행사는 12월 5일에 열립니다[1][2]. 운영시간은 10~18시입니다 [3, 4].\n"
        "자세한 내용은 [공식 안내](https://example.go.kr/a?utm_source=openai)를 보세요 (https://x.com/y).\n"
        "(출처: 서울시) 입장료는 무료입니다.\n"
        "citeturn0search0 끝.\n"
        "<cite index=\"1-1\">현장 접수</cite> 가능.\n"
        "[IMAGE: photos/a.jpg]\n"
        "출처: https://example.go.kr\n"
        "참고: 주차는 어렵습니다."
    )
    out = web_search.strip_citations(raw)
    assert "[1]" not in out and "[3, 4]" not in out
    assert "http" not in out and "utm_source" not in out
    assert "출처" not in out and "cite" not in out and "" not in out
    assert "공식 안내" in out and "현장 접수 가능" in out
    assert "[IMAGE: photos/a.jpg]" in out
    assert "참고: 주차는 어렵습니다." in out        # 일반 '참고:' 문장은 지우지 않음
    assert "12월 5일" in out and "10~18시" in out


def test_blocked_list_is_shared_and_filters_sources():
    assert "youtube.com" in web_search.BLOCKED_DOMAINS and "blog.naver.com" in web_search.BLOCKED_DOMAINS
    kept = web_search.drop_blocked([
        {"title": "a", "url": "https://www.youtube.com/watch?v=1"},
        {"title": "b", "url": "https://m.blog.naver.com/x"},
        {"title": "c", "url": "https://www.seoul.go.kr/e"},
    ])
    assert [s["title"] for s in kept] == ["c"]


# --- 출처 추출 ----------------------------------------------------------------------

def _google_res(chunks=None, queries=None, text="본문", finish="STOP"):
    meta = NS(web_search_queries=queries, grounding_chunks=chunks) if (chunks is not None or queries) else None
    return NS(
        text=text,
        candidates=[NS(grounding_metadata=meta, finish_reason=finish)],
        usage_metadata=NS(prompt_token_count=100, cached_content_token_count=0,
                          candidates_token_count=50, thoughts_token_count=20, tool_use_prompt_token_count=5),
    )


def test_extract_google_sources_and_queries(monkeypatch):
    monkeypatch.setattr(web_search, "resolve_google_redirect", lambda u, **k: u.replace("redir/", ""))
    res = _google_res(
        chunks=[NS(web=NS(uri="https://vertexaisearch.cloud.google.com/redir/https://a.go.kr/x", title="공식", domain="a.go.kr")),
                NS(web=NS(uri="https://www.youtube.com/v", title="영상", domain="youtube.com")),
                NS(web=None)],
        queries=["보라매공원 행사 일정", "운영시간"],
    )
    info = web_search.extract_google(res)
    assert info.queries == ["보라매공원 행사 일정", "운영시간"] and info.count == 2
    assert [s["title"] for s in info.sources] == ["공식"]          # 제외 사이트는 출처에서도 뺌


def test_extract_google_empty_metadata_is_zero_searches_not_error():
    info = web_search.extract_google(_google_res())               # grounding_metadata 없음
    assert info.count == 0 and info.queries == [] and info.sources == []


def test_extract_anthropic_and_openai():
    blocks = [
        NS(type="server_tool_use", name="web_search", input={"query": "축제 일정"}),
        NS(type="web_search_tool_result", content=[NS(title="시청", url="https://city.go.kr/a")]),
        NS(type="web_search_tool_result", content=NS(error_code="max_uses_exceeded")),   # 오류 객체
        NS(type="text", text="본문", citations=[NS(title="시청", url="https://city.go.kr/a")]),
    ]
    info = web_search.extract_anthropic(blocks)
    assert info.queries == ["축제 일정"] and info.count == 1
    assert info.sources == [{"title": "시청", "url": "https://city.go.kr/a"}]

    items = [NS(type="web_search_call", action=NS(query="운영시간", queries=None,
                                                  sources=[NS(title="공식", url="https://a.kr/x?utm_source=openai")])),
             NS(type="message", content=[NS(annotations=[NS(type="url_citation", title="공식", url="https://a.kr/x")])])]
    oinfo = web_search.extract_openai(items)
    assert oinfo.count == 1 and oinfo.queries == ["운영시간"]
    assert oinfo.sources == [{"title": "공식", "url": "https://a.kr/x"}]            # 중복 제거·utm 제거


# --- 요청 모양: 도구 · 생각 · 한도 --------------------------------------------------------

@pytest.fixture
def vendor_cfg(monkeypatch):
    monkeypatch.setattr(router, "load_vendor_config", lambda vendor, slot=None: ("test-model", "key"))


def test_google_request_has_search_exclude_domains_and_thinking_cap(monkeypatch, vendor_cfg):
    seen = {}

    class Models:
        def generate_content(self, model, contents, config):
            seen["config"] = config
            return _google_res(chunks=[], queries=["q"])

    monkeypatch.setattr(router, "google_client", lambda key: NS(models=Models()))
    text, *_rest, info = router._call_google_search("m", "k", "프롬프트", "시스템", 3000)
    cfg = seen["config"]
    assert cfg.tools[0].google_search.exclude_domains == web_search.BLOCKED_DOMAINS
    assert cfg.thinking_config.thinking_budget == 2048
    assert cfg.max_output_tokens == 3000 + 2048 + 1024
    assert "웹 검색 사용 지침" in cfg.system_instruction
    assert info.queries == ["q"]


def test_google_falls_back_to_instruction_only_when_exclude_domains_rejected(monkeypatch):
    calls = []

    class Models:
        def generate_content(self, model, contents, config):
            calls.append(config)
            if config.tools[0].google_search.exclude_domains:
                raise RuntimeError("400 INVALID_ARGUMENT exclude_domains is not supported")
            return _google_res(chunks=[], queries=[])

    monkeypatch.setattr(router, "google_client", lambda key: NS(models=Models()))
    router._call_google_search("m", "k", "p", "s", 1000)
    assert len(calls) == 2 and not calls[1].tools[0].google_search.exclude_domains
    assert calls[1].thinking_config.thinking_budget == 2048


def test_anthropic_tool_version_by_generation():
    new = router.anthropic_search_tool("claude-sonnet-5-5")
    assert new["type"] == "web_search_20260209" and new["allowed_callers"] == ["direct"]
    assert new["max_uses"] == 8 and new["blocked_domains"] == web_search.BLOCKED_DOMAINS
    old = router.anthropic_search_tool("claude-sonnet-4-5")
    assert old["type"] == "web_search_20250305" and "allowed_callers" not in old


def _anthropic_msg(stop, blocks, searches=0):
    return NS(stop_reason=stop, content=blocks,
              usage=NS(input_tokens=10, output_tokens=20, cache_read_input_tokens=0, cache_creation_input_tokens=0,
                       server_tool_use=NS(web_search_requests=searches)))


def test_anthropic_pause_turn_is_continued_and_adaptive_thinking_used(monkeypatch):
    sent = []
    replies = [
        _anthropic_msg("pause_turn", [NS(type="server_tool_use", name="web_search", input={"query": "a"}),
                                      NS(type="text", text="앞부분 ", citations=None)], searches=1),
        _anthropic_msg("end_turn", [NS(type="text", text="뒷부분", citations=None)]),
    ]

    class Messages:
        def create(self, **kw):
            sent.append(kw)
            return replies[len(sent) - 1]

    import anthropic
    monkeypatch.setattr(anthropic, "Anthropic", lambda api_key: NS(messages=Messages()))
    text, usage_in, usage_out, truncated, cached, info = router._call_anthropic_search(
        "claude-sonnet-5-5", "k", "프롬프트", "시스템", 3000)
    assert text == "앞부분 뒷부분" and not truncated and info.count == 1
    assert len(sent) == 2 and sent[1]["messages"][-1]["role"] == "assistant"
    assert sent[0]["thinking"] == {"type": "adaptive"} and sent[0]["output_config"] == {"effort": "medium"}
    assert "budget_tokens" not in str(sent[0])
    assert sent[0]["max_tokens"] == 3000 + router._REASONING_HEADROOM
    assert usage_in == 20 and usage_out == 40


def test_openai_request_uses_responses_api_with_filters_and_headroom(monkeypatch):
    seen = {}

    class Responses:
        def create(self, **kw):
            seen.update(kw)
            return NS(output_text="본문", status="completed", incomplete_details=None, output=[],
                      usage=NS(input_tokens=5, output_tokens=7, input_tokens_details=NS(cached_tokens=0)))

    import openai
    monkeypatch.setattr(openai, "OpenAI", lambda api_key: NS(responses=Responses()))
    router._call_openai_search("gpt-5-mini", "k", "p", "s", 3000)
    assert seen["tools"] == [{"type": "web_search", "filters": {"blocked_domains": web_search.BLOCKED_DOMAINS}}]
    assert seen["include"] == ["web_search_call.action.sources"]
    assert seen["max_output_tokens"] == 3000 + router._REASONING_HEADROOM     # 추론 모델은 생각 여유를 더함
    seen.clear()
    router._call_openai_search("gpt-4o", "k", "p", "s", 3000)
    assert seen["max_output_tokens"] == 3000


def test_openai_incomplete_is_reported_as_truncated(monkeypatch):
    class Responses:
        def create(self, **kw):
            return NS(output_text="잘림", status="incomplete", incomplete_details=NS(reason="max_output_tokens"),
                      output=[], usage=None)

    import openai
    monkeypatch.setattr(openai, "OpenAI", lambda api_key: NS(responses=Responses()))
    assert router._call_openai_search("gpt-4o", "k", "p", None, 100)[3] is True


# --- 켜기/끄기 · 비용 · 잘림 ------------------------------------------------------------------

def test_search_off_by_default_and_no_tool_attached(monkeypatch, vendor_cfg):
    assert web_search.is_enabled() is False
    used = []
    monkeypatch.setitem(router._CALLERS, "google", lambda *a: ("본문 [1]", 1, 1, False, 0))
    monkeypatch.setitem(router._SEARCH_CALLERS, "google", lambda *a: used.append(1) or ("x", 1, 1, False, 0, web_search.SearchInfo()))
    res = router.generate_text_with_search("google", "p", "s", 100, note="t")
    assert res.text == "본문 [1]" and used == [] and res.search.count == 0   # 끄면 검색 호출도 인용 제거도 없음


def test_search_on_logs_search_cost_separately_and_strips_citations(monkeypatch, vendor_cfg):
    repo.save_app_settings(web_search_enabled=True)
    info = web_search.SearchInfo(queries=["q1", "q2"], sources=[{"title": "t", "url": "https://a.kr"}], count=2)
    monkeypatch.setitem(router._SEARCH_CALLERS, "google", lambda *a: ("일정은 5일입니다[1].", 100, 50, False, 0, info))
    res = router.generate_text_with_search("google", "p", "s", 100, note="blog-draft")
    assert res.text == "일정은 5일입니다." and res.search.sources == info.sources
    from core.db import get_conn
    with get_conn() as conn:
        row = dict(conn.execute("select * from usage_log order by id desc limit 1").fetchone())
    assert row["search_count"] == 2
    assert row["search_cost_usd"] == pytest.approx(2 * web_search.SEARCH_PRICE_USD["google"])
    assert row["cost_usd"] in (None, 0, 0.0) or row["cost_usd"] < row["search_cost_usd"] + 1   # 토큰 비용과 별도 칸
    assert "+search" in row["note"]
    assert repo.cost_all_time()["search_count"] == 2


def test_truncated_search_call_raises_after_one_retry(monkeypatch, vendor_cfg):
    repo.save_app_settings(web_search_enabled=True)
    budgets = []
    info = web_search.SearchInfo(count=1)

    def caller(model, key, prompt, system, budget):
        budgets.append(budget)
        return "잘린 글", 10, 10, True, 0, info

    monkeypatch.setitem(router._SEARCH_CALLERS, "google", caller)
    with pytest.raises(router.OutputTruncatedError):
        router.generate_text_with_search("google", "p", "s", 500)
    assert budgets == [500, 1000]
    from core.db import get_conn
    with get_conn() as conn:
        assert conn.execute("select sum(search_count) n from usage_log").fetchone()["n"] == 2   # 두 번 청구됨


# --- 검수에 출처 넘기기 · DB 저장 ---------------------------------------------------------------

def test_audit_prompt_gets_verified_sources(monkeypatch):
    from ai_workers import guardrail
    seen = {}

    def fake(**kw):
        seen.update(kw)
        return '{"issues": [], "suggestions": [], "score": 95, "corrected_text": "본문"}'

    monkeypatch.setattr(guardrail, "generate_text", fake)
    guardrail.run_llm_audit("본문", "google", {}, None, None,
                            [{"title": "공식 안내", "url": "https://a.go.kr/e"}], ["행사 일정"])
    assert "[웹 검색으로 확인한 출처]" in seen["system"] and "https://a.go.kr/e" in seen["system"]
    assert "근거 없는 수치" in seen["system"]
    seen.clear()
    guardrail.run_llm_audit("본문", "google", {}, None, None)
    assert "웹 검색으로 확인한 출처" not in seen["system"]


def test_campaign_stores_queries_and_sources():
    cid = repo.insert_campaign(source_type="manual", memo="m")["id"]
    assert repo.get_campaign(cid)["web_sources"] == []
    repo.update_campaign(cid, web_queries=["a"], web_sources=[{"title": "t", "url": "https://a.kr"}])
    c = repo.get_campaign(cid)
    assert c["web_queries"] == ["a"] and c["web_sources"][0]["url"] == "https://a.kr"


# --- 글마다 켜기/끄기 ----------------------------------------------------------------------

def test_per_post_choice_overrides_app_default():
    cid = repo.insert_campaign(source_type="manual", memo="m")["id"]
    assert repo.get_campaign(cid)["web_search"] is None
    assert web_search.wanted(repo.get_campaign(cid)) is False          # 글에 정하지 않음 → 설정(기본 꺼짐)
    repo.save_app_settings(web_search_enabled=True)
    assert web_search.wanted(repo.get_campaign(cid)) is True
    repo.update_campaign(cid, web_search=False)                         # 이 글만 끔
    assert repo.get_campaign(cid)["web_search"] is False
    assert web_search.wanted(repo.get_campaign(cid)) is False
    repo.save_app_settings(web_search_enabled=False)
    repo.update_campaign(cid, web_search=True)                          # 설정은 꺼도 이 글만 켬
    assert web_search.wanted(repo.get_campaign(cid)) is True


def test_write_call_follows_the_post_switch(monkeypatch):
    from ai_workers import content_writer as cw
    calls = []
    monkeypatch.setattr(cw, "generate_text", lambda **k: calls.append("plain") or "본문")
    monkeypatch.setattr(cw, "generate_text_with_search",
                        lambda **k: calls.append(("search", k.get("enabled"))) or web_search.TextResult("본문"))
    cw._write_call({"web_search": None}, vendor="google", prompt="p")
    cw._write_call({"web_search": True}, vendor="google", prompt="p")
    cw._write_call({"web_search": False}, vendor="google", prompt="p")
    assert calls == ["plain", ("search", True), "plain"]


def test_explicit_enabled_bypasses_app_setting(monkeypatch, vendor_cfg):
    used = []
    monkeypatch.setitem(router._SEARCH_CALLERS, "google",
                        lambda *a: used.append(1) or ("본문", 1, 1, False, 0, web_search.SearchInfo()))
    router.generate_text_with_search("google", "p", "s", 100, enabled=True)     # 설정은 꺼져 있음
    assert used == [1]
