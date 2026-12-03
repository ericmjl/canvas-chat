"""Unit tests for utility functions in app.py - no API calls required."""

from canvas_chat.app import (
    copilot_extras_for_bot,
    extract_provider,
    prepare_copilot_openai_request,
)

# --- extract_provider() tests ---


def test_extract_provider_openai():
    """Test extracting provider from OpenAI model string."""
    assert extract_provider("openai/gpt-4o") == "openai"
    assert extract_provider("openai/gpt-4o-mini") == "openai"
    assert extract_provider("openai/gpt-3.5-turbo") == "openai"


def test_extract_provider_anthropic():
    """Test extracting provider from Anthropic model string."""
    assert extract_provider("anthropic/claude-sonnet-4-20250514") == "anthropic"
    assert extract_provider("anthropic/claude-3-5-sonnet-20241022") == "anthropic"
    assert extract_provider("anthropic/claude-opus-4") == "anthropic"


def test_extract_provider_groq():
    """Test extracting provider from Groq model string."""
    assert extract_provider("groq/llama-3.1-70b-versatile") == "groq"
    assert extract_provider("groq/mixtral-8x7b-32768") == "groq"


def test_extract_provider_google():
    """Test extracting provider from Google/Gemini model string."""
    assert extract_provider("google/gemini-1.5-pro") == "google"
    assert extract_provider("gemini/gemini-2.0-flash") == "gemini"


def test_extract_provider_github():
    """Test extracting provider from GitHub model string."""
    assert extract_provider("github/gpt-4o") == "github"
    assert extract_provider("github_copilot/gpt-4o") == "github_copilot"


def test_extract_provider_ollama():
    """Test extracting provider from Ollama model string."""
    assert extract_provider("ollama/llama3.2") == "ollama"
    assert extract_provider("ollama_chat/mistral:latest") == "ollama_chat"


def test_extract_provider_without_slash():
    """Test extracting provider defaults to openai when no slash present."""
    assert extract_provider("gpt-4") == "openai"
    assert extract_provider("gpt-4o-mini") == "openai"
    assert extract_provider("claude-3-sonnet") == "openai"


def test_extract_provider_multiple_slashes():
    """Test extracting provider when model string has multiple slashes."""
    # Should take only the first part before the first slash
    assert extract_provider("openai/some/nested/model") == "openai"


def test_prepare_copilot_openai_request_forces_openai_provider():
    """Copilot models must not be inferred from their underlying model name."""
    prepared = prepare_copilot_openai_request(
        {"model": "github_copilot/claude-sonnet-4.5", "api_key": "copilot-token"},
        "github_copilot/claude-sonnet-4.5",
        "copilot-token",
    )

    assert prepared["model"] == "claude-sonnet-4.5"
    assert prepared["custom_llm_provider"] == "openai"
    assert copilot_extras_for_bot(prepared)["custom_llm_provider"] == "openai"


def test_extract_provider_empty_before_slash():
    """Test extracting provider with empty string before slash."""
    # Edge case: "/model-name" should return empty string
    assert extract_provider("/model-name") == ""


def test_extract_provider_trailing_slash():
    """Test extracting provider with trailing slash."""
    assert extract_provider("openai/") == "openai"


def test_extract_provider_case_sensitivity():
    """Test that extract_provider preserves case."""
    assert extract_provider("OpenAI/gpt-4o") == "OpenAI"
    assert extract_provider("ANTHROPIC/claude") == "ANTHROPIC"


# --- File encoding tests ---


def test_read_text_calls_specify_encoding():
    """Test that all read_text() calls in the codebase specify encoding.

    This is a fix for issue #242 - on Windows, read_text() defaults to the
    system encoding (cp1252 on English Windows) which causes UnicodeDecodeError
    when reading UTF-8 files. All read_text() calls must specify encoding='utf-8'.
    """
    import ast
    from pathlib import Path

    src_dir = Path(__file__).parent.parent / "src" / "canvas_chat"
    issues = []

    for py_file in src_dir.rglob("*.py"):
        try:
            content = py_file.read_text(encoding="utf-8")
            tree = ast.parse(content, filename=str(py_file))
        except Exception:
            continue  # Skip files that can't be parsed

        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                # Check for .read_text() calls
                if (
                    isinstance(node.func, ast.Attribute)
                    and node.func.attr == "read_text"
                ):
                    # Check if encoding argument is provided
                    has_encoding = False
                    for keyword in node.keywords:
                        if keyword.arg == "encoding":
                            has_encoding = True
                            # Check it's set to utf-8
                            if (
                                isinstance(keyword.value, ast.Constant)
                                and keyword.value.value != "utf-8"
                            ):
                                issues.append(
                                    f"{py_file}:{node.lineno}: "
                                    f"read_text() encoding should be 'utf-8', "
                                    f"got '{keyword.value.value}'"
                                )
                            break

                    if not has_encoding:
                        issues.append(
                            f"{py_file}:{node.lineno}: "
                            f"read_text() missing required encoding='utf-8' parameter"
                        )

    assert len(issues) == 0, (
        "Found read_text() calls without encoding='utf-8':\n" + "\n".join(issues)
    )
