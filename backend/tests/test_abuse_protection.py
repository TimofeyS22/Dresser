from shared.middleware.observability import (
    _client_ip_from_forwarded_chain,
    _detect_abuse_reason,
    _resolve_rate_limit_tier,
)


class _DummyURL:
    def __init__(self, path: str, query: str = ""):
        self.path = path
        self.query = query


class _DummyRequest:
    def __init__(self, path: str, user_agent: str, query: str = ""):
        self.url = _DummyURL(path=path, query=query)
        self.headers = {"user-agent": user_agent}


def test_client_ip_ignores_forwarded_for_from_untrusted_peer():
    ip = _client_ip_from_forwarded_chain(
        remote_ip="203.0.113.10",
        forwarded_header="1.2.3.4, 10.0.0.2",
    )
    assert ip == "203.0.113.10"


def test_rate_limit_tier_resolution():
    assert _resolve_rate_limit_tier("/api/v1/auth/login") == "auth"
    assert _resolve_rate_limit_tier("/api/v1/ai/models") == "ai"
    assert _resolve_rate_limit_tier("/unknown/path") == "default"


def test_detect_abuse_reason_user_agent_and_path():
    request_ua = _DummyRequest(path="/api/v1/auth/login", user_agent="sqlmap/1.0")
    assert _detect_abuse_reason(request_ua) is not None

    request_path = _DummyRequest(path="/api/v1/marketplace/search", user_agent="Mozilla", query="q=%3Cscript")
    assert _detect_abuse_reason(request_path) is not None
