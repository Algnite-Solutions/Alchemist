import random
import time
from datetime import date

import httpx


class PaperIgnitionClient:
    _RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}
    _MAX_RETRY_AFTER_SECONDS = 30.0

    def __init__(
        self,
        base_url: str,
        api_key: str,
        *,
        max_attempts: int = 3,
        backoff_base: float = 0.5,
    ):
        if max_attempts < 1:
            raise ValueError("max_attempts must be at least 1")
        self._base_url = base_url.rstrip("/")
        self._headers = {
            "Content-Type": "application/json",
            "X-API-Key": api_key,
        }
        self._max_attempts = max_attempts
        self._backoff_base = backoff_base
        self._client = httpx.Client(headers=self._headers)

    def close(self):
        self._client.close()

    def _retry_delay(self, attempt: int, response: httpx.Response | None = None) -> float | None:
        if response is not None and response.status_code == 429:
            retry_after = response.headers.get("Retry-After")
            if retry_after:
                try:
                    delay = float(retry_after)
                except ValueError:
                    delay = None
                if delay is not None:
                    if delay > self._MAX_RETRY_AFTER_SECONDS:
                        return None
                    return max(0.0, delay)

        delay = self._backoff_base * (2 ** (attempt - 1))
        return delay + random.uniform(0, delay * 0.25)

    def _request(self, method: str, path: str, *, timeout: float, **kwargs) -> httpx.Response:
        url = f"{self._base_url}{path}"
        for attempt in range(1, self._max_attempts + 1):
            response = None
            try:
                response = self._client.request(method, url, timeout=timeout, **kwargs)
            except httpx.TransportError:
                if attempt == self._max_attempts:
                    raise
            else:
                if response.status_code not in self._RETRYABLE_STATUS_CODES:
                    response.raise_for_status()
                    return response
                if attempt == self._max_attempts:
                    response.raise_for_status()

            delay = self._retry_delay(attempt, response)
            if delay is None:
                response.raise_for_status()
            if response is not None:
                response.close()
            time.sleep(delay)

        raise RuntimeError("request retry loop exited unexpectedly")

    @staticmethod
    def _published_date_filters(published_from: str | None, published_to: str | None):
        if published_from is None and published_to is None:
            return None

        start = date.fromisoformat(published_from) if published_from else date.min
        end = date.fromisoformat(published_to) if published_to else date.max
        if start > end:
            raise ValueError("--from-date must not be later than --to-date")

        return {
            "include": {
                "published_date": [
                    f"{start.isoformat()} 00:00:00+00:00",
                    f"{end.isoformat()} 23:59:59.999999+00:00",
                ]
            }
        }

    def find_similar(
        self,
        query: str,
        top_k: int = 10,
        similarity_cutoff: float = 0.1,
        published_from: str | None = None,
        published_to: str | None = None,
    ):
        payload = {"query": query, "top_k": top_k, "similarity_cutoff": similarity_cutoff}
        filters = self._published_date_filters(published_from, published_to)
        if filters is not None:
            payload["filters"] = filters
        resp = self._request(
            "POST",
            "/api/papers/find_similar",
            json=payload,
            timeout=30.0,
        )
        return resp.json()

    def find_similar_bm25(
        self,
        query: str,
        top_k: int = 10,
        published_from: str | None = None,
        published_to: str | None = None,
    ):
        payload = {"query": query, "top_k": top_k}
        filters = self._published_date_filters(published_from, published_to)
        if filters is not None:
            payload["filters"] = filters
        resp = self._request(
            "POST",
            "/api/papers/find_similar_bm25",
            json=payload,
            timeout=30.0,
        )
        return resp.json()

    def _get_papers_by_date_page(self, published_date: str, cursor: str | None = None):
        """Fetch one backend page; keep pagination out of the user-facing CLI for now."""
        date.fromisoformat(published_date)

        params = {"published_date": published_date, "limit": 100}
        if cursor:
            params["cursor"] = cursor
        resp = self._request(
            "GET",
            "/api/papers/by-date",
            params=params,
            timeout=30.0,
        )
        return resp.json()

    def get_all_papers_by_date(self, published_date: str):
        papers = []
        cursor = None
        seen_cursors = set()
        expected_total = None
        timezone = "UTC"

        while True:
            page = self._get_papers_by_date_page(published_date, cursor)
            if page.get("date") != published_date:
                raise RuntimeError("PaperIgnition returned a mismatched publication date")
            if expected_total is None:
                expected_total = page.get("total")
                timezone = page.get("timezone", "UTC")
            elif page.get("total") != expected_total:
                raise RuntimeError("PaperIgnition total changed during pagination")

            papers.extend(page.get("papers", []))
            cursor = page.get("next_cursor")
            if cursor is None:
                break
            if cursor in seen_cursors:
                raise RuntimeError("PaperIgnition returned a repeated pagination cursor")
            seen_cursors.add(cursor)

        if len(papers) != expected_total:
            raise RuntimeError(f"Expected {expected_total} papers but retrieved {len(papers)}")
        return {
            "date": published_date,
            "timezone": timezone,
            "total": expected_total,
            "papers": papers,
        }

    def get_paper_metadata(self, doc_id: str):
        resp = self._request(
            "GET",
            f"/api/papers/metadata/{doc_id}",
            timeout=15.0,
        )
        return resp.json()

    def get_paper_content(self, paper_id: str):
        resp = self._request(
            "GET",
            f"/api/papers/content/{paper_id}",
            timeout=15.0,
        )
        return resp.text

    def get_paper_full_text(self, doc_id: str):
        resp = self._request(
            "GET",
            f"/api/papers/full_text/{doc_id}",
            timeout=30.0,
        )
        return resp.text

    def get_recommendations(self, username: str, limit: int = 50):
        resp = self._request(
            "GET",
            f"/api/digests/recommendations/{username}",
            params={"limit": limit},
            timeout=15.0,
        )
        return resp.json()

    def get_blog_content(self, paper_id: str, username: str):
        resp = self._request(
            "GET",
            f"/api/digests/blog_content/{paper_id}/{username}",
            timeout=15.0,
        )
        return resp.text
