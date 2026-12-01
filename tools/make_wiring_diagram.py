#!/usr/bin/env python3
"""Generate docs/wiring-diagram.svg from the pin map in esphome/entrance-mfa.yaml.

    python tools/make_wiring_diagram.py

Edit the ROWS data below when the wiring changes, then re-run. Stdlib only.
"""
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "docs" / "wiring-diagram.svg"

# (conductor, label, wire colour, stroke, indoor end, door end)
ROWS = [
    ("1", "+24 V keypad", "red", "#d62828", "24 V door rail, via 0.5 A PTC", "A6-MF-W red (DC+, 10-24 V)"),
    ("2", "power GND", "black", "#222222", "GND star point", "A6-MF-W black · bell pink · tamper return"),
    ("3", "Wiegand D0", "green", "#2a9d3c", "GPIO34 + 4.7 kΩ to GND", "A6-MF-W green (D0, 5 V)"),
    ("4", "Wiegand D1", "white", "#bdbdbd", "GPIO35 + 4.7 kΩ to GND", "A6-MF-W white (D1, 5 V)"),
    ("5", "keypad LED", "brown", "#8d5524", "GPIO25 (open-drain, active low)", "A6-MF-W brown (green LED)"),
    ("6", "keypad buzzer", "yellow", "#e9c46a", "GPIO26 (open-drain, active low)", "A6-MF-W yellow (buzzer)"),
    ("7", "R503 +3.3 V", "red", "#d62828", "ESP32 3V3", "R503 red (VCC), white 3.3VT bridged to it"),
    ("8", "R503 GND", "black", "#222222", "GND (own return)", "R503 black (GND)"),
    ("9", "R503 TXD", "yellow", "#e9c46a", "GPIO16 (UART RX)", "R503 yellow (TXD)"),
    ("10", "R503 RXD", "brown", "#8d5524", "GPIO17 (UART TX)", "R503 brown (RXD)"),
    ("11", "R503 WAKEUP", "blue", "#1d6fd8", "GPIO4 (low = finger)", "R503 blue (WAKEUP)"),
    ("12", "tamper loop", "grey", "#7a7a7a", "GPIO27", "tamper switch (NC), returns on #2"),
    ("13", "bell key", "pink", "#e07aa8", "GPIO33", "A6-MF-W pink (other pink on #2)"),
    ("14", "+24 V camera", "red", "#d62828", "Reolink adapter +, via 1 A PTC", "Reolink doorbell +"),
    ("15", "camera GND", "black", "#222222", "Reolink adapter −", "Reolink doorbell −"),
    ("16", "spare", "", "#cccccc", "", ""),
]

W, ROW_H, TOP = 1500, 38, 336
H = TOP + ROW_H * len(ROWS) + 150
X_IN, X_WALL_L, X_WALL_R, X_DOOR = 40, 520, 980, 1010

svg = []
a = svg.append
a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
  'font-family="Segoe UI, Helvetica, Arial, sans-serif">')
a(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
a('<text x="40" y="44" font-size="28" font-weight="700" fill="#111">Entrance MFA - wiring</text>')
a('<text x="40" y="72" font-size="15" fill="#555">ESP32 indoors, sensors at the door, one 16-core 24 AWG screened cable '
  'between them. Every converter is indoors: only final voltages leave the house.</text>')

# --- power block ---------------------------------------------------------------
def box(x, y, w, h, title, sub="", fill="#f4f6f8", stroke="#9aa5b1"):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}"/>')
    a(f'<text x="{x + 12}" y="{y + 24}" font-size="15" font-weight="600" fill="#111">{escape(title)}</text>')
    if sub:
        a(f'<text x="{x + 12}" y="{y + 44}" font-size="13" fill="#444">{escape(sub)}</text>')

def arrow(x1, y1, x2, y2, label=""):
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#444" stroke-width="2" marker-end="url(#ah)"/>')
    if label:
        a(f'<text x="{(x1 + x2) / 2}" y="{min(y1, y2) - 6}" font-size="12" fill="#444" text-anchor="middle">{escape(label)}</text>')

a('<defs><marker id="ah" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto">'
  '<path d="M0,0 L10,4 L0,8 z" fill="#444"/></marker></defs>')
a('<text x="40" y="112" font-size="16" font-weight="700" fill="#0b5394">POWER (indoors)</text>')
box(40, 124, 230, 56, "24 V wall adapter", "door rail · 5.5 × 2.1 mm, centre +")
arrow(270, 152, 330, 152)
box(330, 124, 190, 56, "LM2596 buck", "24 V → 5.0 V (set first!)")
arrow(520, 152, 580, 152)
box(580, 124, 210, 56, "ESP32 VIN (5 V)", "3V3 pin feeds the R503")
a('<text x="285" y="204" font-size="13" fill="#444">24 V also → 0.5 A PTC → conductor #1 (keypad)</text>')
box(40, 214, 230, 56, "Reolink adapter", "24 V 0.5 A · camera rail, independent")
arrow(270, 242, 330, 242)
box(330, 214, 190, 56, "1 A PTC", "→ conductors #14 / #15")
box(860, 124, 600, 146, "Not connected", "", fill="#fff4f2", stroke="#e0a39a")
a('<text x="872" y="172" font-size="14" fill="#333">A6-MF-W relay wires (orange NC, purple COM, blue NO):</text>')
a('<text x="872" y="194" font-size="14" fill="#333">left disconnected and taped off individually.</text>')
a('<text x="872" y="224" font-size="14" fill="#333">The panel has no relay and no line to the lock.</text>')
a('<text x="872" y="246" font-size="14" fill="#333">Home Assistant drives the smart lock over its own channel.</text>')

# --- headers ---------------------------------------------------------------------
y0 = TOP - 16
a(f'<text x="{X_IN}" y="{y0}" font-size="16" font-weight="700" fill="#0b5394">INDOORS: ESP32 on screw-terminal board</text>')
a(f'<rect x="{X_WALL_L + 20}" y="{TOP - 34}" width="{X_WALL_R - X_WALL_L - 40}" height="{ROW_H * len(ROWS) + 24}" '
  'rx="10" fill="#f7f7f2" stroke="#d8d4c4"/>')
a(f'<text x="{(X_WALL_L + X_WALL_R) / 2}" y="{y0}" font-size="14" font-weight="600" fill="#6b6247" '
  'text-anchor="middle">16-core cable through the wall</text>')
a(f'<text x="{X_DOOR}" y="{y0}" font-size="16" font-weight="700" fill="#0b5394">AT THE DOOR: panel (no electronics)</text>')

# --- conductor rows ------------------------------------------------------------
for i, (num, name, colour, stroke, indoor, door) in enumerate(ROWS):
    y = TOP + 16 + i * ROW_H
    if i % 2 == 0:
        a(f'<rect x="20" y="{y - 22}" width="{W - 40}" height="{ROW_H}" fill="#fafbfc"/>')
    a(f'<text x="{X_IN}" y="{y}" font-size="14" fill="#111">{escape(indoor)}</text>')
    dash = ' stroke-dasharray="6 6"' if not colour else ""
    if colour == "white":
        a(f'<line x1="{X_WALL_L}" y1="{y - 5}" x2="{X_WALL_R}" y2="{y - 5}" stroke="#888" stroke-width="7"/>')
        a(f'<line x1="{X_WALL_L}" y1="{y - 5}" x2="{X_WALL_R}" y2="{y - 5}" stroke="#ffffff" stroke-width="5"/>')
    else:
        a(f'<line x1="{X_WALL_L}" y1="{y - 5}" x2="{X_WALL_R}" y2="{y - 5}" stroke="{stroke}" stroke-width="5"{dash}/>')
    cx = (X_WALL_L + X_WALL_R) / 2
    a(f'<rect x="{cx - 92}" y="{y - 17}" width="184" height="24" rx="12" fill="#ffffff" stroke="#c9c3ad"/>')
    a(f'<text x="{cx}" y="{y}" font-size="13" text-anchor="middle" fill="#333">#{num} {escape(name)}</text>')
    a(f'<text x="{X_DOOR}" y="{y}" font-size="14" fill="#111">{escape(door)}</text>')

yb = TOP + ROW_H * len(ROWS) + 34
notes = [
    "Common ground is mandatory: keypad GND, ESP32 GND and the buck's output GND meet at one indoor star point.",
    "D0/D1: the keypad pulls up to 5 V through ~2.6 kΩ inside; a 4.7 kΩ resistor to GND at the ESP32 end makes the divider (~3.2 V).",
    "R503 colours are this unit's (connector cut off). Fit 100 µF + 100 nF across VCC/GND at the module.",
    "Cable screen: grounded at the indoor end only. Keypad in Wiegand reader mode (6# 7#), see KEYPAD-SETUP.md.",
]
for j, n in enumerate(notes):
    a(f'<text x="40" y="{yb + j * 24}" font-size="13" fill="#444">• {escape(n)}</text>')
a("</svg>")

OUT.write_text("\n".join(svg), encoding="utf-8")
print(f"wrote {OUT} ({W}x{H})")
