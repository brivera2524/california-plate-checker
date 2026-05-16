from types import SimpleNamespace

import pytest

from plate_checker.plate_generator import generate_plates_from_topic


class FakeCompletions:
    def __init__(self, content):
        self.content = content

    async def create(self, **kwargs):
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(content=self.content)
                )
            ]
        )


class FakeOpenAIClient:
    content = '{"plates": []}'

    def __init__(self, api_key):
        self.api_key = api_key
        self.chat = SimpleNamespace(
            completions=FakeCompletions(self.content)
        )


@pytest.mark.asyncio
async def test_generate_plates_from_topic_parses_valid_json(monkeypatch):
    FakeOpenAIClient.content = '{"plates": ["CAT", "bad-plate", "12345678", "SURFER"]}'
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr("plate_checker.plate_generator.AsyncOpenAI", FakeOpenAIClient)

    plates = await generate_plates_from_topic("animals", 4)

    assert plates == ["cat", "surfer"]


@pytest.mark.asyncio
async def test_generate_plates_from_topic_handles_malformed_json(monkeypatch):
    FakeOpenAIClient.content = "not json"
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr("plate_checker.plate_generator.AsyncOpenAI", FakeOpenAIClient)

    plates = await generate_plates_from_topic("animals", 4)

    assert plates == []


@pytest.mark.asyncio
async def test_generate_plates_from_topic_handles_missing_plates_key(monkeypatch):
    FakeOpenAIClient.content = '{"ideas": ["CAT"]}'
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr("plate_checker.plate_generator.AsyncOpenAI", FakeOpenAIClient)

    plates = await generate_plates_from_topic("animals", 4)

    assert plates == []


@pytest.mark.asyncio
async def test_generate_plates_from_topic_handles_invalid_plates_value(monkeypatch):
    FakeOpenAIClient.content = '{"plates": "CAT"}'
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr("plate_checker.plate_generator.AsyncOpenAI", FakeOpenAIClient)

    plates = await generate_plates_from_topic("animals", 4)

    assert plates == []
