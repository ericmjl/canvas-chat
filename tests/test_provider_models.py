import litellm
import llamabot.bot.simplebot as simplebot_module
from fastapi.testclient import TestClient
from llamabot.bot.simplebot import AsyncSimpleBot
from llamabot.components.messages import HumanMessage

import canvas_chat.app as app_module
from canvas_chat.app import app, prepare_copilot_openai_request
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


def test_provider_models_copilot_includes_current_gpt_versions(monkeypatch):
    """Copilot's current GPT model families should not be filtered out."""
    monkeypatch.setattr(
        litellm,
        "github_copilot_models",
        {"github_copilot/gpt-5.6-luna", "github_copilot/gpt-6-luna"},
    )

    client = TestClient(app)
    response = client.post("/api/provider-models", json={"provider": "github_copilot"})

    assert response.status_code == 200
    ids = {model["id"] for model in response.json()}
    assert ids == {
        "github_copilot/gpt-5.6-luna",
        "github_copilot/gpt-6-luna",
    }


def test_copilot_responses_model_uses_responses_endpoint(monkeypatch):
    """Copilot Responses-only models should not use chat/completions."""
    monkeypatch.setitem(
        litellm.model_cost,
        "github_copilot/gpt-6-luna",
        {
            "mode": "responses",
            "supported_endpoints": ["/v1/responses"],
        },
    )

    prepared = prepare_copilot_openai_request(
        {"model": "github_copilot/gpt-6-luna"},
        "github_copilot/gpt-6-luna",
        "copilot-token",
    )

    assert prepared["model"] == "responses/gpt-6-luna"
    assert prepared["custom_llm_provider"] == "openai"


def test_copilot_responses_reasoning_model_omits_temperature(monkeypatch):
    """Reasoning-only Responses models reject temperature entirely."""
    monkeypatch.setitem(
        litellm.model_cost,
        "github_copilot/gpt-6-luna",
        {
            "mode": "responses",
            "supported_endpoints": ["/v1/responses"],
            "supports_reasoning": True,
        },
    )

    prepared = prepare_copilot_openai_request(
        {"model": "github_copilot/gpt-6-luna"},
        "github_copilot/gpt-6-luna",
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


def test_chat_model_preserves_temperature():
    """Standard chat models should keep their configured temperature."""
    bot = AsyncSimpleBot(
        system_prompt="Summarize the input.",
        model_name="gpt-4o-mini",
        temperature=0.5,
        stream_target="none",
    )

    kwargs = simplebot_module.completion_kwargs_for_messages(
        bot, [HumanMessage(content="Hello")], stream=False
    )

    assert kwargs["temperature"] == 0.5


def test_provider_models_copilot_blocked_in_admin_mode(monkeypatch):
    """Copilot models should be blocked in admin mode."""
    admin_config = AppConfig(models=[], plugins=[], admin_mode=True)
    monkeypatch.setattr(app_module, "get_admin_config", lambda: admin_config)

    client = TestClient(app)
    response = client.post("/api/provider-models", json={"provider": "github_copilot"})

    assert response.status_code == 400
    assert "admin mode" in response.json()["detail"].lower()
