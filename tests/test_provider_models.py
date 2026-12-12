import litellm
import llamabot.bot.simplebot as simplebot_module
from fastapi.testclient import TestClient
from llamabot.bot.simplebot import AsyncSimpleBot
from llamabot.components.messages import HumanMessage

import canvas_chat.app as app_module
from canvas_chat.app import (
    app,
    copilot_extras_for_bot,
    prepare_copilot_openai_request,
)
from canvas_chat.config import AppConfig


def test_provider_models_copilot_without_api_key(monkeypatch):
    """Copilot models should be available without api_key in request."""
    monkeypatch.setattr(
        litellm,
        "github_copilot_models",
        {"github_copilot/gpt-4o", "github_copilot/gpt-4o-mini"},
    )

    client = TestClient(app)
    response = client.post("/api/provider-models", json={"provider": "github_copilot"})

    assert response.status_code == 200
    data = response.json()
    assert data, "Expected copilot models in response"
    ids = {model["id"] for model in data}
    assert "github_copilot/gpt-4o" in ids
    assert all(model["provider"] == "GitHub Copilot" for model in data)


def test_provider_models_copilot_includes_current_chat_model_families(monkeypatch):
    """Current Copilot chat model families should not be filtered out."""
    monkeypatch.setattr(
        litellm,
        "github_copilot_models",
        {
            "github_copilot/gpt-5.6-luna",
            "github_copilot/gpt-6-luna",
            "github_copilot/grok-4.5",
            "github_copilot/grok-4.6",
            "github_copilot/grok-4.7",
            "github_copilot/kimi-k3",
            "github_copilot/mai-code-1.1-flash",
            "github_copilot/mai-code-2",
            "github_copilot/mai-code-2-flash",
        },
    )

    client = TestClient(app)
    response = client.post("/api/provider-models", json={"provider": "github_copilot"})

    assert response.status_code == 200
    ids = {model["id"] for model in response.json()}
    assert ids == {
        "github_copilot/gpt-5.6-luna",
        "github_copilot/gpt-6-luna",
        "github_copilot/grok-4.5",
        "github_copilot/grok-4.6",
        "github_copilot/grok-4.7",
        "github_copilot/kimi-k3",
        "github_copilot/mai-code-1.1-flash",
        "github_copilot/mai-code-2",
        "github_copilot/mai-code-2-flash",
    }


def test_copilot_responses_model_uses_responses_endpoint(monkeypatch):
    """Copilot Responses-only models should not use chat/completions."""
    monkeypatch.setitem(
        litellm.model_cost,
        "github_copilot/mai-code-2",
        {
            "mode": "responses",
            "supported_endpoints": ["/v1/responses"],
        },
    )

    prepared = prepare_copilot_openai_request(
        {"model": "github_copilot/mai-code-2"},
        "github_copilot/mai-code-2",
        "copilot-token",
    )

    assert prepared["model"] == "responses/mai-code-2"
    assert prepared["custom_llm_provider"] == "openai"
    assert copilot_extras_for_bot(prepared)["custom_llm_provider"] == "openai"


def test_copilot_responses_reasoning_model_omits_temperature(monkeypatch):
    """Reasoning-only Responses models reject temperature entirely."""
    monkeypatch.setitem(
        litellm.model_cost,
        "github_copilot/mai-code-2",
        {
            "mode": "responses",
            "supported_endpoints": ["/v1/responses"],
            "supports_reasoning": True,
        },
    )

    prepared = prepare_copilot_openai_request(
        {"model": "github_copilot/mai-code-2"},
        "github_copilot/mai-code-2",
        "copilot-token",
    )
    bot = AsyncSimpleBot(
        system_prompt="Summarize the input.",
        model_name=prepared["model"],
        temperature=0.5,
        stream_target="none",
    )

    kwargs = simplebot_module.completion_kwargs_for_messages(
        bot, [HumanMessage(content="Hello")], stream=False
    )

    assert "temperature" not in kwargs


def test_copilot_chat_model_uses_chat_completion_model_name(monkeypatch):
    """Keep chat-capable Copilot models on the chat-completions path."""
    monkeypatch.setitem(
        litellm.model_cost,
        "github_copilot/claude-sonnet-4.5",
        {"supported_endpoints": ["/v1/chat/completions"]},
    )

    prepared = prepare_copilot_openai_request(
        {"model": "github_copilot/claude-sonnet-4.5"},
        "github_copilot/claude-sonnet-4.5",
        "copilot-token",
    )

    assert prepared["model"] == "claude-sonnet-4.5"
    assert prepared["custom_llm_provider"] == "openai"


def test_copilot_chat_model_preserves_temperature(monkeypatch):
    """Chat-capable Copilot models should keep their configured temperature."""
    model = "github_copilot/gpt-4o"
    monkeypatch.setitem(
        litellm.model_cost,
        model,
        {"supported_endpoints": ["/v1/chat/completions"]},
    )
    prepared = prepare_copilot_openai_request(
        {"model": model, "api_key": "copilot-token"},
        model,
        "copilot-token",
    )

    assert prepared["model"] == "gpt-4o"

    bot = AsyncSimpleBot(
        system_prompt="Summarize the input.",
        model_name=prepared["model"],
        temperature=0.5,
        stream_target="none",
        api_key=prepared.get("api_key"),
        **copilot_extras_for_bot(prepared),
    )

    kwargs = simplebot_module.completion_kwargs_for_messages(
        bot, [HumanMessage(content="Hello")], stream=False
    )

    assert kwargs["temperature"] == 0.5


def test_app_leaves_llamabot_completion_kwargs_unpatched():
    """llamabot handles Copilot temperature itself, so app.py must not wrap it."""
    assert (
        simplebot_module.completion_kwargs_for_messages.__module__
        == "llamabot.bot.simplebot"
    )


def test_provider_models_copilot_blocked_in_admin_mode(monkeypatch):
    """Copilot models should be blocked in admin mode."""
    admin_config = AppConfig(models=[], plugins=[], admin_mode=True)
    monkeypatch.setattr(app_module, "get_admin_config", lambda: admin_config)

    client = TestClient(app)
    response = client.post("/api/provider-models", json={"provider": "github_copilot"})

    assert response.status_code == 400
    assert "admin mode" in response.json()["detail"].lower()
