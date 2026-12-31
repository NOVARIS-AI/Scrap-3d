# SPDX-FileCopyrightText: 2026 Scrap 3D Authors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Small OpenAI-compatible provider adapter used by the AI Director.

This module intentionally has no Blender dependency so its request handling can
be tested with the standard Python test runner.
"""

import json
import urllib.error
import urllib.request

# provider: (label, base URL, environment variable, default model)
PROVIDERS = {
    "GEMINI": (
        "Gemini",
        "https://generativelanguage.googleapis.com/v1beta/openai",
        "GEMINI_API_KEY",
        "gemini-flash-latest",
    ),
    "GROQ": (
        "Groq",
        "https://api.groq.com/openai/v1",
        "GROQ_API_KEY",
        "openai/gpt-oss-120b",
    ),
    "GROK": (
        "Grok",
        "https://api.x.ai/v1",
        "XAI_API_KEY",
        "grok-4",
    ),
}

DEFAULT_TIMEOUT = 45
MAX_RESPONSE_BYTES = 2 * 1024 * 1024
USER_AGENT = "Scrap3D-AI-Director/0.2"


class ProviderError(RuntimeError):
    """A safe, user-displayable provider request or response error."""


def _response_text(payload):
    try:
        choices = payload["choices"]
        content = choices[0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        raise ProviderError("The AI provider returned an unexpected response format.")
    if not isinstance(content, str) or not content.strip():
        raise ProviderError("The AI provider returned an empty response.")
    return content.strip()


def ask(base_url, key, model, prompt, system_prompt, timeout=DEFAULT_TIMEOUT):
    """Request a completion from an OpenAI-compatible endpoint.

    Provider response bodies are deliberately not copied into UI errors because
    they may contain sensitive request metadata. The caller owns the API key.
    """
    if not isinstance(key, str) or not key.strip():
        raise ProviderError("No API key was provided.")
    if not isinstance(model, str) or not model.strip():
        raise ProviderError("No model was selected.")
    if not isinstance(prompt, str) or not prompt.strip():
        raise ProviderError("Enter a description before generating.")
    if not isinstance(base_url, str) or not base_url.startswith("https://"):
        raise ProviderError("The configured provider endpoint must use HTTPS.")

    endpoint = base_url.rstrip("/") + "/chat/completions"
    body = json.dumps({
        "model": model.strip(),
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
    }).encode("utf-8")
    request = urllib.request.Request(
        endpoint,
        data=body,
        headers={
            "Authorization": "Bearer " + key.strip(),
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read(MAX_RESPONSE_BYTES + 1)
    except urllib.error.HTTPError as ex:
        raise ProviderError("AI provider request failed (HTTP %d)." % ex.code) from None
    except urllib.error.URLError:
        raise ProviderError("Could not connect to the AI provider. Check the network and endpoint.") from None
    except TimeoutError:
        raise ProviderError("The AI provider request timed out. Try again.") from None
    except OSError:
        raise ProviderError("The AI provider connection failed. Try again.") from None

    if len(raw) > MAX_RESPONSE_BYTES:
        raise ProviderError("The AI provider response was larger than the allowed limit.")
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ProviderError("The AI provider returned invalid JSON.") from None
    return _response_text(payload)
