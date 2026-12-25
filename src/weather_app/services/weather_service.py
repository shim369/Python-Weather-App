import os
from datetime import datetime
from enum import StrEnum
from zoneinfo import ZoneInfo

import httpx
from dotenv import load_dotenv

from weather_app.models.weather import Weather
from weather_app.utils.logger import get_logger

load_dotenv()
logger = get_logger(__name__)

API_URL = "https://api.openweathermap.org/data/2.5/weather"


class WeatherErrorKind(StrEnum):
    MISSING_KEY = "missing_key"
    NOT_FOUND = "not_found"
    API = "api"
    NETWORK = "network"


class WeatherError(RuntimeError):
    """天気を取得できなかった理由。画面に出す文言は表示言語に合わせてGUI側で決める"""

    def __init__(self, kind: WeatherErrorKind, status: int | None = None) -> None:
        super().__init__(kind.value if status is None else f"{kind.value} ({status})")
        self.kind = kind
        self.status = status


class WeatherService:

    def fetch_weather(self, city: str, current_time: datetime | None = None) -> Weather:
        try:
            API_KEY = os.getenv("OPENWEATHER_API_KEY")

            if not API_KEY:
                raise WeatherError(WeatherErrorKind.MISSING_KEY)

            response = httpx.get(
                API_URL,
                params={"q": city, "units": "metric", "appid": API_KEY},
            )

            response.raise_for_status()

            data = response.json()

            if current_time is None:
                current_time = datetime.now(ZoneInfo("Asia/Tokyo"))

            logger.info("天気情報を取得しました: %s", city)

            return Weather(
                city=data["name"],
                description=data["weather"][0]["description"],
                temperature=data["main"]["temp"],
                humidity=data["main"]["humidity"],
                fetched_at=current_time,
            )

        except httpx.HTTPStatusError as e:
            # ユーザーの入力ミス（404など）や一時的なAPIエラーは警告ログにする
            # 例外の文字列はAPIキー入りのURLを含むため、ステータスコードだけを記録する
            logger.warning("APIステータスエラーが発生しました: %s", e.response.status_code)
            status = e.response.status_code
            kind = WeatherErrorKind.NOT_FOUND if status == 404 else WeatherErrorKind.API
            raise WeatherError(kind, status) from e

        except httpx.RequestError as e:
            # ネットワークが切れているなどの致命的な通信失敗はエラーログにする
            logger.error("ネットワーク通信に失敗しました: %s", e)
            raise WeatherError(WeatherErrorKind.NETWORK) from e
