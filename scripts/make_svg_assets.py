# -*- coding: utf-8 -*-
"""Create the original SVG illustrations used by the reference portal.

Everything here is hand-authored vector artwork (no tracing, no stock art,
no external fonts or images).  The generated files are committed.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BIRDS = ROOT / "reference" / "assets" / "birds"
MOTIFS = ROOT / "reference" / "assets" / "motifs"
BIRDS.mkdir(parents=True, exist_ok=True)
MOTIFS.mkdir(parents=True, exist_ok=True)

BG = "#E8DEC7"
INK = "#173B36"
RUST = "#B44930"
SAND = "#C39A4D"
CREAM = "#F8F2E3"

COMMON_HEAD = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" role="img">"""


def background(extra_lines: str = "") -> str:
    return f"""
  <rect width="320" height="200" fill="{BG}"/>
  <circle cx="262" cy="48" r="30" fill="{RUST}" opacity=".94"/>
  <g fill="none" stroke="{SAND}" stroke-width="1.1" opacity=".55">
    <path d="M0 151 C54 132 92 151 147 143 S241 127 320 149"/>
    <path d="M0 168 C70 150 98 166 160 157 S262 144 320 166"/>
    <path d="M0 186 C63 171 117 184 178 174 S270 166 320 184"/>
  </g>{extra_lines}
"""


def bird_file(name: str, body: str):
    svg = COMMON_HEAD + background() + "\n" + body + "\n</svg>\n"
    (BIRDS / name).write_text(svg, encoding="utf-8")


# A compact set of hand-built shorebird silhouettes.  Field marks are stylised,
# not a replacement for a field guide.
bird_file(
    "sp01.svg",
    f"""
  <g>
    <path d="M108 137 C112 109 136 93 167 95 C193 97 211 113 214 137 C194 150 128 151 108 137Z" fill="{INK}"/>
    <path d="M195 114 C199 93 207 80 223 77" fill="none" stroke="{INK}" stroke-width="13" stroke-linecap="round"/>
    <circle cx="230" cy="78" r="14" fill="{INK}"/>
    <path d="M241 82 C252 84 260 87 267 91" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>
    <ellipse cx="270" cy="92" rx="7" ry="4" fill="{INK}"/>
    <path d="M146 147 L143 178 M170 146 L174 178" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>
    <path d="M139 95 C155 113 179 121 204 118" fill="none" stroke="{RUST}" stroke-width="9" stroke-linecap="round" opacity=".9"/>
    <path d="M124 140 C141 147 170 149 193 143" fill="none" stroke="{CREAM}" stroke-width="2" opacity=".55"/>
  </g>
""",
)
bird_file(
    "sp02.svg",
    f"""
  <g>
    <path d="M102 134 C103 108 127 92 160 94 C189 96 207 111 211 136 C189 151 124 151 102 134Z" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>
    <path d="M196 114 C204 95 211 79 226 67 C238 58 250 58 256 69 C260 79 255 89 245 93 C233 98 222 92 216 84 C211 97 208 108 207 120" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>
    <circle cx="247" cy="69" r="17" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>
    <path d="M242 62 C250 58 261 60 266 66 C271 72 271 80 266 85 C259 90 249 87 244 81Z" fill="#1C2925"/>
    <path d="M262 67 C284 68 298 72 308 78" fill="none" stroke="{INK}" stroke-width="5.5" stroke-linecap="round"/>
    <path d="M262 77 C283 80 294 86 302 94" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>
    <path d="M133 151 L131 181 M158 151 L160 181" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>
    <path d="M112 132 C136 144 169 146 193 137" fill="none" stroke="{SAND}" stroke-width="3" opacity=".8"/>
  </g>
""",
)
bird_file(
    "sp03.svg",
    f"""
  <g>
    <path d="M98 135 C101 111 126 95 158 96 C187 97 207 112 212 136 C191 151 121 151 98 135Z" fill="{INK}"/>
    <path d="M196 119 C196 94 203 75 219 62 C231 52 243 55 248 65" fill="none" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>
    <circle cx="247" cy="65" r="14" fill="{INK}"/>
    <path d="M259 64 L308 59" stroke="{RUST}" stroke-width="5" stroke-linecap="round"/>
    <path d="M128 151 L126 181 M154 151 L159 181" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>
    <path d="M109 124 C128 109 169 106 196 119" fill="none" stroke="{CREAM}" stroke-width="2.2" opacity=".5"/>
  </g>
""",
)
bird_file(
    "sp04.svg",
    f"""
  <g>
    <path d="M98 139 C103 111 131 97 166 99 C196 101 218 115 223 140 C199 154 126 154 98 139Z" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>
    <path d="M205 123 C213 103 220 88 233 81 C244 75 255 79 258 90 C261 101 253 110 242 110 C233 110 227 104 224 96 C219 108 216 120 214 133" fill="none" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>
    <circle cx="253" cy="89" r="13" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>
    <path d="M263 90 L280 94" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>
    <path d="M115 141 C140 151 174 152 202 143" fill="none" stroke="{SAND}" stroke-width="2" opacity=".7"/>
    <path d="M50 167 C80 154 103 158 118 166 C136 151 165 153 184 166" fill="none" stroke="{INK}" stroke-width="1.4" opacity=".5"/>
  </g>
""",
)
bird_file(
    "sp05.svg",
    f"""
  <g>
    <path d="M100 135 C102 110 128 94 160 96 C189 98 207 112 212 136 C192 151 122 151 100 135Z" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>
    <path d="M197 114 C203 96 212 82 226 73 C237 65 249 67 255 77 C261 88 255 98 244 101 C232 104 222 98 216 88 C211 100 208 111 207 122" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>
    <circle cx="247" cy="78" r="15" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>
    <path d="M260 80 C278 82 290 87 302 92" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>
    <path d="M257 92 C272 95 283 100 292 107" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>
    <path d="M122 152 L120 180 M149 152 L152 180" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>
    <path d="M111 132 C134 145 167 146 191 137" fill="none" stroke="{RUST}" stroke-width="2.3" opacity=".8"/>
  </g>
""",
)
bird_file(
    "sp06.svg",
    f"""
  <g>
    <path d="M110 137 C113 113 135 99 164 100 C190 101 209 115 213 137 C193 150 129 151 110 137Z" fill="{INK}"/>
    <path d="M189 119 C190 104 197 95 208 91" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>
    <circle cx="213" cy="91" r="12" fill="{INK}"/>
    <path d="M224 94 L247 101" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>
    <path d="M140 149 L136 180 M168 148 L173 180" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>
    <path d="M123 118 C144 107 176 109 197 122" fill="none" stroke="{CREAM}" stroke-width="2" opacity=".45"/>
    <path d="M126 143 C148 151 179 149 199 139" fill="none" stroke="{RUST}" stroke-width="2.2"/>
  </g>
""",
)
bird_file(
    "sp07.svg",
    f"""
  <g>
    <path d="M107 136 C111 111 137 97 166 98 C192 99 210 113 216 136 C193 151 127 151 107 136Z" fill="{INK}"/>
    <path d="M196 116 C195 103 199 91 210 87" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>
    <circle cx="214" cy="86" r="13" fill="{INK}"/>
    <path d="M225 90 L239 94" stroke="{RUST}" stroke-width="4" stroke-linecap="round"/>
    <path d="M142 147 L137 178 M166 147 L172 177" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>
    <circle cx="214" cy="86" r="2.1" fill="{CREAM}"/>
    <path d="M120 138 C142 146 172 146 197 137" fill="none" stroke="{CREAM}" stroke-width="2" opacity=".45"/>
  </g>
""",
)
bird_file(
    "sp08.svg",
    f"""
  <g>
    <path d="M92 136 C99 109 130 94 165 96 C196 98 219 112 227 137 C200 152 122 152 92 136Z" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>
    <path d="M194 116 C197 97 207 85 222 81" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>
    <circle cx="229" cy="80" r="15" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>
    <path d="M241 83 L262 87" stroke="{SAND}" stroke-width="5.5" stroke-linecap="round"/>
    <path d="M98 118 C126 103 160 104 190 113 C170 139 121 145 98 130Z" fill="{INK}" opacity=".9"/>
    <path d="M132 145 L132 169 L116 179 M166 145 L166 169 L183 176" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>
  </g>
""",
)

# Motif: a flock of three stylised birds.
(MOTIFS / "flock.svg").write_text(
    COMMON_HEAD
    + background()
    + f"""
  <g fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round">
    <path d="M62 85 C80 67 96 68 108 81 C119 65 137 64 153 79"/>
    <path d="M184 58 C197 45 210 45 220 56 C231 43 247 43 259 55"/>
    <path d="M178 124 C193 110 208 111 220 124 C233 109 251 109 265 122"/>
  </g>
  <g fill="{RUST}" opacity=".85">
    <circle cx="99" cy="135" r="5"/>
    <circle cx="245" cy="152" r="4"/>
  </g>
</svg>
""",
    encoding="utf-8",
)

# Motif: reeds at the edge of the tide.
(MOTIFS / "reeds.svg").write_text(
    COMMON_HEAD
    + background()
    + f"""
  <g fill="none" stroke="{INK}" stroke-linecap="round">
    <path d="M74 185 C78 140 82 102 91 66" stroke-width="3"/>
    <path d="M107 186 C105 143 111 108 123 76" stroke-width="3"/>
    <path d="M139 186 C144 151 150 122 159 98" stroke-width="2.6"/>
    <path d="M88 130 C73 119 64 109 61 95 C77 100 88 109 93 122" stroke-width="2"/>
    <path d="M100 146 C115 133 126 128 142 126 C129 139 116 148 102 151" stroke-width="2"/>
    <path d="M118 117 C107 105 100 94 99 82 C114 91 123 102 127 113" stroke-width="2"/>
    <path d="M154 143 C164 132 177 127 191 126 C180 139 168 148 157 152" stroke-width="2"/>
  </g>
  <g fill="{INK}">
    <ellipse cx="91" cy="66" rx="4" ry="13" transform="rotate(8 91 66)"/>
    <ellipse cx="123" cy="76" rx="4" ry="12" transform="rotate(-4 123 76)"/>
    <ellipse cx="159" cy="98" rx="3.4" ry="12" transform="rotate(-9 159 98)"/>
  </g>
  <path d="M0 177 C52 164 104 177 159 168 S263 157 320 174" fill="none" stroke="{INK}" stroke-width="2" opacity=".5"/>
</svg>
""",
    encoding="utf-8",
)

# Motif: abstract tidal contours and sample points.
(MOTIFS / "tide.svg").write_text(
    COMMON_HEAD
    + background()
    + f"""
  <g fill="none" stroke="{INK}" stroke-width="1.6" opacity=".78">
    <path d="M24 116 C75 78 119 108 162 92 C202 77 230 51 292 75"/>
    <path d="M18 132 C79 96 121 125 168 107 C210 91 243 73 302 93"/>
    <path d="M22 149 C79 114 133 143 181 124 C223 107 258 97 304 111"/>
    <path d="M48 161 C94 137 144 160 193 143 C235 128 266 124 294 132"/>
  </g>
  <g fill="{RUST}">
    <circle cx="78" cy="103" r="5"/>
    <circle cx="191" cy="84" r="4.5"/>
    <circle cx="254" cy="111" r="3.8"/>
  </g>
  <text x="26" y="32" font-family="Georgia, serif" font-size="11" fill="{INK}" opacity=".7">TIDELINE / 06 SITES</text>
</svg>
""",
    encoding="utf-8",
)

print("Wrote 8 bird SVGs and 3 motif SVGs.")
