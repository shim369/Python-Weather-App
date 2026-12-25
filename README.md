# Python Weather App

**English** | [日本語](README.ja.md)

![Main window: rain over Tokyo, seen through a large window with a cat on the sill](docs/images/main.png)

A desktop app that shows the current weather as the view from a window, built with Python and CustomTkinter.
Search for a city and its sky appears in the large window. Rain and snow actually fall. Cities you searched before line up below as small windows, and clicking one brings it back to the large window.

I built it to practise what the **Python 3 エンジニア認定実践試験** (a Japanese certification exam for Python engineers) covers, using a real API, a GUI and a database.

## Screenshots

The weather shown is sample data.

| Clear | Snow | Thunderstorm |
|---|---|---|
| ![Clear sky over Naha](docs/images/clear.png) | ![Snow over Sapporo](docs/images/snow.png) | ![Thunderstorm over Bangkok](docs/images/thunder.png) |

## Features

- Search the current weather by city name (OpenWeather API), in English or in Japanese for 65 major cities
- Switch the interface between English (default) and Japanese; the app remembers your choice
- Six window scenes: clear, cloudy, rain, snow, thunderstorm and fog, with animated rain and snow
- Temperature in Celsius and Fahrenheit, humidity, and the time the data was fetched
- Search history saved in SQLite, with the latest 30 shown as small windows
- API calls run on a separate thread, so the animation keeps moving during a search
- Everything in the window is drawn with Canvas shapes, with no image files

## Tech stack

| | Stack |
|---|---|
| Language | Python 3.15 |
| GUI | CustomTkinter 6 / Tkinter Canvas |
| HTTP client | httpx |
| Database | SQLite (`sqlite3`) |
| Settings | python-dotenv |
| Package manager | uv |
| Quality | pytest / Ruff / mypy (strict) / GitHub Actions |

## Getting started

You need [uv](https://docs.astral.sh/uv/) and an [OpenWeather](https://openweathermap.org/api) API key.

```bash
git clone https://github.com/shim369/Python-Weather-App.git
cd Python-Weather-App
uv sync
```

Copy `.env.example` to `.env` and replace `your_api_key` with your key:

```bash
cp .env.example .env
```

Start the app:

```bash
uv run weather-app
```

The search history and language setting are saved to `weather.db` and daily logs to `logs/`, both in the folder you start the app from. The API key is never written to the logs.

## Tests and checks

```bash
uv run ruff check .
uv run mypy .
uv run pytest
uv run pytest --doctest-modules src   # examples in docstrings
```

The tests mock the API, so they make no network calls, but `OPENWEATHER_API_KEY` must be set to some value.
GitHub Actions runs Ruff, mypy and pytest on every push and pull request to `main`.

## Project structure

```text
src/weather_app/
├── main.py                      # entry point; wires up the dependencies
├── gui/
│   ├── app.py                   # main window
│   ├── sky_window.py            # draws and animates the window view
│   ├── i18n.py                  # English and Japanese interface text
│   ├── labels.py                # city names, temperatures and dates
│   └── theme.py                 # colors and font
├── models/
│   ├── weather.py               # one weather record
│   └── condition.py             # API description → scene to draw
├── services/
│   └── weather_service.py       # OpenWeather API client
├── database/
│   └── weather_repository.py    # search history in SQLite
└── utils/                       # logging and decorators
tests/
docs/                            # design documents (Japanese)
```

`WeatherService` and `WeatherRepository` are passed into the GUI class (dependency injection), which keeps the API, database and screen code separate.

## What I practised

- **Python:** dataclass, enum, datetime / zoneinfo, type hints, exception handling, decorators (`functools.wraps`), logging
- **Design:** dependency injection, the repository pattern, separation of concerns
- **Testing:** pytest, doctest, `unittest.mock`, in-memory SQLite

## Ideas for later

- Test coverage with pytest-cov
- Async API calls
- Five-day forecast
- Favourite cities

## License

[MIT](LICENSE)
