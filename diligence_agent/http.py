"""Small urllib-based HTTP client with retry/backoff and throttling.

Free-tier endpoints (CoinGecko public, GeckoTerminal, public Solana RPC)
rate-limit aggressively, so every call goes through exponential backoff on
HTTP 429 / 5xx / network errors, honouring Retry-After when present.
Failures are raised as HttpError after retries are exhausted -- callers
must handle them and report data gaps honestly instead of fabricating.
"""

from __future__ import annotations

import json
import random
import time
import urllib.error
import urllib.parse
import urllib.request

USER_AGENT = "longtail-diligence-agent/0.1 (CoinGecko x Superteam Long Tail Hackathon)"


class HttpError(Exception):
    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


class HttpClient:
    def __init__(self, min_interval: float = 0.0, timeout: float = 60.0,
                 max_attempts: int = 4, base_delay: float = 3.0):
        self.min_interval = min_interval
        self.timeout = timeout
        self.max_attempts = max_attempts
        self.base_delay = base_delay
        self._last_call = 0.0
        self.request_log: list[str] = []

    def _throttle(self) -> None:
        if self.min_interval <= 0:
            return
        wait = self.min_interval - (time.monotonic() - self._last_call)
        if wait > 0:
            time.sleep(wait)

    def _request(self, req: urllib.request.Request, log_label: str):
        delay = self.base_delay
        last_exc: Exception | None = None
        redirects = 0
        attempt = 0
        while attempt < self.max_attempts:
            attempt += 1
            self._throttle()
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    body = resp.read()
                self._last_call = time.monotonic()
                self.request_log.append(log_label)
                return json.loads(body.decode("utf-8"))
            except urllib.error.HTTPError as exc:
                last_exc = exc
                self._last_call = time.monotonic()
                # urllib will not follow redirects for POST; some public RPC
                # nodes answer 307/308 with a Location. 307/308 preserve the
                # method and body, so re-issue the same request there.
                location = exc.headers.get("Location") if exc.headers else None
                if exc.code in (307, 308) and location and redirects < 3:
                    redirects += 1
                    attempt -= 1  # redirects do not consume retry attempts
                    new_req = urllib.request.Request(
                        location, data=req.data, method=req.get_method())
                    for k, v in req.header_items():
                        if k.lower() != "content-length":
                            new_req.add_header(k, v)
                    req = new_req
                    continue
                if exc.code not in (429, 500, 502, 503, 504) or attempt == self.max_attempts:
                    raise HttpError(f"HTTP {exc.code} for {log_label}", exc.code) from exc
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                wait = float(retry_after) if (retry_after or "").isdigit() else delay
            except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
                last_exc = exc
                self._last_call = time.monotonic()
                if attempt == self.max_attempts:
                    raise HttpError(f"network error for {log_label}: {exc}") from exc
                wait = delay
            time.sleep(wait + random.uniform(0, 1.5))
            delay = min(delay * 2, 30.0)
        raise HttpError(f"request failed for {log_label}: {last_exc}")

    def get_json(self, base: str, path: str, params: dict | None = None,
                 headers: dict | None = None):
        url = base.rstrip("/") + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, method="GET")
        req.add_header("User-Agent", USER_AGENT)
        req.add_header("Accept", "application/json")
        for k, v in (headers or {}).items():
            req.add_header(k, v)
        return self._request(req, f"GET {url.split('?')[0]}")

    def post_json(self, url: str, payload: dict, headers: dict | None = None):
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data, method="POST")
        req.add_header("User-Agent", USER_AGENT)
        req.add_header("Content-Type", "application/json")
        for k, v in (headers or {}).items():
            req.add_header(k, v)
        return self._request(req, f"POST {url} ({payload.get('method', 'rpc')})")
