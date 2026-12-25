# Python Weather App

[English](README.md) | **日本語**

![メイン画面: 猫が座る大きな窓に、雨の東京が映っている](docs/images/ja/main.png)

現在の天気を「窓の外の景色」として表示する、PythonとCustomTkinterのデスクトップアプリです。
都市を検索すると、その街の空が大きな窓に映り、雨や雪の日は実際に降ります。過去に検索した街は下に小さな窓として並び、クリックするともう一度大きな窓で見られます。

**Python 3 エンジニア認定実践試験**の学習範囲を、外部API・GUI・データベースを使ったアプリ開発を通して学ぶために作りました。

## スクリーンショット

表示している天気はサンプルデータです。

| 晴れ | 雪 | 雷雨 |
|---|---|---|
| ![晴れの那覇](docs/images/ja/clear.png) | ![雪の札幌](docs/images/ja/snow.png) | ![雷雨のバンコク](docs/images/ja/thunder.png) |

## 主な機能

- 都市名で現在の天気を検索（OpenWeather API）。英語のほか、主要65都市は日本語でも検索可能
- 画面の英語・日本語の切り替え（初期設定は英語）。選んだ言語は次回の起動時にも引き継ぐ
- 晴れ・くもり・雨・雪・雷雨・霧の6種類の景色と、雨・雪のアニメーション
- 気温（摂氏・華氏）、湿度、取得日時の表示
- 検索履歴をSQLiteに保存し、最新30件を小さな窓で一覧表示
- API通信は別スレッドで行うため、検索中もアニメーションが止まらない
- 窓の景色は画像ファイルを使わず、すべてCanvasの図形で描画

## 使用技術

| | 技術 |
|---|---|
| 言語 | Python 3.15 |
| GUI | CustomTkinter 6 / Tkinter Canvas |
| HTTPクライアント | httpx |
| データベース | SQLite（`sqlite3`） |
| 設定 | python-dotenv |
| パッケージ管理 | uv |
| 品質管理 | pytest / Ruff / mypy（strict） / GitHub Actions |

## 起動方法

[uv](https://docs.astral.sh/uv/) と [OpenWeather](https://openweathermap.org/api) のAPIキーが必要です。

```bash
git clone https://github.com/shim369/Python-Weather-App.git
cd Python-Weather-App
uv sync
```

`.env.example` を `.env` にコピーし、`your_api_key` を自分のキーに書き換えます。

```bash
cp .env.example .env
```

アプリを起動します。

```bash
uv run weather-app
```

検索履歴と言語の設定は `weather.db` に、ログは日ごとに `logs/` に、どちらも起動したフォルダに保存されます。APIキーはログに出力しません。

## テストと静的解析

```bash
uv run ruff check .
uv run mypy .
uv run pytest
uv run pytest --doctest-modules src   # docstring内の例
```

テストではAPIをモックするため通信は発生しませんが、`OPENWEATHER_API_KEY` に何らかの値が必要です。
GitHub Actionsが、`main` へのpushとpull requestのたびにRuff・mypy・pytestを実行します。

## ディレクトリ構成

```text
src/weather_app/
├── main.py                      # 起動処理。依存関係を組み立てる
├── gui/
│   ├── app.py                   # メイン画面
│   ├── sky_window.py            # 窓の景色の描画とアニメーション
│   ├── i18n.py                  # 英語と日本語の画面の文言
│   ├── labels.py                # 都市名・気温・日時の表示
│   └── theme.py                 # 色とフォント
├── models/
│   ├── weather.py               # 天気情報1件
│   └── condition.py             # APIの説明文 → 描く景色
├── services/
│   └── weather_service.py       # OpenWeather APIとの通信
├── database/
│   └── weather_repository.py    # 検索履歴（SQLite）
└── utils/                       # ログとデコレータ
tests/
docs/                            # 設計資料
```

`WeatherService` と `WeatherRepository` は画面クラスに外から渡し（依存性注入）、API・データベース・画面のコードを分けています。

## 学習したこと

- **Python:** dataclass、enum、datetime / zoneinfo、型ヒント、例外処理、デコレータ（`functools.wraps`）、logging
- **設計:** 依存性注入（DI）、Repositoryパターン、責務分離
- **テスト:** pytest、doctest、`unittest.mock`、インメモリSQLite

## 今後の改善案

- pytest-covによるカバレッジ測定
- 非同期でのAPI通信
- 5日間の天気予報
- お気に入り都市の登録

## ライセンス

[MIT](LICENSE)
