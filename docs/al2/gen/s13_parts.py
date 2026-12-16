# -*- coding: utf-8 -*-
"""第13回の図（SVG）と本文で使う数値。数値は src/AL2-13-ex1.py・ex2.py を読みこんで計算し、コードと必ず一致させる。"""
import pathlib

from common import AMBER, BLUE, GRAY, GREEN, RED, fig, svg_text
from s12_parts import load_example

SRC = pathlib.Path(__file__).resolve().parent.parent / "src"
EX1 = load_example(SRC / "AL2-13-ex1.py")
EX2 = load_example(SRC / "AL2-13-ex2.py")


def robot_facts():
    """例1: 最初の行き先での2つの結果と、全部の行き先で比べたまとめ。"""
    grid = list(EX1["MAP"])
    start, goal = EX1["find"](grid, "S"), EX1["find"](grid, "G")
    left, right = EX1["compare"](grid, start, goal)
    return {"left": left, "right": right, "all": EX1["compare_all"](grid, start)}


def route_facts():
    """例2: 地点の数ごとの「貪欲法が最短より何%長いか」（計算時間は毎回ゆれるので本文には使わない）。"""
    rows = EX2["compare_sizes"]()
    return {"rows": rows, "trials": EX2["TRIALS"], "first": rows[0], "last": rows[-1],
            "max": max(rows, key=lambda r: r["worst"])}


def fig_two_ways():
    """比べ方は2つ: 同じ場面で並べる（例1） / 場面を変えて何度も比べる（例2）。"""
    s = [svg_text(350, 26, "比べ方は2つ。作品にはどちらか（できれば両方）を入れる", GREEN, 15, weight=700)]
    for x, color, head, sub, lines in (
        (14, GREEN, "① 同じ場面で並べる", "例1（倉庫ロボット）",
         ["同じ地図・同じ行き先を2つのやり方に渡す", "結果を左右に並べ、数を表にする", "→「この場面ではこちらが速い」と見せられる"]),
        (360, AMBER, "② 場面を変えて何度も比べる", "例2（配送ルート）",
         ["地点の数や行き先を変えながら何回も測る", "数をグラフにする", "→「いつも／大きくなるとこうなる」と言える"]),
    ):
        s.append(f'        <rect x="{x}" y="44" width="326" height="176" rx="12" fill="#141414" stroke="{color}" stroke-width="1.6"/>')
        s.append(svg_text(x + 163, 72, head, color, 15, weight=700))
        s.append(svg_text(x + 163, 94, sub, GRAY, 11.5))
        for i, t in enumerate(lines):
            s.append(svg_text(x + 163, 128 + i * 28, t, "#E0E0E0" if i < 2 else color, 12.5,
                              weight=700 if i == 2 else None))
    s.append(svg_text(350, 246, "どちらでも大事なのは「同じデータを渡す」「同じものさし（同じ関数）で測る」の2つ", "#ccc", 12.5))
    return fig(700, 262, "\n".join(s))


def _screen(s, x, title, rows, good):
    """見せ方の図の、小さな画面を1つ描く。rows は (y, 文字, 色, 大きさ) の並び。"""
    s.append(f'        <rect x="{x}" y="58" width="290" height="214" rx="8" fill="#18181E" stroke="{GREEN if good else RED}" stroke-width="2"/>')
    s.append(svg_text(x + 145, 48, title, GREEN if good else RED, 13.5, weight=700))
    for y, text, color, size in rows:
        s.append(svg_text(x + 14, y, text, color, size, anchor="start"))


def fig_before_after():
    """見せ方を整える前と後（同じ計算結果でも、伝わり方がちがう）。"""
    s = [svg_text(380, 22, "同じ計算結果でも、画面しだいで伝わり方が変わる", GREEN, 15, weight=700)]
    _screen(s, 20, "整える前", [
        (86, "test.py", "#777", 12),
        (114, "bfs 19 31 70", "#bbb", 13),
        (136, "dij 23 23 67", "#bbb", 13),
        (178, "（地図だけ。色の意味の説明がない）", "#666", 11),
        (252, "", "#666", 11),
    ], False)
    _screen(s, 450, "整えた後", [
        (84, "倉庫の搬送ロボット: 道を比べる", "#E0E0E0", 13),
        (110, "幅優先探索  19マス・31秒", "#76B900", 12.5),
        (132, "ダイクストラ法 23マス・23秒 ◎", AMBER, 12.5),
        (162, "→ 遠回りでも 8秒 早く着く", "#E0E0E0", 13),
        (196, "薄い色 = 調べたマス  ~ = 3秒  ^ = 5秒", GRAY, 11),
        (252, "左クリック=行き先  A=全部で比べる", GRAY, 11),
    ], True)
    tips = [("題名", 84), ("名前と単位", 121), ("分かったことを一言", 162), ("色・記号の説明", 196), ("操作の説明", 252)]
    for text, y in tips:
        s.append(f'        <line x1="316" y1="{y - 4}" x2="444" y2="{y - 4}" stroke="{BLUE}" stroke-width="1.4" stroke-dasharray="3 3"/>')
        s.append(svg_text(380, y - 9, text, BLUE, 11, weight=700))
    s.append(svg_text(380, 298, "整える前の画面は、作った本人にしか読めない。展示では、作った人がいなくても分かる画面にする", "#ccc", 12))
    return fig(760, 312, "\n".join(s))


def fig_progress_layout():
    """第13回の進み具合スライドの置き方の例（16:9）。"""
    s = [svg_text(350, 22, "進み具合スライドの置き方の例（この通りでなくてよい）", GREEN, 14, weight=700)]
    s.append('        <rect x="70" y="36" width="560" height="315" rx="6" fill="#F5F5F5"/>')
    boxes = [
        (86, 48, 528, 40, "作品名", "#9E9E9E"),
        (86, 98, 300, 238, "① 2つのやり方を比べた画面（スクショ）", GREEN),
        (398, 98, 216, 92, "② 比べた数と、分かったこと", AMBER),
        (398, 200, 216, 64, "③ 見せ方で直したところ", BLUE),
        (398, 274, 216, 62, "④ 第14回にやること", "#E57373"),
    ]
    for x, y, w, h, text, color in boxes:
        s.append(f'        <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{color}33" stroke="{color}" stroke-width="1.5"/>')
        s.append(svg_text(x + w / 2, y + min(h / 2 + 4, 26), text, "#222", 11, weight=700))
    s.append(svg_text(236, 222, "2つの結果が両方見えている", "#444", 10))
    s.append(svg_text(236, 238, "（並べる・表・グラフのどれでもよい）", "#444", 10))
    s.append(svg_text(506, 150, "例: 23秒 と 31秒 → 遠回りでも", "#444", 10))
    s.append(svg_text(506, 168, "ダイクストラ法のほうが8秒早い", "#444", 10))
    return fig(700, 362, "\n".join(s))


EX3 = load_example(SRC / "AL2-13-ex3.py")


def task_facts():
    """例3: 切り替えの分ごとの (分, 貪欲法, bitDP) と、最初に出す分での2つの結果。"""
    rows = EX3["compare_switches"](EX3["TASKS"])
    g, d = EX3["compare"](EX3["TASKS"], EX3["SWITCH_MINUTES"])
    best = max(rows, key=lambda r: r[1] - r[2])
    return {"rows": rows, "greedy": g, "dp": d, "switch": EX3["SWITCH_MINUTES"], "best": best,
            "clock": EX3["clock"]}
