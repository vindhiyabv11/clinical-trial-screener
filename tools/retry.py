import functools
import random
import time

import config


class ScreenerError(Exception):
    """Base class."""


class TransientError(ScreenerError):
    """Timeouts, 429, 5xx: worth retrying."""


class InvalidRequestError(ScreenerError):
    """Bad request / bad data: do not retry."""


class AuthError(ScreenerError):
    """Bad or missing credentials: do not retry."""


def with_retry(fn):
    """Retry only TransientError, with exponential backoff. Everything else fails fast."""
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        for attempt in range(1, config.MAX_RETRIES + 1):
            try:
                return fn(*args, **kwargs)
            except TransientError:
                if attempt == config.MAX_RETRIES:
                    raise
                time.sleep(config.BACKOFF_BASE * 2 ** (attempt - 1) + random.random() * 0.3)
    return wrapper