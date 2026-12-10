import threading
import time
from functools import lru_cache

from langchain_google_genai import ChatGoogleGenerativeAI

import config
from tools.retry import AuthError, InvalidRequestError, TransientError, with_retry

_lock = threading.Lock()
_last_call = 0.0


def _throttle():
    """Spaces out calls so the free-tier requests-per-minute limit is not hit."""
    global _last_call
    with _lock:
        wait = config.LLM_MIN_INTERVAL - (time.time() - _last_call)
        if wait > 0:
            time.sleep(wait)
        _last_call = time.time()


@lru_cache(maxsize=4)
def get_llm(model: str):
    return ChatGoogleGenerativeAI(model=model, timeout=config.LLM_TIMEOUT, max_retries=0, temperature=0)


def _classify(exc: Exception) -> Exception:
    msg = str(exc).lower()
    if any(k in msg for k in ("api key", "api_key", "permission", "unauthenticated", "401", "403")):
        return AuthError(f"LLM credentials problem: {type(exc).__name__}")
    if any(k in msg for k in ("429", "quota", "resource", "500", "503", "unavailable",
                              "timeout", "timed out", "deadline", "overloaded")):
        return TransientError(f"LLM temporary failure: {type(exc).__name__}")
    return InvalidRequestError(f"LLM request failed: {type(exc).__name__}: {str(exc)[:150]}")


@with_retry
def ask_structured(schema, system: str, user: str, strong: bool = False):
    """One LLM call that must return a validated Pydantic object."""
    model = config.GEMINI_MODEL_STRONG if strong else config.GEMINI_MODEL
    _throttle()
    try:
        result = get_llm(model).with_structured_output(schema).invoke([("system", system), ("human", user)])
    except Exception as exc:  # noqa: BLE001
        raise _classify(exc) from exc
    if result is None:
        raise TransientError("LLM returned an empty/invalid structured output")
    return result