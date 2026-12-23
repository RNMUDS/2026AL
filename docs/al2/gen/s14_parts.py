# -*- coding: utf-8 -*-
"""第14回の図（SVG）と本文で使う数値。数値は src/AL2-14-ex1.py を読みこんで計算し、コードと必ず一致させる。"""
import pathlib

from common import AMBER, BLUE, GRAY, GREEN, fig, svg_text
from s12_parts import load_example

SRC = pathlib.Path(__file__).resolve().parent.parent / "src"
EX1 = load_example(SRC / "AL2-14-ex1.py")
DUR = 12          # アニメーション1周の秒数


def route_facts():
    """例1の最初の地図での、2つのやり方の長さ・行番号と、展示用の決まりの数。"""
    greedy, dp = EX1["solve"](EX1["SPOTS"])
    return {"greedy": round(greedy[3], 1), "dp": round(dp[3], 1), "gap": round(greedy[3] - dp[3], 1),
            "greedy_line": EX1["line_of"](greedy[1]), "dp_line": EX1["line_of"](dp[1]),
            "n": len(EX1["SPOTS"]), "idle": EX1["IDLE_SECONDS"], "max": EX1["MAX_SPOTS"], "min": EX1["MIN_SPOTS"]}


def _glow(a, b):
    """1周のうち割合 a〜b のあいだだけ、わくを明るくする。"""
    return (f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
            f'keyTimes="0;{a:.2f};{a + 0.02:.2f};{b - 0.02:.2f};{b:.2f};1" dur="{DUR}s" repeatCount="indefinite"/>')


def fig_loop():
    """展示中の画面の動き: はじめの画面 → 触る → 離れる → はじめの画面 に戻る。"""
    f = route_facts()
    s = [svg_text(350, 24, "展示中の作品は、この輪をぐるぐる回る", GREEN, 15, weight=700)]
    boxes = [
        (16, GREEN, "はじめの画面", ["作品名と遊び方が出ている", "通りがかった人が読む"], (0.02, 0.27)),
        (252, AMBER, "触ってもらう", ["変な操作をされても", "止まらず、返事を出す"], (0.33, 0.62)),
        (488, BLUE, "その人が離れる", ["地点が増えたまま・", "消えたままになっている"], (0.68, 0.90)),
    ]
    for x, color, head, lines, (a, b) in boxes:
        s.append(f'        <rect x="{x}" y="48" width="196" height="104" rx="12" fill="#141414" stroke="{color}" stroke-width="1.6"/>')
        s.append(f'        <rect x="{x}" y="48" width="196" height="104" rx="12" fill="{color}33" stroke="{color}" stroke-width="4" opacity="0">{_glow(a, b)}</rect>')
        s.append(svg_text(x + 98, 78, head, color, 15, weight=700))
        for i, t in enumerate(lines):
            s.append(svg_text(x + 98, 106 + i * 20, t, "#ddd", 12))
    for x in (216, 452):
        s.append(f'        <line x1="{x}" y1="100" x2="{x + 24}" y2="100" stroke="#888" stroke-width="2"/>')
        s.append(f'        <polygon points="{x + 24},94 {x + 33},100 {x + 24},106" fill="#888"/>')
    s.append('        <path d="M586,152 L586,196 L114,196 L114,164" fill="none" stroke="#888" stroke-width="2"/>')
    s.append('        <polygon points="108,164 114,155 120,164" fill="#888"/>')
    s.append('        <rect x="190" y="178" width="320" height="36" rx="8" fill="#1a1a10" stroke="#888"/>')
    s.append(svg_text(350, 201, f"R キー、または {f['idle']}秒 だれも触らない → 最初に戻す", "#E0E0E0", 12.5, weight=700))
    s.append(svg_text(350, 242, "「最初に戻す」がないと、次の人は前の人が散らかした画面から見ることになる", "#ccc", 12))
    return fig(700, 258, "\n".join(s))


TALK = [
    (0, 10, "何の作品か", "一言で", GREEN),
    (10, 30, "触ってもらう", "見る人が操作", AMBER),
    (30, 45, "どこで計算？", "関数を指す", BLUE),
    (45, 60, "比べると？", "数を1つ言う", "#E57373"),
]


def fig_minute():
    """1分の説明の時間割。上の棒が1周12秒で左から右へ進む。"""
    left, scale = 40, 620 / 60
    s = [svg_text(350, 24, "1分の説明の時間割", GREEN, 15, weight=700)]
    for a, b, head, sub, color in TALK:
        x, w = left + a * scale, (b - a) * scale
        s.append(f'        <rect x="{x + 1:.1f}" y="48" width="{w - 2:.1f}" height="66" rx="8" fill="{color}22" stroke="{color}" stroke-width="1.6"/>')
        s.append(svg_text(round(x + w / 2, 1), 76, head, color, 13, weight=700))
        s.append(svg_text(round(x + w / 2, 1), 98, sub, "#ddd", 11.5))
        s.append(svg_text(round(x, 1), 134, f"{a}秒", GRAY, 11))
    s.append(svg_text(left + 620, 134, "60秒", GRAY, 11))
    s.append(f'        <line x1="{left}" y1="42" x2="{left}" y2="118" stroke="#fff" stroke-width="2">'
             f'<animateTransform attributeName="transform" type="translate" from="0 0" to="620 0" dur="{DUR}s" repeatCount="indefinite"/></line>')
    s.append(svg_text(350, 162, "話す時間より、触ってもらう時間を長くする", "#ccc", 12))
    return fig(700, 176, "\n".join(s))


DAY = [
    (0, 10, "準備", "作品を起動", "#9E9E9E"),
    (10, 40, "前半の展示", "半分の人が説明", GREEN),
    (40, 45, "交代", "", "#9E9E9E"),
    (45, 75, "後半の展示", "役を入れ替える", AMBER),
    (75, 90, "まとめ", "後期の振り返り", BLUE),
]
START_MINUTE = 14 * 60 + 40        # 4限の始まり 14:40


def _clock(minute):
    total = START_MINUTE + minute
    return f"{total // 60}:{total % 60:02d}"


def fig_day():
    """第15回（展示発表会）90分の時間割。"""
    left, scale = 30, 640 / 90
    s = [svg_text(350, 24, "第15回（1月13日）の時間割", GREEN, 15, weight=700)]
    for a, b, head, sub, color in DAY:
        x, w = left + a * scale, (b - a) * scale
        s.append(f'        <rect x="{x + 1:.1f}" y="44" width="{w - 2:.1f}" height="64" rx="7" fill="{color}22" stroke="{color}" stroke-width="1.6"/>')
        s.append(svg_text(round(x + w / 2, 1), 80 if not sub else 72, head, color, 12.5, weight=700))
        if sub:
            s.append(svg_text(round(x + w / 2, 1), 93, sub, "#ddd", 10.5))
        s.append(svg_text(round(x, 1), 126, _clock(a), GRAY, 10.5))
    s.append(svg_text(left + 640, 126, _clock(90), GRAY, 10.5))
    return fig(700, 140, "\n".join(s))
