import types
import asyncio
import pytest

from plate_checker.worker import Worker
from plate_checker.config import CHECK_URL_YARL, PAYLOAD_TEMPLATE


class FakeResponse:
    def __init__(self, status=200, json_data=None):
        self.status = status
        self._json = json_data or {}
    async def __aenter__(self): return self
    async def __aexit__(self, *exc): return False
    async def json(self, content_type=None): return self._json


class FakeCookieJar:
    def filter_cookies(self, url):
        return {"JSESSIONID": types.SimpleNamespace(value="abc123")}


class FakeSession:
    """Mimics aiohttp.ClientSession for our narrow use-case.
    post(...) returns an async context manager (FakeResponse), like aiohttp allows.
    """
    def __init__(self, responses):
        self._responses = list(responses)  # queue of FakeResponse
        self.cookie_jar = FakeCookieJar()
    def post(self, *args, **kwargs):
        # Return a FakeResponse directly (it implements async CM)
        if not self._responses:
            return FakeResponse(status=200, json_data={})
        return self._responses.pop(0)
    async def close(self): pass


@pytest.mark.asyncio
async def test_update_payload_assigns_chars():
    q = asyncio.Queue()
    # Construct Worker with a fake session directly (bypass .create)
    sess = FakeSession([FakeResponse(status=200, json_data={"ok": True})])
    w = Worker(sess, q)

    payload = w.update_payload("abc")
    # Keeps template keys, fills plateChar0.. with chars
    assert payload["plateChar0"] == "a"
    assert payload["plateChar1"] == "b"
    assert payload["plateChar2"] == "c"
    # Unused positions remain default ""
    for i in range(len("abc"), int(PAYLOAD_TEMPLATE["plateLength"])):
        assert payload[f"plateChar{i}"] == ""


@pytest.mark.asyncio
async def test_get_plate_status_available():
    q = asyncio.Queue()
    # First call not used here (we instantiate Worker directly), second call returns AVAILABLE
    sess = FakeSession([FakeResponse(status=200, json_data={"code": "AVAILABLE"})])
    w = Worker(sess, q)

    status = await w.get_plate_status("cat")
    assert status == "AVAILABLE"


@pytest.mark.asyncio
async def test_worker_create_initializes_session(monkeypatch):
    import plate_checker.worker as worker_mod

    def fake_client_session():
        return FakeSession([FakeResponse(status=200, json_data={"ok": True})])

    # Include ClientConnectionError in the namespace to satisfy except clause
    monkeypatch.setattr(
        worker_mod,
        "aiohttp",
        types.SimpleNamespace(ClientSession=fake_client_session, ClientConnectionError=Exception)
    )

    q = asyncio.Queue()
    w = await Worker.create(q)
    assert w.id == "abc123"


@pytest.mark.asyncio
async def test_worker_create_raises_on_non_200(monkeypatch):
    import plate_checker.worker as worker_mod

    def fake_client_session_bad():
        return FakeSession([FakeResponse(status=500, json_data={})])

    monkeypatch.setattr(
        worker_mod,
        "aiohttp",
        types.SimpleNamespace(ClientSession=fake_client_session_bad, ClientConnectionError=Exception)
    )

    q = asyncio.Queue()
    with pytest.raises(Exception) as ei:
        await Worker.create(q)
    assert "Failed to initialize session" in str(ei.value)

@pytest.mark.asyncio
async def test_process_task_aggregates(monkeypatch):
    # always AVAILABLE
    sess = FakeSession([FakeResponse(status=200, json_data={"code":"AVAILABLE"})] * 10)
    w = Worker(sess, asyncio.Queue())
    await w.queue.put("cat"); await w.queue.put("dog"); await w.queue.put(None)
    out = await w.process_task()
    assert out == {"cat":"AVAILABLE", "dog":"AVAILABLE"}