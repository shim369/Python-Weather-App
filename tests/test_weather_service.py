import logging
from typing import Any
from unittest.mock import patch

import httpx
import pytest

from weather_app.services.weather_service import WeatherService


@patch("weather_app.services.weather_service.httpx.get")
def test_fetch_weather_success(mock_get: Any) -> None:
    mock_get.return_value.json.return_value = {
        "name": "Tokyo",
        "weather": [{"description": "clear sky"}],
        "main": {
            "temp": 25.5,
            "humidity": 60
        }
    }

    # 1. 【実行】本物のサービスを作って、メソッドを呼び出す
    service = WeatherService()
    result = service.fetch_weather("Tokyo")

    # 2. 【検証】返ってきた result（Weatherオブジェクト）の中身をアサートする
    assert result.city == "Tokyo"
    assert result.temperature == 25.5
    assert result.description == "clear sky"
    assert result.humidity == 60


@patch("weather_app.services.weather_service.httpx.get")
def test_api_key_is_not_logged_on_status_error(
    mock_get: Any, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """APIがエラーを返しても、キーがログにも画面のメッセージにも出ないかテスト"""
    monkeypatch.setenv("OPENWEATHER_API_KEY", "secret-key")
    request = httpx.Request("GET", "https://example.com/weather?appid=secret-key")
    mock_get.return_value = httpx.Response(404, request=request)

    with caplog.at_level(logging.DEBUG), pytest.raises(RuntimeError) as error:
        WeatherService().fetch_weather("Nowhere")

    assert "404" in caplog.text
    assert "secret-key" not in caplog.text
    assert "secret-key" not in str(error.value)
