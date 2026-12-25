from datetime import datetime

import pytest

from weather_app.gui.i18n import TEXTS, Language
from weather_app.gui.labels import (
    CITY_NAMES,
    city_label,
    city_query,
    fetched_at_label,
    temperature_label,
)
from weather_app.models.condition import Condition
from weather_app.services.weather_service import WeatherErrorKind


def test_city_label_translates_known_city_only() -> None:
    assert city_label("Hiroshima", Language.JAPANESE) == "広島"
    assert city_label("Hiroshima", Language.ENGLISH) == "Hiroshima"
    assert city_label("Lisbon", Language.JAPANESE) == "Lisbon"


def test_city_label_handles_api_spelling() -> None:
    assert city_label("Ōtsu", Language.JAPANESE) == "大津"
    assert city_label("Gifu City", Language.ENGLISH) == "Gifu"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("東京", "Tokyo,JP"),
        ("東京都", "Tokyo,JP"),
        ("京都", "Kyoto,JP"),
        ("京都府", "Kyoto,JP"),
        ("高知", "Kochi,JP"),
        ("パリ", "Paris"),
        ("ローマ", "Rome,IT"),
        ("Tokyo", "Tokyo"),
        ("四日市", "四日市"),
    ],
)
def test_city_query(text: str, expected: str) -> None:
    assert city_query(text) == expected


def test_japanese_city_names_are_unique() -> None:
    assert len(set(CITY_NAMES.values())) == len(CITY_NAMES)


@pytest.mark.parametrize("language", list(Language))
def test_every_language_covers_all_conditions_and_errors(language: Language) -> None:
    assert set(TEXTS[language].conditions) == set(Condition)
    assert set(TEXTS[language].errors) == set(WeatherErrorKind)


def test_temperature_label_rounds_and_formats_minus() -> None:
    assert temperature_label(23.51) == "23.5"
    assert temperature_label(-3.2) == "−3.2"
    assert temperature_label(-0.04) == "0.0"


def test_fetched_at_label() -> None:
    value = datetime(2026, 12, 25, 7, 5)
    assert fetched_at_label(value, Language.JAPANESE) == "12月25日 7:05 に取得"
    assert fetched_at_label(value, Language.ENGLISH) == "Fetched Dec 25, 7:05"
