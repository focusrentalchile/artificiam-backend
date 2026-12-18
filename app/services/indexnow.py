from __future__ import annotations

import json
import logging
from urllib.error import URLError
from urllib.request import Request, urlopen

from app.core.config import Settings

logger = logging.getLogger(__name__)


class IndexNowNotifier:
    """Notify IndexNow-compatible search engines about URL changes."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def notify_urls(self, urls: list[str]) -> None:
        key = (self._settings.indexnow_key or "").strip()
        if not key or not urls:
            return
        host = (
            self._settings.public_site_url.replace("https://", "")
            .replace("http://", "")
            .rstrip("/")
        )
        body = {
            "host": host,
            "key": key,
            "keyLocation": f"https://{host}/{key}.txt",
            "urlList": urls,
        }
        req = Request(
            self._settings.indexnow_endpoint,
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json; charset=utf-8"},
            method="POST",
        )
        try:
            with urlopen(req, timeout=8) as resp:  # noqa: S310 - fixed IndexNow endpoint
                logger.info(
                    "IndexNow notified %s urls status=%s",
                    len(urls),
                    getattr(resp, "status", "?"),
                )
        except (URLError, TimeoutError, OSError) as exc:
            logger.warning("IndexNow ping failed: %s", exc)


def blog_post_url(settings: Settings, slug: str) -> str:
    base = settings.public_site_url.rstrip("/")
    return f"{base}/blog/{slug}"
