"""天気を映す「窓」。画像ファイルを使わず、すべてCanvasの図形で描く"""

import tkinter as tk
from dataclasses import dataclass
from random import Random

from weather_app.gui import theme
from weather_app.models.condition import Condition

FRAME_INTERVAL_MS = 40


@dataclass(frozen=True, slots=True)
class Palette:
    sky: str
    cloud_back: str
    cloud_front: str
    city_far: str
    city_near: str
    lights: str


PALETTES = {
    Condition.CLEAR: Palette("#58B7E8", "#FFFFFF", "#FFFFFF", "#8FD0EE", "#3D8DBB", "#BFE5F7"),
    Condition.CLOUDS: Palette("#A9BFCB", "#D3DFE6", "#F3F7F8", "#8CA5B3", "#5C7887", "#C9D8E0"),
    Condition.RAIN: Palette("#5F83A3", "#577A98", "#456581", "#4A6B89", "#30495F", "#FFD97A"),
    Condition.SNOW: Palette("#B3C8DD", "#D3E0EC", "#E4EDF5", "#93ABC4", "#607D9A", "#FFE6A3"),
    Condition.THUNDER: Palette("#47566F", "#3B485F", "#313D52", "#3A4A62", "#232E40", "#FFD97A"),
    Condition.FOG: Palette("#C3CBCB", "#D2D9D8", "#DDE3E2", "#AAB6B7", "#8A999B", "#DDE3E2"),
}

FALLING = (Condition.RAIN, Condition.SNOW, Condition.THUNDER)


class SkyWindow(tk.Canvas):
    """
    1つの窓。大きい窓（scenic=True）は街並みと猫を描き、雨や雪を動かす。
    小さい窓は履歴の一覧用で、空だけを静止画で描く。
    """

    def __init__(
        self,
        master: tk.Misc,
        condition: Condition,
        *,
        width: int,
        height: int,
        background: str,
        city: str = "",
        scenic: bool = False,
        selected: bool = False,
        scale: float = 1.0,
    ) -> None:
        super().__init__(
            master, width=width, height=height, background=background,
            highlightthickness=0, borderwidth=0,
        )
        self._condition = condition
        self._city = city
        self._scenic = scenic
        self._selected = selected
        self._scale = scale
        self._wall = background
        self._drops: list[tuple[int, float]] = []
        self._timer: str | None = None
        self._area = (0.0, 0.0, 0.0, 0.0)

        self.bind("<Configure>", lambda _event: self._redraw())
        self.bind("<Destroy>", lambda _event: self._stop())

    def show(self, condition: Condition, city: str) -> None:
        """窓に映す天気と街を切り替える"""
        self._condition = condition
        self._city = city
        self._redraw()

    # ----------------------------------------------------
    # 描画（奥から手前の順）
    # ----------------------------------------------------
    def _redraw(self) -> None:
        self._stop()
        self.delete("all")
        self._drops.clear()

        s = self._scale
        border = (16 if self._scenic else 8) * s
        overhang = (16 if self._scenic else 6) * s
        sill = (20 if self._scenic else 8) * s
        left = overhang + border
        top = border
        right = self.winfo_width() - left
        bottom = self.winfo_height() - sill - border
        if right - left < 20 or bottom - top < 20:
            return
        self._area = (left, top, right, bottom)

        # 街が同じなら、描き直しても同じ街並みになる
        rng = Random(self._city)
        palette = PALETTES[self._condition]

        self.create_rectangle(left, top, right, bottom, fill=palette.sky, width=0)
        self._draw_sky(palette)
        if self._scenic:
            self._draw_city(palette, rng)
        if self._condition is Condition.FOG:
            self._draw_fog(palette)
        if self._condition in FALLING:
            self._draw_drops(rng)
        self._draw_frame(border, overhang, sill)
        if self._scenic:
            self._draw_cat(left + 62 * s, bottom + border)
            if self._drops:
                self._timer = self.after(FRAME_INTERVAL_MS, self._animate)

    def _draw_sky(self, palette: Palette) -> None:
        left, top, right, bottom = self._area
        w, h = right - left, bottom - top

        if self._condition is Condition.CLEAR:
            r = min(w, h) * (0.17 if self._scenic else 0.32)
            self._circle(left + w * 0.72, top + h * 0.27 if self._scenic else top + h * 0.38, r, "#FFE27A")
            self._cloud(left + w * 0.14, top + h * 0.3, w / 620, palette.cloud_front)
            if self._scenic:
                self._cloud(left + w * 0.42, top + h * 0.14, w / 900, palette.cloud_front)
        elif self._condition is Condition.CLOUDS:
            self._cloud(left + w * 0.46, top + h * 0.22, w / 330, palette.cloud_back)
            self._cloud(left + w * 0.12, top + h * 0.42, w / 300, palette.cloud_front)
        elif self._condition is not Condition.FOG:
            self._cloud(left + w * 0.32, top + h * 0.06, w / 330, palette.cloud_back)
            self._cloud(left + w * 0.03, top + h * 0.12, w / 330, palette.cloud_front)
            self._cloud(left + w * 0.54, top + h * 0.16, w / 280, palette.cloud_front)

        if self._condition is Condition.THUNDER:
            x, y, k = left + w * 0.63, top + h * 0.24, h / 400
            points = [(20, 0), (-22, 78), (4, 78), (-14, 150), (42, 56), (14, 56), (40, 0)]
            self.create_polygon(
                [(x + px * k, y + py * k) for px, py in points], fill="#FFE27A", outline=""
            )

    def _draw_city(self, palette: Palette, rng: Random) -> None:
        left, _top, right, bottom = self._area
        s = self._scale

        x = left
        while x < right:
            width, height = rng.uniform(34, 80) * s, rng.uniform(80, 180) * s
            self._building(x, bottom - height, width, bottom, palette.city_far)
            x += width

        if self._city == "Tokyo":
            self._draw_tower(left + (right - left) * 0.72, bottom)

        x = left
        while x < right:
            width, height = rng.uniform(46, 100) * s, rng.uniform(38, 112) * s
            self._building(x, bottom - height, width, bottom, palette.city_near)
            for column in range(int((width - 14 * s) // (15 * s))):
                for row in range(int((height - 16 * s) // (18 * s))):
                    if rng.random() > 0.55:
                        wx = x + (9 + column * 15) * s
                        wy = bottom - height + (12 + row * 18) * s
                        self.create_rectangle(
                            wx, wy, wx + 6 * s, wy + 8 * s, fill=palette.lights, width=0
                        )
            x += width

    def _building(self, x: float, y: float, width: float, bottom: float, color: str) -> None:
        self.create_rectangle(x, y, x + width + 1, bottom, fill=color, width=0)
        if self._condition is Condition.SNOW:
            self.create_rectangle(x, y, x + width + 1, y + 6 * self._scale, fill="#FFFFFF", width=0)

    def _draw_tower(self, x: float, bottom: float) -> None:
        s = self._scale
        points = [(-34, 0), (-8, 205), (0, 280), (8, 205), (34, 0)]
        self.create_polygon(
            [(x + px * s, bottom - py * s) for px, py in points], fill="#C9584A", outline=""
        )
        for half_width, y, height in ((15, 190, 11), (21, 118, 9)):
            self.create_rectangle(
                x - half_width * s, bottom - y * s,
                x + half_width * s, bottom - (y - height) * s,
                fill=theme.FRAME, width=0,
            )

    def _draw_fog(self, palette: Palette) -> None:
        left, top, right, bottom = self._area
        w, h = right - left, bottom - top
        bands = ((0.05, 0.6, 0.24), (0.34, 0.98, 0.42), (0.02, 0.7, 0.6), (0.28, 0.94, 0.78))
        for start, end, y in bands:
            self.create_line(
                left + w * start, top + h * y, left + w * end, top + h * y,
                fill=palette.cloud_front, width=h * 0.075, capstyle=tk.ROUND,
            )

    def _draw_drops(self, rng: Random) -> None:
        left, top, right, bottom = self._area
        s = self._scale
        snow = self._condition is Condition.SNOW
        for _ in range(80 if self._scenic else 22):
            x, y = rng.uniform(left, right), rng.uniform(top, bottom)
            if snow:
                r = rng.uniform(2, 5 if self._scenic else 3) * s
                item = self._circle(x, y, r, "#FFFFFF")
                speed = rng.uniform(1.2, 2.6) * s
            else:
                length = (26 if self._scenic else 13) * s
                item = self.create_line(
                    x, y, x - length * 0.25, y + length,
                    fill="#C3D8E8", width=(2.4 if self._scenic else 1.8) * s, capstyle=tk.ROUND,
                )
                speed = rng.uniform(13, 18) * s
            self._drops.append((item, speed))

    def _draw_frame(self, border: float, overhang: float, sill: float) -> None:
        left, top, right, bottom = self._area
        width, height = self.winfo_width(), self.winfo_height()

        # 空からはみ出した雲や雨を、壁と窓枠で上から隠す
        walls: tuple[tuple[float, float, float, float], ...] = (
            (0, 0, overhang, height),
            (width - overhang, 0, width, height),
            (0, bottom, width, height),
        )
        for x0, y0, x1, y1 in walls:
            self.create_rectangle(x0, y0, x1, y1, fill=self._wall, width=0)
        rails: tuple[tuple[float, float, float, float], ...] = (
            (left - border, 0, right + border, top),
            (left - border, bottom, right + border, bottom + border),
            (left - border, 0, left, bottom + border),
            (right, 0, right + border, bottom + border),
        )
        for x0, y0, x1, y1 in rails:
            self.create_rectangle(x0, y0, x1, y1, fill=theme.FRAME, width=0)

        bar = (6 if self._scenic else 2.5) * self._scale
        center = (left + right) / 2
        self.create_rectangle(center - bar, top, center + bar, bottom, fill=theme.FRAME, width=0)
        if self._scenic:
            y = top + (bottom - top) * 0.36
            self.create_rectangle(left, y - bar, right, y + bar, fill=theme.FRAME, width=0)

        color = theme.INK if self._selected else theme.SILL
        self.create_rectangle(0, bottom + border, width, bottom + border + sill, fill=color, width=0)

    def _draw_cat(self, x: float, bottom: float) -> None:
        """窓の外を眺める猫の後ろ姿"""
        s = self._scale
        top = bottom - 136 * s

        def place(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
            return [(x + px * s, top + py * s) for px, py in points]

        body = [(20, 136), (12, 112), (14, 84), (28, 58), (64, 44), (100, 58), (114, 84), (116, 112), (108, 136)]
        self.create_polygon(place([*body, (108, 136), (20, 136), (20, 136)]), fill=theme.INK, outline="", smooth=True)
        self.create_oval(*place([(31, 11), (97, 65)]), fill=theme.INK, width=0)
        self.create_polygon(place([(35, 32), (35, 1), (60, 15)]), fill=theme.INK, outline="")
        self.create_polygon(place([(93, 32), (93, 1), (68, 15)]), fill=theme.INK, outline="")
        self.create_line(
            place([(96, 128), (122, 132), (146, 116), (172, 122)]),
            fill=theme.INK, width=13 * s, smooth=True, capstyle=tk.ROUND,
        )

    def _circle(self, x: float, y: float, r: float, color: str) -> int:
        return self.create_oval(x - r, y - r, x + r, y + r, fill=color, width=0)

    def _cloud(self, x: float, y: float, k: float, color: str) -> None:
        """左上がおよそ(x, y)、kが1のとき幅142の雲"""
        for cx, cy, r in ((30, 54, 30), (68, 38, 38), (112, 54, 30)):
            self._circle(x + cx * k, y + cy * k, r * k, color)
        self.create_rectangle(x + 30 * k, y + 50 * k, x + 112 * k, y + 84 * k, fill=color, width=0)

    # ----------------------------------------------------
    # 雨と雪のアニメーション
    # ----------------------------------------------------
    def _animate(self) -> None:
        left, top, right, bottom = self._area
        drift = 0.0 if self._condition is Condition.SNOW else -0.25
        for item, speed in self._drops:
            self.move(item, speed * drift, speed)
            _x0, y0, x1, y1 = self.coords(item)
            if y0 > bottom:
                self.move(item, 0, top - y1)
            if x1 < left:
                self.move(item, right - left, 0)
        self._timer = self.after(FRAME_INTERVAL_MS, self._animate)

    def _stop(self) -> None:
        if self._timer is not None:
            self.after_cancel(self._timer)
            self._timer = None
