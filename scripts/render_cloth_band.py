#!/usr/bin/env python3
"""Render the specified cloth-band diagram as a standalone SVG.

The geometry is kept in the original coordinate units:
  x = 0, 10, 20, 30
  upper edge y = 8, 12, 7, 10
  lower edge y = 2, 3, 4, 1
  ground y = 0
"""

from pathlib import Path

OUTPUT = Path(__file__).resolve().parent.parent / "cloth-band.svg"

XS = [0, 10, 20, 30]
UPPER = [8.0, 12.0, 7.0, 10.0]
LOWER = [2.0, 3.0, 4.0, 1.0]
GROUND_Y = 0.0

# Pixel mapping. The same scale is used on both axes so the drawing preserves
# the geometric proportions of the coordinate specification.
OX = 160.0
OY = 640.0
SCALE = 28.0
VIEW_W = 1160
VIEW_H = 760


def sx(x: float) -> float:
    return OX + SCALE * x


def sy(y: float) -> float:
    return OY - SCALE * y


def fmt(value: float) -> str:
    return f"{value:.2f}"


upper_px = [(sx(x), sy(y)) for x, y in zip(XS, UPPER)]
lower_px = [(sx(x), sy(y)) for x, y in zip(XS, LOWER)]

upper_path = "M " + " L ".join(f"{fmt(x)} {fmt(y)}" for x, y in upper_px)
lower_path = "M " + " L ".join(f"{fmt(x)} {fmt(y)}" for x, y in lower_px)

# Closed cloth polygon: upper edge left-to-right, then lower edge right-to-left.
cloth_path = (
    "M "
    + " L ".join(f"{fmt(x)} {fmt(y)}" for x, y in upper_px)
    + " L "
    + " L ".join(f"{fmt(x)} {fmt(y)}" for x, y in reversed(lower_px))
    + " Z"
)

# Area checks using the trapezoid formula on each 10-unit interval.
segment_areas = [
    10.0
    * (
        (UPPER[i] + UPPER[i + 1]) / 2.0
        - (LOWER[i] + LOWER[i + 1]) / 2.0
    )
    for i in range(3)
]
cloth_area = sum(segment_areas)

# Shoelace check for the rendered polygon in original data coordinates.
polygon = list(zip(XS, UPPER)) + list(zip(reversed(XS), reversed(LOWER)))
shoelace = 0.0
for i, (x1, y1) in enumerate(polygon):
    x2, y2 = polygon[(i + 1) % len(polygon)]
    shoelace += x1 * y2 - x2 * y1
shoelace_area = abs(shoelace) / 2.0

assert abs(cloth_area - 195.0) < 1e-9, cloth_area
assert abs(shoelace_area - 195.0) < 1e-9, shoelace_area
assert [UPPER[i] - LOWER[i] for i in range(4)] == [6.0, 9.0, 3.0, 9.0]

# Required central label at the visual midpoint of x=15:
# upper y=9.5 and lower y=3.5, hence midpoint y=6.5.
center_x = sx(15.0)
center_y = sy(6.5)

# Thickness annotation beside the x=20 cross-section: y=4 to y=7.
dim_x = sx(20.0) + 32.0
dim_top_y = sy(UPPER[2])
dim_bottom_y = sy(LOWER[2])
dim_label_x = dim_x + 18.0
dim_label_y = (dim_top_y + dim_bottom_y) / 2.0

y_ticks = [0, 2, 4, 6, 8, 10, 12]
tick_labels = "\n".join(
    f'  <text class="tick-label" x="144" y="{fmt(sy(y))}" '
    f'text-anchor="end" dominant-baseline="middle">{y}</text>'
    for y in y_ticks
)

x_tick_marks = "\n".join(
    f'  <line class="axis-tick" x1="{fmt(sx(x))}" y1="{fmt(sy(GROUND_Y))}" '
    f'x2="{fmt(sx(x))}" y2="{fmt(sy(GROUND_Y) + 8)}"/>\n'
    f'  <text class="x-label" x="{fmt(sx(x))}" y="676" '
    f'text-anchor="middle">{x}</text>'
    for x in XS
)

upper_markers = "\n".join(
    f'  <circle class="marker" cx="{fmt(x)}" cy="{fmt(y)}" r="8"/>'
    for x, y in upper_px
)
lower_markers = "\n".join(
    f'  <rect class="marker" x="{fmt(x - 7)}" y="{fmt(y - 7)}" '
    f'width="14" height="14"/>'
    for x, y in lower_px
)

svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     width="{VIEW_W}" height="{VIEW_H}" viewBox="0 0 {VIEW_W} {VIEW_H}"
     role="img" aria-labelledby="svg-title svg-desc"
     text-rendering="geometricPrecision" shape-rendering="geometricPrecision">
  <title id="svg-title">Cloth band between two piecewise-linear edges</title>
  <desc id="svg-desc">Four columns at x=0, 10, 20, 30. Hollow circles mark the upper edge and hollow squares mark the lower edge. The filled cloth lies only between the edges and has area 195.0000. The thickness at x=20 is 3.0000.</desc>

  <style>
    text {{
      font-family: "DejaVu Sans", "Liberation Sans", Arial, Helvetica, sans-serif;
    }}
    .background {{ fill: #ffffff; }}
    .axis {{ stroke: #94a3b8; stroke-width: 1.6; fill: none; }}
    .axis-tick {{ stroke: #64748b; stroke-width: 1.8; }}
    .tick-label {{ font-size: 18px; fill: #475569; }}
    .x-label {{ font-size: 21px; font-weight: 600; fill: #334155; }}
    .axis-title {{ font-size: 22px; font-style: italic; fill: #334155; }}
    .ground {{ stroke: #111827; stroke-width: 3; stroke-linecap: square; }}
    .cloth {{
      fill: #8ecae6;
      fill-opacity: 0.90;
      stroke: #123c69;
      stroke-width: 2.6;
      stroke-linejoin: round;
    }}
    .edge {{
      fill: none;
      stroke: #123c69;
      stroke-width: 3.4;
      stroke-linecap: round;
      stroke-linejoin: round;
    }}
    .marker {{ fill: #ffffff; stroke: #111827; stroke-width: 2.6; }}
    .area-label {{
      font-size: 44px;
      font-weight: 700;
      fill: #0b2e4f;
      text-anchor: middle;
      dominant-baseline: central;
      letter-spacing: 0.5px;
    }}
    .dimension {{ stroke: #c2410c; stroke-width: 2.3; fill: none; }}
    .dimension-guide {{ stroke: #c2410c; stroke-width: 1.7; fill: none; }}
    .thickness-label {{
      font-size: 28px;
      font-weight: 700;
      fill: #9a3412;
      stroke: #ffffff;
      stroke-width: 6;
      paint-order: stroke;
      stroke-linejoin: round;
      dominant-baseline: central;
    }}
  </style>

  <rect class="background" x="0" y="0" width="{VIEW_W}" height="{VIEW_H}"/>

  <!-- Coordinate axes: the horizontal ground is y=0 and the vertical scale is x=0. -->
  <line class="axis" x1="{fmt(sx(0))}" y1="{fmt(sy(GROUND_Y))}"
        x2="{fmt(sx(0))}" y2="298"/>
  <polygon points="{fmt(sx(0))},282 {fmt(sx(0) - 7)},298 {fmt(sx(0) + 7)},298"
           fill="#64748b"/>
  {tick_labels}
  {x_tick_marks}
  <text class="axis-title" x="145" y="268" text-anchor="end">y</text>
  <text class="axis-title" x="1064" y="648" text-anchor="start">x</text>

  <!-- Cloth only between the upper and lower piecewise-linear boundaries. -->
  <path class="cloth" d="{cloth_path}"/>
  <path class="edge" d="{upper_path}"/>
  <path class="edge" d="{lower_path}"/>

  <!-- Ground line at ordinate zero; the region below the lower edge is unfilled. -->
  <line class="ground" x1="{fmt(sx(0))}" y1="{fmt(sy(GROUND_Y))}" x2="1050" y2="{fmt(sy(GROUND_Y))}"/>

  <!-- Explicit thickness annotation at the narrow x=20 column. -->
  <line class="dimension-guide" x1="{fmt(upper_px[2][0] + 8)}" y1="{fmt(dim_top_y)}"
        x2="{fmt(dim_x)}" y2="{fmt(dim_top_y)}"/>
  <line class="dimension-guide" x1="{fmt(lower_px[2][0] + 7)}" y1="{fmt(dim_bottom_y)}"
        x2="{fmt(dim_x)}" y2="{fmt(dim_bottom_y)}"/>
  <line class="dimension" x1="{fmt(dim_x)}" y1="{fmt(dim_top_y + 14)}"
        x2="{fmt(dim_x)}" y2="{fmt(dim_bottom_y - 14)}"/>
  <polygon points="{fmt(dim_x)},{fmt(dim_top_y)} {fmt(dim_x - 8)},{fmt(dim_top_y + 14)} {fmt(dim_x + 8)},{fmt(dim_top_y + 14)}"
           fill="#c2410c"/>
  <polygon points="{fmt(dim_x)},{fmt(dim_bottom_y)} {fmt(dim_x - 8)},{fmt(dim_bottom_y - 14)} {fmt(dim_x + 8)},{fmt(dim_bottom_y - 14)}"
           fill="#c2410c"/>
  <text class="thickness-label" x="{fmt(dim_label_x)}" y="{fmt(dim_label_y)}">3.0000</text>

  <!-- Required point markers: circles on upper edge, squares on lower edge. -->
  {upper_markers}
  {lower_markers}

  <!-- Required cloth-area annotation, centered in the band. -->
  <text class="area-label" x="{fmt(center_x)}" y="{fmt(center_y)}">195.0000</text>
</svg>
'''

OUTPUT.write_text(svg, encoding="utf-8")
print(f"Wrote {OUTPUT}")
print(f"Segment cloth areas: {segment_areas}")
print(f"Cloth area: {cloth_area:.4f}")
print(f"Shoelace area: {shoelace_area:.4f}")
print(f"Thicknesses: {[UPPER[i] - LOWER[i] for i in range(4)]}")
