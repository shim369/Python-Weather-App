import tkinter as tk
from concurrent.futures import Future, ThreadPoolExecutor
from functools import partial

import customtkinter as ctk

from weather_app.database.weather_repository import WeatherRepository
from weather_app.gui import theme
from weather_app.gui.i18n import DEFAULT_LANGUAGE, TEXTS, Language
from weather_app.gui.labels import (
    city_label,
    city_query,
    fetched_at_label,
    temperature_label,
)
from weather_app.gui.sky_window import SkyWindow
from weather_app.models.condition import Condition
from weather_app.models.weather import Weather
from weather_app.services.weather_service import WeatherError, WeatherService

# 壁の色が決まっているデザインなので、OSのダークモードには追従しない
ctk.set_appearance_mode("light")

HISTORY_LIMIT = 30
TITLE_WIDTH = 330
TITLE_SIZES = (46, 34, 26)
LANGUAGE_SETTING = "language"


class WeatherApp(ctk.CTk):  # type: ignore[misc]

    def __init__(
        self,
        weather_service: WeatherService,
        weather_repository: WeatherRepository,
    ) -> None:
        """初期化メソッド。外からサービスとリポジトリを安全に注入する（Ch4, Ch5）"""
        super().__init__(fg_color=theme.WALL)

        # 注入されたインスタンスを保持
        self.weather_service = weather_service
        self.weather_repository = weather_repository

        # 通信中も雨や雪が止まらないよう、API呼び出しは別スレッドで行う
        self._executor = ThreadPoolExecutor(max_workers=1)
        self._current: Weather | None = None
        self._histories: list[Weather] = []
        self._error: WeatherError | None = None
        self._language = self._load_language()
        self._texts = TEXTS[self._language]
        self._scale: float = ctk.ScalingTracker.get_widget_scaling(self)

        self.title("Python Weather App")
        self.geometry("1080x760")
        self.minsize(900, 750)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_info()
        self._build_window()
        self._build_history()
        self._build_language_switch()

        self._histories = self._load_histories()
        if self._histories:
            self._show(self._histories[0])
        else:
            self._refresh_history()

    # ----------------------------------------------------
    # 画面の組み立て
    # ----------------------------------------------------
    def _build_info(self) -> None:
        """左上: 検索欄と、いま窓に映っている街の天気"""
        info = ctk.CTkFrame(self, fg_color="transparent", width=TITLE_WIDTH)
        info.grid(row=0, column=0, padx=(48, 20), pady=(48, 0), sticky="nw")

        search = ctk.CTkFrame(info, fg_color=theme.FRAME, corner_radius=4)
        search.pack(anchor="w")
        self.entry = ctk.CTkEntry(
            search, width=226, height=54, border_width=0, corner_radius=4,
            fg_color=theme.FRAME, text_color=theme.INK,
            placeholder_text=self._texts.placeholder, placeholder_text_color=theme.PLACEHOLDER,
            font=self._font(17),
        )
        self.entry.pack(side="left", padx=(6, 0))
        self.entry.bind("<Return>", lambda _event: self._on_search_clicked())
        self.button = ctk.CTkButton(
            search, text=self._texts.search, width=84, height=54, corner_radius=4,
            fg_color=theme.INK, hover_color=theme.INK_HOVER,
            text_color=theme.FRAME, text_color_disabled=theme.FRAME,
            font=self._font(17, bold=True), command=self._on_search_clicked,
        )
        self.button.pack(side="left")

        self.message_label = self._label(info, 14, bold=True, wraplength=TITLE_WIDTH - 30)
        self.message_label.pack(anchor="w", pady=(8, 0))

        self.title_label = self._label(info, 46, bold=True, wraplength=TITLE_WIDTH)
        self.title_label.configure(text=self._texts.welcome)
        self.title_label.pack(anchor="w", pady=(12, 0))

        temperature = ctk.CTkFrame(info, fg_color="transparent")
        temperature.pack(anchor="w")
        self.temperature_label = self._label(temperature, 118, bold=True)
        self.temperature_label.pack(side="left")
        self.unit_label = self._label(temperature, 40, bold=True)
        self.unit_label.pack(side="left", anchor="n", padx=(6, 0), pady=(24, 0))

        self.detail_label = self._label(info, 21, bold=True)
        self.detail_label.pack(anchor="w")
        self.fetched_label = self._label(info, 15)
        self.fetched_label.pack(anchor="w", pady=(8, 0))

    def _build_window(self) -> None:
        """右上: 天気が映る大きな窓"""
        self.sky_window = SkyWindow(
            self, Condition.CLEAR, width=self._px(620), height=self._px(440),
            background=theme.WALL, scenic=True, scale=self._scale,
        )
        self.sky_window.grid(
            row=0, column=1, sticky="nsew",
            padx=(0, self._px(32)), pady=(self._px(48), self._px(28)),
        )

    def _build_history(self) -> None:
        """下: 検索履歴を小さな窓で並べる"""
        lower = ctk.CTkFrame(self, fg_color=theme.WALL_LOWER, corner_radius=0)
        lower.grid(row=1, column=0, columnspan=2, sticky="ew")
        self.history_heading = self._label(lower, 17, bold=True)
        self.history_heading.configure(text=self._texts.history)
        self.history_heading.pack(anchor="w", padx=48, pady=(16, 6))

        self.history_frame = ctk.CTkScrollableFrame(
            lower, orientation="horizontal", height=150, corner_radius=0,
            fg_color=theme.WALL_LOWER,
            scrollbar_button_color=theme.SILL, scrollbar_button_hover_color=theme.INK,
        )
        self.history_frame.pack(fill="x", padx=(36, 0), pady=(0, 8))

    def _build_language_switch(self) -> None:
        """右上: 表示言語の切り替え。右端を窓枠にそろえる"""
        self.language_switch = ctk.CTkSegmentedButton(
            self, values=[language.value for language in Language], height=28, corner_radius=4,
            border_width=0, fg_color=theme.FRAME,
            selected_color=theme.INK, selected_hover_color=theme.INK,
            unselected_color=theme.FRAME, unselected_hover_color=theme.WALL_LOWER,
            font=self._font(13, bold=True), command=self._on_language_changed,
        )
        self.language_switch.set(self._language.value)
        self.language_switch.place(relx=1.0, x=-48, y=10, anchor="ne")
        self._color_language_switch()

    # ----------------------------------------------------
    # 表示の更新
    # ----------------------------------------------------
    def _load_histories(self) -> list[Weather]:
        """データベースから最新の履歴を読み込む"""
        return (self.weather_repository.get_all_history() or [])[:HISTORY_LIMIT]

    def _show(self, weather: Weather) -> None:
        """指定した天気を大きな窓に映す（検索結果・履歴のどちらでも使う）"""
        self._current = weather
        condition = Condition.from_description(weather.description)
        fahrenheit = Weather.celsius_to_fahrenheit(weather.temperature)
        title = self._texts.title.format(
            city=city_label(weather.city, self._language),
            condition=self._texts.conditions[condition],
        )
        self.title_label.configure(text=title, font=self._title_font(title))
        self.temperature_label.configure(text=temperature_label(weather.temperature))
        self.unit_label.configure(text="℃")
        self.detail_label.configure(text=f"{temperature_label(fahrenheit)}℉   {self._texts.humidity} {weather.humidity}%")
        self.fetched_label.configure(text=fetched_at_label(weather.fetched_at, self._language))
        self._error = None
        self.message_label.configure(text="")

        self.sky_window.show(condition, weather.city)
        self._refresh_history()

    def _refresh_history(self) -> None:
        """履歴の小さな窓を並べ直す"""
        for child in self.history_frame.winfo_children():
            child.destroy()

        if not self._histories:
            empty = self._label(self.history_frame, 15)
            empty.configure(text=self._texts.history_empty)
            empty.pack(anchor="w", padx=12, pady=8)
            return

        for weather in self._histories:
            self._add_history_window(weather)

    def _add_history_window(self, weather: Weather) -> None:
        item = ctk.CTkFrame(self.history_frame, fg_color="transparent")
        item.pack(side="left", padx=(6, 14), anchor="n")

        window = SkyWindow(
            item, Condition.from_description(weather.description),
            width=self._px(180), height=self._px(106), background=theme.WALL_LOWER,
            city=weather.city, selected=weather == self._current, scale=self._scale,
        )
        window.pack()

        caption = ctk.CTkFrame(item, fg_color="transparent")
        caption.pack(fill="x", padx=6, pady=(4, 0))
        temperature = self._label(caption, 15, bold=True)
        temperature.configure(text=f"{temperature_label(weather.temperature)}℃")
        temperature.pack(side="right")
        name = city_label(weather.city, self._language)
        city = self._label(caption, 15, bold=True)
        city.configure(text=name if len(name) <= 10 else f"{name[:9]}…")
        city.pack(side="left")

        for widget in (window, city, temperature):
            widget.configure(cursor="hand2")
            widget.bind("<Button-1>", partial(self._on_history_clicked, weather))

    def _on_history_clicked(self, weather: Weather, _event: object) -> None:
        self._show(weather)

    # ----------------------------------------------------
    # 検索
    # ----------------------------------------------------
    def _on_search_clicked(self) -> None:
        """検索ボタンが押された時の処理（ビジネスロジックの呼び出し）"""
        if self.button.cget("state") == "disabled":
            return

        city = self.entry.get().strip()
        if not city:
            self.message_label.configure(text=self._texts.city_required)
            return

        self.button.configure(state="disabled", text=self._texts.searching)
        self._error = None
        self.message_label.configure(text="")
        future = self._executor.submit(self.weather_service.fetch_weather, city_query(city))
        self.after(50, self._wait_for_result, future)

    def _wait_for_result(self, future: Future[Weather]) -> None:
        if not future.done():
            self.after(50, self._wait_for_result, future)
            return

        self.button.configure(state="normal", text=self._texts.search)
        try:
            result = future.result()
        except WeatherError as e:
            # いま映っている窓は残したまま、検索欄の下に理由を出す
            self._show_error(e)
            return

        self.weather_repository.save_history(result)
        self._histories = self._load_histories()
        self.history_frame._parent_canvas.xview_moveto(0)
        self._show(result)

    def _show_error(self, error: WeatherError) -> None:
        self._error = error
        text = self._texts.errors[error.kind].format(status=error.status)
        self.message_label.configure(text=text)

    # ----------------------------------------------------
    # 表示言語
    # ----------------------------------------------------
    def _load_language(self) -> Language:
        """前回選んだ言語を読み込む。まだ選んでいなければ英語"""
        saved = self.weather_repository.get_setting(LANGUAGE_SETTING)
        return Language(saved) if saved in list(Language) else DEFAULT_LANGUAGE

    def _on_language_changed(self, value: str) -> None:
        self._language = Language(value)
        self._texts = TEXTS[self._language]
        self.weather_repository.save_setting(LANGUAGE_SETTING, value)
        self._color_language_switch()

        self.entry.configure(placeholder_text=self._texts.placeholder)
        searching = self.button.cget("state") == "disabled"
        self.button.configure(text=self._texts.searching if searching else self._texts.search)
        self.history_heading.configure(text=self._texts.history)

        error = self._error
        if self._current:
            self._show(self._current)
        else:
            self.title_label.configure(text=self._texts.welcome)
            self.message_label.configure(text="")
            self._refresh_history()
        if error:
            self._show_error(error)

    def _color_language_switch(self) -> None:
        """選択中のボタンは背景が濃いので、文字を明るい色にする"""
        for value, button in self.language_switch._buttons_dict.items():
            selected = value == self._language.value
            button.configure(text_color=theme.FRAME if selected else theme.INK)

    def destroy(self) -> None:
        self._executor.shutdown(wait=False, cancel_futures=True)
        super().destroy()

    # ----------------------------------------------------
    # 部品
    # ----------------------------------------------------
    def _px(self, value: int) -> int:
        """高DPI環境のCustomTkinterの拡大率に、素のCanvasの大きさを合わせる"""
        return round(value * self._scale)

    @staticmethod
    def _font(size: int, bold: bool = False) -> ctk.CTkFont:
        return ctk.CTkFont(family=theme.FONT_FAMILY, size=size, weight="bold" if bold else "normal")

    def _title_font(self, title: str) -> ctk.CTkFont:
        """左側の幅に1行で収まる、いちばん大きい文字を選ぶ（収まらなければ最小の文字で折り返す）"""
        for size in TITLE_SIZES:
            font = self._font(size, bold=True)
            if font.measure(title) <= TITLE_WIDTH:
                break
        return font

    def _label(self, master: tk.Misc, size: int, bold: bool = False, wraplength: int = 0) -> ctk.CTkLabel:
        return ctk.CTkLabel(
            master, text="", text_color=theme.INK, font=self._font(size, bold),
            justify="left", anchor="w", wraplength=wraplength, height=0,
        )
