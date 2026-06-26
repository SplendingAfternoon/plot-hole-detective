"""Run blocking calls with a hard timeout."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeoutError
from typing import Callable, TypeVar

T = TypeVar("T")


def call_with_timeout(
    fn: Callable[..., T],
    timeout_sec: float,
    *args,
    **kwargs,
) -> T:
    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(fn, *args, **kwargs)
        try:
            return future.result(timeout=timeout_sec)
        except FuturesTimeoutError as exc:
            raise TimeoutError(
                f"{fn.__name__} exceeded {timeout_sec:.0f}s timeout"
            ) from exc
