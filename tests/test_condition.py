import pytest

from weather_app.models.condition import Condition


@pytest.mark.parametrize(
    ("description", "expected"),
    [
        ("clear sky", Condition.CLEAR),
        ("few clouds", Condition.CLEAR),
        ("overcast clouds", Condition.CLOUDS),
        ("moderate rain", Condition.RAIN),
        ("light intensity drizzle", Condition.RAIN),
        ("light rain and snow", Condition.SNOW),
        ("Sleet", Condition.SNOW),
        ("thunderstorm with light rain", Condition.THUNDER),
        ("mist", Condition.FOG),
        ("volcanic ash", Condition.FOG),
        ("未知の天気", Condition.CLOUDS),
    ],
)
def test_from_description(description: str, expected: Condition) -> None:
    assert Condition.from_description(description) is expected
