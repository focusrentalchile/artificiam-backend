from app.core.config import Settings
from app.services.indexnow import IndexNowNotifier, blog_post_url


def test_blog_post_url_builds_public_path():
    settings = Settings(public_site_url="https://artificiam.com")
    assert blog_post_url(settings, "ia-para-pymes") == "https://artificiam.com/blog/ia-para-pymes"


def test_indexnow_skips_when_key_missing(monkeypatch):
    called = []

    def fake_urlopen(*_args, **_kwargs):
        called.append(True)
        raise AssertionError("should not call IndexNow without key")

    monkeypatch.setattr("app.services.indexnow.urlopen", fake_urlopen)
    IndexNowNotifier(Settings(indexnow_key="")).notify_urls(["https://artificiam.com/blog/x"])
    assert called == []
