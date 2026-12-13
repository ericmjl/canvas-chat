"""Tests for the structured-output pre-check and Copilot catalog registration.

Covers #321: the pre-check and ``AsyncStructuredBot`` must agree on a model.
"""

import asyncio

import litellm
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from llamabot import AsyncStructuredBot
from pydantic import BaseModel

from canvas_chat.app import (
    app,
    copilot_bot_model_name,
    copilot_extras_for_bot,
    copilot_structured_output_models_to_register,
    model_supports_structured_output,
    prepare_copilot_openai_request,
    run_structured_summarize,
)


class Item(BaseModel):
    """Minimal schema for constructing a StructuredBot."""

    value: str


def test_only_schema_capable_copilot_chat_rows_are_copied():
    """A bare-name row is copied only from a Copilot chat row that supports schemas."""
    schema_row = {"mode": "chat", "supports_response_schema": True, "max_tokens": 10}
    existing_openai_row = {"mode": "chat", "litellm_provider": "openai"}
    model_cost = {
        "github_copilot/claude-sonnet-4.6": dict(schema_row),
        "github_copilot/gpt-4o": dict(schema_row),
        "gpt-4o": dict(existing_openai_row),
        "github_copilot/gpt-4": {"mode": "chat", "supports_response_schema": None},
        "github_copilot/gpt-6-luna": {
            "mode": "responses",
            "supports_response_schema": True,
        },
        "github_copilot/text-embedding-3-small": {
            "mode": "embedding",
            "supports_response_schema": True,
        },
    }

    rows = copilot_structured_output_models_to_register(model_cost, set(model_cost))

    assert set(rows) == {"claude-sonnet-4.6"}
    assert rows["claude-sonnet-4.6"]["litellm_provider"] == "openai"
    assert model_cost["gpt-4o"] == existing_openai_row


def test_bare_copilot_names_are_registered_at_import():
    """Importing the app registers the schema-capable Copilot names with LiteLLM."""
    leftover = copilot_structured_output_models_to_register(
        litellm.model_cost, litellm.github_copilot_models
    )

    assert leftover == {}
    row = litellm.model_cost.get("claude-sonnet-4.6")
    assert row is not None
    assert row.get("supports_response_schema") is True


def test_copilot_bot_model_name_routes_responses_only_models():
    """The bot gets the bare id, or responses/<id> for Responses-only models."""
    assert (
        copilot_bot_model_name("github_copilot/claude-sonnet-4.6")
        == "claude-sonnet-4.6"
    )
    assert copilot_bot_model_name("github_copilot/gpt-6-luna") == "responses/gpt-6-luna"
    assert copilot_bot_model_name("openai/gpt-4o") == "openai/gpt-4o"


def test_precheck_matches_structuredbot_for_every_copilot_model():
    """The pre-check and StructuredBot agree on every Copilot model in the picker."""
    picker = TestClient(app).post(
        "/api/provider-models", json={"provider": "github_copilot"}
    )
    model_ids = [model["id"] for model in picker.json()]
    assert model_ids

    disagreements = []
    for model in model_ids:
        prepared = prepare_copilot_openai_request(
            {"model": model, "api_key": "copilot-token"}, model, "copilot-token"
        )
        try:
            AsyncStructuredBot(
                system_prompt="Return JSON.",
                pydantic_model=Item,
                model_name=prepared["model"],
                stream_target="none",
                api_key="copilot-token",
                **copilot_extras_for_bot(prepared),
            )
            bot_accepts = True
        except ValueError:
            bot_accepts = False
        if model_supports_structured_output(model) != bot_accepts:
            disagreements.append(model)

    assert disagreements == []
    assert model_supports_structured_output("github_copilot/claude-sonnet-4.6") is True
    assert model_supports_structured_output("github_copilot/gpt-6-luna") is True
    assert model_supports_structured_output("github_copilot/gpt-4") is False


def test_summarize_returns_400_for_unsupported_copilot_model():
    """An unsupported Copilot model fails the pre-check with guidance, not a 500."""
    response = TestClient(app).post(
        "/api/summarize",
        json={
            "messages": [
                {"role": "user", "content": "hello"},
                {"role": "assistant", "content": "hi there"},
            ],
            "model": "github_copilot/gpt-4",
            "api_key": "copilot-token",
        },
    )

    assert response.status_code == 400
    assert "structured JSON" in response.json()["detail"]


def test_shared_helper_turns_capability_error_into_400():
    """Paths without a pre-check (DDG research) get a 400 from the shared helper."""
    with pytest.raises(HTTPException) as exc_info:
        asyncio.run(
            run_structured_summarize(
                model="github_copilot/gpt-4",
                api_key="copilot-token",
                base_url=None,
                user_prompt="Summarize this.",
            )
        )

    assert exc_info.value.status_code == 400
    assert "github_copilot/gpt-4" in exc_info.value.detail
