from datetime import datetime

from weather_app.gui.labels import city_label, fetched_at_label, temperature_label


def test_city_label_translates_known_city_only() -> None:
    assert city_label("Hiroshima") == "広島"
    assert city_label("Lisbon") == "Lisbon"


def test_temperature_label_rounds_and_formats_minus() -> None:
    assert temperature_label(23.51) == "23.5"
    assert temperature_label(-3.2) == "−3.2"
    assert temperature_label(-0.04) == "0.0"


def test_fetched_at_label() -> None:
    assert fetched_at_label(datetime(2026, 12, 25, 7, 5)) == "12月25日 7:05 に取得"
