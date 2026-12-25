"""Интеграционные тесты: нужны запущенные Marketplace и Recommendations."""
import json
import os
from urllib.request import urlopen

BASE_URL = os.getenv("MARKETPLACE_URL", "http://localhost:8000")


def test_homepage_renders_three_books():
    with urlopen(f"{BASE_URL}/", timeout=5) as response:
        page = response.read().decode("utf-8")
    assert "<title>Online Books For You</title>" in page
    assert page.count("<li>") == 3


def test_api_returns_recommendations():
    url = f"{BASE_URL}/api/v1/recommendations?user_id=1&category=science_fiction&max_results=2"
    with urlopen(url, timeout=5) as response:
        assert response.status == 200
        books = json.load(response)
    assert len(books) == 2
    assert set(books[0]) == {"id", "title"}


def test_category():
    with urlopen(f"{BASE_URL}/?category=self_help", timeout=5) as response:
        assert "Man's Search for Meaning".replace("'", "&#x27;") in response.read().decode()


def test_invalid_argument():
    import asyncio
    import grpc
    from fastapi import HTTPException
    from marketplace import fetch_recommendations, RecommendationsStub
    import pytest

    async def check():
        host = os.getenv("RECOMMENDATIONS_HOST", "127.0.0.1")
        port = os.getenv("RECOMMENDATIONS_PORT", "50051")
        async with grpc.aio.insecure_channel(f"{host}:{port}") as channel:
            with pytest.raises(HTTPException) as exc:
                await fetch_recommendations(RecommendationsStub(channel), 1, "mystery", 0)
            assert exc.value.status_code == 400
    asyncio.run(check())
