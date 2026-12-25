"""Weatherの値を画面表示用の文字列に変換する関数"""

from datetime import datetime

from weather_app.gui.i18n import Language

# 都市の英語名 → 日本語名。載っていない都市はAPIの表記のまま表示する
JAPANESE_CITIES = {
    "Sapporo": "札幌", "Aomori": "青森", "Morioka": "盛岡", "Sendai": "仙台",
    "Akita": "秋田", "Yamagata": "山形", "Fukushima": "福島", "Mito": "水戸",
    "Utsunomiya": "宇都宮", "Maebashi": "前橋", "Saitama": "さいたま", "Chiba": "千葉",
    "Tokyo": "東京", "Yokohama": "横浜", "Kawasaki": "川崎", "Niigata": "新潟",
    "Toyama": "富山", "Kanazawa": "金沢", "Fukui": "福井", "Kofu": "甲府",
    "Nagano": "長野", "Gifu": "岐阜", "Shizuoka": "静岡", "Nagoya": "名古屋",
    "Tsu": "津", "Otsu": "大津", "Kyoto": "京都", "Osaka": "大阪", "Kobe": "神戸",
    "Himeji": "姫路", "Nara": "奈良", "Wakayama": "和歌山", "Tottori": "鳥取",
    "Matsue": "松江", "Okayama": "岡山", "Hiroshima": "広島", "Yamaguchi": "山口",
    "Tokushima": "徳島", "Takamatsu": "高松", "Matsuyama": "松山", "Kochi": "高知",
    "Fukuoka": "福岡", "Saga": "佐賀", "Nagasaki": "長崎", "Kumamoto": "熊本",
    "Oita": "大分", "Miyazaki": "宮崎", "Kagoshima": "鹿児島", "Naha": "那覇",
}
WORLD_CITIES = {
    "Bangkok": "バンコク", "Seoul": "ソウル", "Taipei": "台北", "Beijing": "北京",
    "Shanghai": "上海", "Hong Kong": "香港", "Singapore": "シンガポール",
    "Sydney": "シドニー", "London": "ロンドン", "Paris": "パリ", "Berlin": "ベルリン",
    "Rome": "ローマ", "New York": "ニューヨーク", "Los Angeles": "ロサンゼルス",
    "San Francisco": "サンフランシスコ", "Honolulu": "ホノルル",
}
CITY_NAMES = JAPANESE_CITIES | WORLD_CITIES

# APIが英語名と違う表記を返す都市
CITY_ALIASES = {"Gifu City": "Gifu", "Ōtsu": "Otsu", "Tottori-shi": "Tottori", "Ōita": "Oita"}

# 日本語名 → APIに渡す検索語。"Kochi" などは海外にもあるため、日本の都市には国名を付ける
_CITY_QUERIES = {name: f"{city},JP" for city, name in JAPANESE_CITIES.items()} | {
    name: city for city, name in WORLD_CITIES.items()
}
_CITY_QUERIES["ローマ"] = "Rome,IT"  # "Rome" だけではアメリカの同名の街になる

_MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def city_query(text: str) -> str:
    """
    入力された日本語の都市名を、APIで検索できる英語名に変換する。
    対応表にない都市は入力のまま返す

    >>> city_query("東京")
    'Tokyo,JP'
    >>> city_query("大阪市")
    'Osaka,JP'
    >>> city_query("Lisbon")
    'Lisbon'
    """
    if text in _CITY_QUERIES:
        return _CITY_QUERIES[text]
    if text.endswith(("都", "府", "県", "市")):
        return _CITY_QUERIES.get(text[:-1], text)
    return text


def city_label(city: str, language: Language) -> str:
    """
    >>> city_label("Tokyo", Language.JAPANESE)
    '東京'
    >>> city_label("Tokyo", Language.ENGLISH)
    'Tokyo'
    """
    city = CITY_ALIASES.get(city, city)
    return CITY_NAMES.get(city, city) if language is Language.JAPANESE else city


def temperature_label(value: float) -> str:
    """
    小数第1位までに丸め、マイナスは見やすい記号（U+2212）にする

    >>> temperature_label(23.51)
    '23.5'
    >>> temperature_label(-0.04)
    '0.0'
    """
    rounded = round(value, 1) + 0.0  # -0.0 を 0.0 にそろえる
    return f"{rounded:.1f}".replace("-", "−")


def fetched_at_label(value: datetime, language: Language) -> str:
    """
    >>> fetched_at_label(datetime(2026, 12, 25, 7, 5), Language.JAPANESE)
    '12月25日 7:05 に取得'
    >>> fetched_at_label(datetime(2026, 12, 25, 7, 5), Language.ENGLISH)
    'Fetched Dec 25, 7:05'
    """
    if language is Language.ENGLISH:
        return f"Fetched {_MONTHS[value.month - 1]} {value.day}, {value.hour}:{value.minute:02}"
    return f"{value.month}月{value.day}日 {value.hour}:{value.minute:02} に取得"
