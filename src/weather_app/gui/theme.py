"""画面全体で使う色とフォント"""

import sys

WALL = "#EDB53A"
WALL_LOWER = "#E3A52B"
FRAME = "#FFF8E6"
SILL = "#D98F1F"
INK = "#2B2117"
INK_HOVER = "#4A3A2A"
PLACEHOLDER = "#6E6353"

if sys.platform == "darwin":
    FONT_FAMILY = "Hiragino Sans"
elif sys.platform == "win32":
    FONT_FAMILY = "Yu Gothic UI"
else:
    FONT_FAMILY = "Noto Sans CJK JP"
