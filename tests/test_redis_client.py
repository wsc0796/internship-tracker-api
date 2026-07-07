import importlib

import redis


def test_get_redis_returns_client_on_success(monkeypatch):
    import src.cache.redis_client as mod

    importlib.reload(mod)

    called_url: str | None = None

    class FakeRedis:
        @staticmethod
        def from_url(url, **kwargs):
            nonlocal called_url
            called_url = url
            return FakeRedis()

        def ping(self):
            return True

    monkeypatch.setattr(redis, "Redis", FakeRedis)
    monkeypatch.setattr(mod, "_redis_client", None)

    client = mod.get_redis()

    assert client is not None
    assert called_url == "redis://localhost:6379/0"


def test_get_redis_returns_none_on_failure(monkeypatch):
    import src.cache.redis_client as mod

    importlib.reload(mod)

    class FailingRedis:
        @staticmethod
        def from_url(url, **kwargs):
            raise OSError("connection refused")

    monkeypatch.setattr(redis, "Redis", FailingRedis)
    monkeypatch.setattr(mod, "_redis_client", None)

    client = mod.get_redis()

    assert client is None


def test_get_redis_reuses_cached_client(monkeypatch):
    import src.cache.redis_client as mod

    importlib.reload(mod)

    call_count = 0

    class CountingRedis:
        @staticmethod
        def from_url(url, **kwargs):
            nonlocal call_count
            call_count += 1
            return CountingRedis()

        def ping(self):
            return True

    monkeypatch.setattr(redis, "Redis", CountingRedis)
    monkeypatch.setattr(mod, "_redis_client", None)

    client1 = mod.get_redis()
    client2 = mod.get_redis()

    assert client1 is client2
    assert call_count == 1
