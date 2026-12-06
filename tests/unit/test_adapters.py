import json
from io import BytesIO
from types import SimpleNamespace

import pytest

from dogan.adapters.anthropic_api import AnthropicClient
from dogan.adapters.openai_compat import OpenAICompatClient
from dogan.adapters.registry import make_client

LOCAL_API = "http://127.0.0.1:8000/v1"


def test_openai_compat_request_and_response(monkeypatch):
    monkeypatch.setenv("TEST_KEY", "sk-test")
    messages = [{"role": "user", "content": "hi"}]

    def respond(request, *, timeout):
        assert request.full_url == f"{LOCAL_API}/chat/completions"
        assert request.get_method() == "POST"
        assert request.get_header("Authorization") == "Bearer sk-test"
        assert request.get_header("Content-type") == "application/json"
        assert timeout == 600.0
        assert json.loads(request.data) == {"model": "m1", "temperature": 0.0,
                                           "max_tokens": 1024, "messages": messages}
        out = {"choices": [{"message": {"content": '{"done": true}'}, "finish_reason": "stop"}],
               "usage": {"prompt_tokens": 11, "completion_tokens": 3}}
        return BytesIO(json.dumps(out).encode())

    monkeypatch.setattr("urllib.request.urlopen", respond)
    c = OpenAICompatClient("m1", LOCAL_API, api_key_env="TEST_KEY")
    r = c.chat(messages)
    assert r.text == '{"done": true}' and r.prompt_tokens == 11 and r.output_tokens == 3
    assert "sk-test" not in repr(vars(c))  # key read from env at call time, never stored
    assert c.spec == "openai-compat:m1"


def test_remote_guards(monkeypatch):
    with pytest.raises(ValueError):
        OpenAICompatClient("m", "https://api.example.com/v1")
    with pytest.raises(ValueError):
        make_client("anthropic:claude-opus-5-5")
    with pytest.raises(ValueError):
        make_client("openai:gpt-x")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(ValueError):
        make_client("openai:gpt-x", allow_remote=True)  # missing key is reported, not sent
    with pytest.raises(ValueError):
        make_client("nonsense")


def test_registry_builds_local_clients():
    assert make_client("ollama:any-model").spec == "ollama:any-model@think=off"
    assert make_client("ollama:any-model@think").spec == "ollama:any-model@think=on"
    assert make_client(f"openai-compat:{LOCAL_API}#local-m").spec == "openai-compat:local-m"


def test_anthropic_adapter_maps_system_and_refusal():
    calls = []

    class FakeMessages:
        def create(self, **kw):
            calls.append(kw)
            return SimpleNamespace(
                content=[SimpleNamespace(type="thinking", thinking=""),
                         SimpleNamespace(type="text", text="ok")],
                usage=SimpleNamespace(input_tokens=20, output_tokens=7),
                stop_reason="refusal")

    c = AnthropicClient("claude-opus-5-5", effort="high",
                        client=SimpleNamespace(messages=FakeMessages()))
    r = c.chat([{"role": "system", "content": "S"}, {"role": "user", "content": "U"}])
    kw = calls[-1]
    assert kw["system"] == "S" and kw["messages"] == [{"role": "user", "content": "U"}]
    assert kw["output_config"] == {"effort": "high"}
    assert "temperature" not in kw and "fallbacks" not in kw  # measurement integrity
    assert r.text == "ok" and r.refused and r.prompt_tokens == 20
    assert c.spec == "anthropic:claude-opus-5-5@effort=high"
