"""Geometry, copy, and palette. Grid matches aouellets/Platane snk: 53x7, 12px/4px."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/profile-header.svg"

W = 880
COLS, ROWS = 53, 7
# GitHub's last week is incomplete (not a full rectangle). Snake enters here.
LAST_WEEK_DAYS = 3
SIZE, GAP = 12, 4
PITCH = SIZE + GAP
RX = 2
GRID_W = COLS * PITCH - GAP
GRID_H = ROWS * PITCH - GAP
OX = (W - GRID_W) / 2
# platane/snk parts: head largest, tail smallest, extra-round. Size is fixed;
# disappearing is opacity only. Declared here so the canvas can fit the head
# when the snake walks the 1-cell halo (GitHub <img> clips the SVG box).
SNAKE_PARTS = (
    ("s0", 14.4, 4.5),
    ("s1", 12.3, 4.1),
    ("s2", 10.8, 3.6),
    ("s3", 9.9, 3.3),
)
_HEAD = SNAKE_PARTS[0][1]
# ceil(pitch + how far the head hangs past a 12px cell)
HALO_PAD = int(PITCH + (_HEAD - SIZE) / 2.0 + 0.999)
OY = HALO_PAD
H = OY + GRID_H + HALO_PAD

# Empty cells use GitHub contribution colors. Fill stays see-through so
# the type reads; the lattice comes from a quiet stroke, not a card.
CUBE = "#161b22"
CUBE_OPACITY = 0.24
CUBE_STROKE = "#30363d"
CUBE_STROKE_OPACITY = 0.5
CUBE_LIGHT = "#ebedf0"
CUBE_STROKE_LIGHT = "#d0d7de"

# L1 dim → L4 brightest. Letters use L4.
LEVELS = ["#3a3152", "#5c4d86", "#7c6bb0", "#a78bfa"]
TEXT = LEVELS[-1]
MUTED = LEVELS[-1]
SNAKE = LEVELS[-1]  # same violet as L4 cubes / letters
# platane/snk default: 100ms per cell, linear, no jitter.
EAT_STEP = 0.1

FONT = "Menlo, SF Mono, Monaco, ui-monospace, monospace"
LINE1 = "hi there!"
LINE2 = "welcome to seb's portfolio"
SIZE1 = SIZE2 = 28
ADV1 = ADV2 = 17.0

X1 = OX + 56
Y1 = OY + GRID_H * 0.42
X2 = OX + GRID_W * 0.88
Y2 = OY + GRID_H * 0.72

CHAR_IN = 0.10
CHAR_DEL = 0.028
CHAR_OUT = 0.055
LINE_PAUSE = 0.45
START_S = 0.25
READ_1 = 0.75
GAP = 0.2
HOLD_S = 3.2
CUBE_HOLD = 0.08
REST = 0.88


def cell_exists(c, r):
    if c < 0 or c >= COLS or r < 0 or r >= ROWS:
        return False
    if c == COLS - 1 and r >= LAST_WEEK_DAYS:
        return False
    return True
