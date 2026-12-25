from enum import StrEnum


class Condition(StrEnum):
    """窓に描く天気の種類。値は画面に表示する日本語名"""

    CLEAR = "晴れ"
    CLOUDS = "くもり"
    RAIN = "雨"
    SNOW = "雪"
    THUNDER = "雷雨"
    FOG = "霧"

    @classmethod
    def from_description(cls, description: str) -> Condition:
        """
        OpenWeather APIの英語の説明文を天気の種類に変換します。
        履歴にも同じ説明文が保存されているため、DBの変更なしで過去分にも使えます。

        >>> Condition.from_description("light rain").value
        '雨'
        >>> Condition.from_description("few clouds").value
        '晴れ'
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
