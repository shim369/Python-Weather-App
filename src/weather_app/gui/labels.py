"""Weatherの値を画面表示用の文字列に変換する関数"""

from datetime import datetime

# APIが返す都市名 → 日本語名。載っていない都市はAPIの表記のまま表示する
CITY_NAMES = {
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
    "Bangkok": "バンコク", "Seoul": "ソウル", "Taipei": "台北", "Beijing": "北京",
    "Shanghai": "上海", "Hong Kong": "香港", "Singapore": "シンガポール",
    "Sydney": "シドニー", "London": "ロンドン", "Paris": "パリ", "Berlin": "ベルリン",
    "Rome": "ローマ", "New York": "ニューヨーク", "Los Angeles": "ロサンゼルス",
    "San Francisco": "サンフランシスコ", "Honolulu": "ホノルル",
}


def city_label(city: str) -> str:
    """
    >>> city_label("Tokyo")
    '東京'
    >>> city_label("Lisbon")
    'Lisbon'
    """
    return CITY_NAMES.get(city, city)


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


def fetched_at_label(value: datetime) -> str:
    """
    >>> fetched_at_label(datetime(2026, 12, 25, 7, 5))
    '12月25日 7:05 に取得'
    """
    return f"{value.month}月{value.day}日 {value.hour}:{value.minute:02} に取得"
