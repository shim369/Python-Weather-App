from enum import StrEnum


class Condition(StrEnum):
    """窓に描く天気の種類。画面に表示する名前は gui/i18n.py にある"""

    CLEAR = "clear"
    CLOUDS = "clouds"
    RAIN = "rain"
    SNOW = "snow"
    THUNDER = "thunder"
    FOG = "fog"

    @classmethod
    def from_description(cls, description: str) -> Condition:
        """
        OpenWeather APIの英語の説明文を天気の種類に変換します。
        履歴にも同じ説明文が保存されているため、DBの変更なしで過去分にも使えます。

        >>> Condition.from_description("light rain").value
        'rain'
        >>> Condition.from_description("few clouds").value
        'clear'
        """
        text = description.lower()

        # 上から順に判定する（"thunderstorm with rain" は雨ではなく雷雨）
        for condition, keywords in _KEYWORDS:
            if any(keyword in text for keyword in keywords):
                return condition

        return cls.CLOUDS


_KEYWORDS: tuple[tuple[Condition, tuple[str, ...]], ...] = (
    (Condition.THUNDER, ("thunder", "squall", "tornado")),
    (Condition.SNOW, ("snow", "sleet")),
    (Condition.RAIN, ("rain", "drizzle")),
    (Condition.FOG, ("mist", "fog", "haze", "smoke", "dust", "sand", "ash")),
    (Condition.CLEAR, ("clear", "few clouds")),
    (Condition.CLOUDS, ("cloud",)),
)
