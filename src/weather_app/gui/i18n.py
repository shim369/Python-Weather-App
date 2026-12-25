"""画面の表示言語と、言語ごとの文言"""

from dataclasses import dataclass
from enum import StrEnum

from weather_app.models.condition import Condition
from weather_app.services.weather_service import WeatherErrorKind


class Language(StrEnum):
    """値は切り替えボタンに表示する名前"""

    ENGLISH = "English"
    JAPANESE = "日本語"


DEFAULT_LANGUAGE = Language.ENGLISH


@dataclass(frozen=True, slots=True)
class Texts:
    placeholder: str
    search: str
    searching: str
    welcome: str
    city_required: str
    title: str
    humidity: str
    history: str
    history_empty: str
    conditions: dict[Condition, str]
    errors: dict[WeatherErrorKind, str]


TEXTS = {
    Language.ENGLISH: Texts(
        placeholder="Enter a city",
        search="Search",
        searching="...",
        welcome="Which\ncity's sky?",
        city_required="Please enter a city name.",
        title="{condition} in {city}",
        humidity="Humidity",
        history="Windows you've looked through",
        history_empty="Windows for the cities you search will line up here",
        conditions={
            Condition.CLEAR: "Clear",
            Condition.CLOUDS: "Cloudy",
            Condition.RAIN: "Rain",
            Condition.SNOW: "Snow",
            Condition.THUNDER: "Storm",
            Condition.FOG: "Fog",
        },
        errors={
            WeatherErrorKind.MISSING_KEY: "The API key is not set. Please check your .env file.",
            WeatherErrorKind.NOT_FOUND: "City not found. Please check the name.",
            WeatherErrorKind.API: "The weather API returned an error. ({status})",
            WeatherErrorKind.NETWORK: "Could not get the weather. Please check your connection.",
        },
    ),
    Language.JAPANESE: Texts(
        placeholder="都市名を入力",
        search="検索",
        searching="検索中",
        welcome="見たい空は\nどの街?",
        city_required="都市名を入力してください",
        title="{city}は{condition}",
        humidity="湿度",
        history="これまでに見た窓",
        history_empty="検索した街の窓が、ここに並びます",
        conditions={
            Condition.CLEAR: "晴れ",
            Condition.CLOUDS: "くもり",
            Condition.RAIN: "雨",
            Condition.SNOW: "雪",
            Condition.THUNDER: "雷雨",
            Condition.FOG: "霧",
        },
        errors={
            WeatherErrorKind.MISSING_KEY: "APIキーが設定されていません。.env ファイルを確認してください。",
            WeatherErrorKind.NOT_FOUND: "都市が見つかりません。都市名を確認してください。",
            WeatherErrorKind.API: "天気APIでエラーが発生しました。({status})",
            WeatherErrorKind.NETWORK: "天気情報の取得に失敗しました。ネット接続を確認してください。",
        },
    ),
}
