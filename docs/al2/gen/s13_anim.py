# -*- coding: utf-8 -*-
"""第13回のアニメーション図（SVG の animate）。数値はすべて src/AL2-13-ex1.py・ex2.py を動かして作る。"""
from common import AMBER, BLUE, GRAY, GREEN, RED, fig, svg_text
from s13_parts import EX1, robot_facts, route_facts

DUR = 12          # アニメーション1周の秒数


def appear(a, dur=DUR):
    """1周のうち割合 a の時点で現れ、最後まで残る（1周ごとに最初から）。"""
    a = min(max(a, 0.0), 0.985)
    return (f'<animate attributeName="opacity" values="0;0;1;1" keyTimes="0;{a:.3f};{a + 0.01:.3f};1" '
            f'dur="{dur}s" repeatCount="indefinite"/>')


def hexcolor(rgb):
    return "#%02x%02x%02x" % rgb


# ────────────────────────────────────────────────────────────
# 1. 比べる仕組みの流れ（同じデータ → 2つのやり方 → 同じ measure → 表）
# ────────────────────────────────────────────────────────────
def fig_flow():
    """同じデータを2つのやり方に渡し、同じ関数で測って表に並べる流れ。"""
    f = robot_facts()
    L, R = f["left"], f["right"]
    s = [svg_text(350, 24, "比べる仕組み: 同じデータを2つに渡し、同じ関数で測って並べる", GREEN, 15, weight=700)]
    # データの箱
    s.append(f'        <g opacity="0"><rect x="16" y="112" width="132" height="70" rx="10" fill="#1d1d26" stroke="{BLUE}" stroke-width="1.6"/>'
             + svg_text(82, 140, "同じデータ", BLUE, 13, weight=700) + svg_text(82, 162, "地図・S・G", "#ccc", 11)
             + appear(0.02) + '</g>')
    lanes = [(70, "bfs", "幅優先探索", GREEN, L), (210, "dijkstra", "ダイクストラ法", AMBER, R)]
    for y, func, name, color, res in lanes:
        path = f"M148,147 C180,147 180,{y + 6} 212,{y + 6}"
        s.append(f'        <path d="{path}" fill="none" stroke="#555" stroke-width="1.6" stroke-dasharray="4 4" opacity="0">{appear(0.08)}</path>')
        s.append(f'        <circle r="6" fill="{BLUE}" opacity="0">'
                 f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.1;0.11;0.24;0.25;1" dur="{DUR}s" repeatCount="indefinite"/>'
                 f'<animateMotion path="{path}" keyPoints="0;0;1;1" keyTimes="0;0.1;0.24;1" calcMode="linear" dur="{DUR}s" repeatCount="indefinite"/></circle>')
        # measure の外わくと、中のアルゴリズム
        s.append(f'        <g opacity="0"><rect x="212" y="{y - 30}" width="200" height="72" rx="10" fill="#141414" stroke="#888" stroke-dasharray="5 3"/>'
                 + svg_text(222, y - 14, "measure（同じものさし）", GRAY, 10.5, anchor="start")
                 + f'<rect x="232" y="{y - 6}" width="160" height="34" rx="8" fill="{color}22" stroke="{color}" stroke-width="1.6"/>'
                 + svg_text(312, y + 16, f"{func}（{name}）", color, 12, weight=700) + appear(0.16) + '</g>')
        s.append(f'        <line x1="412" y1="{y + 6}" x2="452" y2="{y + 6}" stroke="#555" stroke-width="1.6" opacity="0">{appear(0.3)}</line>')
        s.append(f'        <polygon points="452,{y + 1} 460,{y + 6} 452,{y + 11}" fill="#555" opacity="0">{appear(0.3)}</polygon>')
        vals = [f"{res['steps']}マス", f"{res['time']}秒", f"調べた {res['checked']}"]
        for k, v in enumerate(vals):
            s.append(f'        <g opacity="0">{svg_text(470 + k * 72, y + 11, v, color, 12.5, anchor="start", weight=700)}{appear(0.34 + k * 0.08)}</g>')
    # ◎ と一言
    s.append(f'        <g opacity="0">{svg_text(470, 106, "◎ 道が短い", GREEN, 11, anchor="start")}{appear(0.62)}</g>')
    s.append(f'        <g opacity="0">{svg_text(542, 246, "◎ 早く着く", AMBER, 11, anchor="start")}{appear(0.62)}</g>')
    s.append(f'        <g opacity="0"><rect x="150" y="262" width="400" height="34" rx="8" fill="#1a1a10" stroke="{AMBER}"/>'
             + svg_text(350, 284, f"分かったこと: 遠回りでも、ダイクストラ法のほうが {L['time'] - R['time']}秒 早い", "#E0E0E0", 13, weight=700)
             + appear(0.72) + '</g>')
    return fig(700, 310, "\n".join(s))


# ────────────────────────────────────────────────────────────
# 2. ずるい比べ方 / ずるくない比べ方
# ────────────────────────────────────────────────────────────
def _mini_map(s, x, y, w, h, color, label, cones):
    s.append(f'        <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#20232c" stroke="{color}" stroke-width="1.4"/>')
    for cx, cy in cones:
        s.append(f'        <rect x="{x + cx}" y="{y + cy}" width="14" height="14" fill="#285a96"/>')
    s.append(svg_text(x + w / 2, y + h + 16, label, color, 11, weight=700))


def fig_fair():
    """ちがう地図で比べると、差がどこから来たか分からない。"""
    s = [svg_text(350, 24, "ちがうデータで比べると、差の理由が分からない", GREEN, 15, weight=700)]
    hard, easy = [(20, 14), (36, 14), (52, 30), (20, 46), (70, 46)], [(70, 14)]
    # ずるい
    s.append(f'        <rect x="14" y="40" width="326" height="214" rx="12" fill="#141414" stroke="{RED}" stroke-width="1.6"/>')
    s.append(svg_text(177, 64, "× ずるい比べ方", RED, 14, weight=700))
    _mini_map(s, 40, 80, 120, 76, GREEN, "幅優先探索 ← 混んだ地図", hard)
    _mini_map(s, 194, 80, 120, 76, AMBER, "ダイクストラ法 ← すいた地図", easy)
    s.append(svg_text(177, 200, "ダイクストラ法が速かったのは、", "#ccc", 12))
    s.append(svg_text(177, 220, "やり方のせい？ 地図のせい？ → 分からない", "#ccc", 12))
    # ずるくない
    s.append(f'        <rect x="360" y="40" width="326" height="214" rx="12" fill="#141414" stroke="{GREEN}" stroke-width="1.6"/>')
    s.append(svg_text(523, 64, "○ ずるくない比べ方", GREEN, 14, weight=700))
    _mini_map(s, 386, 80, 120, 76, GREEN, "幅優先探索 ← 地図A", hard)
    _mini_map(s, 540, 80, 120, 76, AMBER, "ダイクストラ法 ← 地図A", hard)
    s.append(svg_text(523, 200, "地図が同じなので、差が出たら", "#ccc", 12))
    s.append(svg_text(523, 220, "それはやり方のちがい → 説明できる", "#ccc", 12))
    s.append(svg_text(350, 276, "青い四角 = 混雑エリア（通るのに時間がかかる）", GRAY, 11))
    return fig(700, 290, "\n".join(s))


# ────────────────────────────────────────────────────────────
# 3. 例1: 2つの探索が広がる様子を並べて見せる
# ────────────────────────────────────────────────────────────
CELL = 20


def _explore_keys(grid, start, func, key):
    """調べたマスを「調べた順」に並べるためのかぎ（幅優先探索=マス数、ダイクストラ法=かかる時間）。"""
    out = {}
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if EX1["COST"][grid[r][c]] is None:
                continue
            path, _done = func(grid, start, (r, c))
            out[(r, c)] = len(path) - 1 if key == "steps" else EX1["total_time"](grid, path)
    return out


def _explore_map(s, x0, y0, grid, start, goal, res, keys, color, t0, t1):
    """1つの地図: 調べたマスが順に色づき（t0〜t1）、そのあと道の丸が出る。"""
    for r, row in enumerate(grid):
        for c, mark in enumerate(row):
            s.append(f'        <rect x="{x0 + c * CELL}" y="{y0 + r * CELL}" width="{CELL - 1}" height="{CELL - 1}" '
                     f'fill="{hexcolor(EX1["COLOR"].get(mark, (52, 56, 70)))}"/>')
    order = sorted(res["done"], key=lambda p: (keys[p], p))
    for i, (r, c) in enumerate(order):
        a = t0 + (t1 - t0) * i / len(order)
        s.append(f'        <rect x="{x0 + c * CELL}" y="{y0 + r * CELL}" width="{CELL - 1}" height="{CELL - 1}" '
                 f'fill="{color}" opacity="0">'
                 f'<animate attributeName="opacity" values="0;0;0.45;0.45" keyTimes="0;{a:.3f};{a + 0.01:.3f};1" dur="{DUR}s" repeatCount="indefinite"/></rect>')
    for i, (r, c) in enumerate(res["path"]):
        a = t1 + 0.12 * i / len(res["path"])
        s.append(f'        <circle cx="{x0 + c * CELL + CELL / 2}" cy="{y0 + r * CELL + CELL / 2}" r="5" fill="{color}" '
                 f'stroke="#000" stroke-width="0.8" opacity="0">{appear(a)}</circle>')
    for (r, c), t in ((start, "S"), (goal, "G")):
        s.append(svg_text(x0 + c * CELL + CELL / 2, y0 + r * CELL + 14, t, "#fff", 12, weight=700))


def fig_explore():
    """例1の画面が見せること: 同じ地図で、2つの探索がどう広がり、どの道を選ぶか。"""
    f = robot_facts()
    L, R = f["left"], f["right"]
    grid = list(EX1["MAP"])
    start, goal = EX1["find"](grid, "S"), EX1["find"](grid, "G")
    w = len(grid[0]) * CELL
    xs = (28, 700 - 28 - w)
    y0 = 70
    s = [svg_text(350, 24, "同じ地図・同じ行き先で、2つの探索を同時に動かす", GREEN, 15, weight=700),
         svg_text(xs[0] + w / 2, 56, "幅優先探索（近いマスから順に）", GREEN, 12.5, weight=700),
         svg_text(xs[1] + w / 2, 56, "ダイクストラ法（時間が少ないマスから順に）", AMBER, 12.5, weight=700)]
    _explore_map(s, xs[0], y0, grid, start, goal, L, _explore_keys(grid, start, EX1["bfs"], "steps"), "#76B900", 0.04, 0.5)
    _explore_map(s, xs[1], y0, grid, start, goal, R, _explore_keys(grid, start, EX1["dijkstra"], "time"), "#FFB800", 0.04, 0.5)
    ty = y0 + len(grid) * CELL + 26
    for x, res, color in ((xs[0], L, GREEN), (xs[1], R, AMBER)):
        line1 = svg_text(x + w / 2, ty, "道 %dマス・%d秒" % (res["steps"], res["time"]), color, 13.5, weight=700)
        line2 = svg_text(x + w / 2, ty + 20, "調べたマス %d" % res["checked"], "#ccc", 12)
        s.append(f'        <g opacity="0">{line1}{line2}{appear(0.66)}</g>')
    s.append(f'        <g opacity="0">{svg_text(xs[1] + w / 2 + 70, ty, "◎", AMBER, 14, weight=700)}{appear(0.72)}</g>')
    s.append(f'        <g opacity="0"><rect x="120" y="{ty + 34}" width="460" height="30" rx="8" fill="#1a1a10" stroke="{AMBER}"/>'
             + svg_text(350, ty + 54, f"混雑（青）と荷おろし場（茶）をよけて、{R['steps'] - L['steps']}マス遠回りでも {L['time'] - R['time']}秒 早い",
                        "#E0E0E0", 12.5, weight=700) + appear(0.78) + '</g>')
    s.append(svg_text(350, ty + 84, "薄い色 = 答えが出るまでに調べたマス。丸 = 選んだ道", GRAY, 11))
    return fig(700, ty + 96, "\n".join(s))


# ────────────────────────────────────────────────────────────
# 4. 例2: 地点を増やすとグラフが伸びていく
# ────────────────────────────────────────────────────────────
def fig_sizes():
    """地点の数を1つずつ増やしながら測ると、2つのグラフがどう伸びるか。"""
    rf = route_facts()
    rows = rf["rows"]
    n = len(rows)
    s = [svg_text(350, 24, "地点を1つずつ増やしながら、同じ地図で2つを測る", GREEN, 15, weight=700)]
    base, ch, cw = 250, 170, 290
    charts = ((24, "貪欲法は最短より何%長いか", "longer", AMBER, "%"),
              (386, "bitDP が調べる組み合わせの数（計算の手間）", "work", GREEN, ""))
    # 調べる組み合わせの数 = 2^n × n × n（計算時間と同じように、地点が1つ増えると約2倍になる）
    work = {r["n"]: (1 << r["n"]) * r["n"] * r["n"] for r in rows}
    for x0, title, key, color, unit in charts:
        s.append(svg_text(x0 + cw / 2, 54, title, color, 12.5, weight=700))
        s.append(f'        <line x1="{x0}" y1="{base}" x2="{x0 + cw}" y2="{base}" stroke="#666" stroke-width="1.5"/>')
        vals = [r["longer"] if key == "longer" else work[r["n"]] for r in rows]
        top = max(vals)
        g = cw / n
        for i, (r, v) in enumerate(zip(rows, vals)):
            a = 0.05 + 0.7 * i / n
            h = max(v / top * ch, 1)
            x = x0 + i * g + 3
            s.append(f'        <rect x="{x:.1f}" y="{base - h:.1f}" width="{g - 6:.1f}" height="{h:.1f}" fill="{color}" opacity="0">{appear(a)}</rect>')
            label = f"{v:.0f}{unit}" if key == "longer" else (f"{v:.0f}" if v < 10000 else f"{v / 10000:.0f}万")
            s.append(f'        <g opacity="0">{svg_text(x + (g - 6) / 2, base - h - 5, label, color, 9.5)}{appear(a)}</g>')
            s.append(f'        <g opacity="0">{svg_text(x + (g - 6) / 2, base + 15, r["n"], GRAY, 10)}{appear(a)}</g>')
        s.append(svg_text(x0 + cw - 30, base + 32, "地点の数（か所）", GRAY, 10.5))
    last = rows[-1]
    s.append(f'        <g opacity="0"><rect x="60" y="296" width="580" height="50" rx="8" fill="#1a1a10" stroke="{AMBER}"/>'
             + svg_text(350, 316, f"貪欲法: いつも一瞬だが、{last['n']}か所では平均 {last['longer']:.1f}% 遠回り（地図によってでこぼこ）", "#E0E0E0", 12.5, weight=700)
             + svg_text(350, 336, "bitDP: いつも最短だが、地点が1つ増えるごとに手間が約2倍（グラフが急に伸びる）", "#E0E0E0", 12.5, weight=700)
             + appear(0.82) + '</g>')
    s.append(svg_text(350, 364, f"左は例2を {rf['trials']}通りの地図で動かした平均。右は bitDP の二重の for が回る回数（2の n乗 × n × n）", GRAY, 11))
    return fig(700, 376, "\n".join(s))


# ────────────────────────────────────────────────────────────
# 5. 例3: 頭の切り替えの分を変えると、2本の予定の帯と差がどう変わるか
# ────────────────────────────────────────────────────────────
def _frame(a, b):
    """1周のうち a〜b の間だけ見える（コマ送り）。"""
    return (f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
            f'keyTimes="0;{a:.3f};{a + 0.002:.3f};{b - 0.002:.3f};{b:.3f};1" dur="{DUR}s" repeatCount="indefinite"/>')


def _band(EX3, y, res, switch, scale, x0):
    tasks = EX3["TASKS"]
    parts, x = [], x0
    for i, t in enumerate(res["order"]):
        if i:
            gap = EX3["change_time"](tasks[res["order"][i - 1]], tasks[t], switch) * scale
            parts.append(f'<rect x="{x:.1f}" y="{y + 8}" width="{gap:.1f}" height="12" fill="#4a4a55"/>')
            x += gap
        w = tasks[t][3] * scale
        parts.append(f'<rect x="{x:.1f}" y="{y}" width="{w - 0.8:.1f}" height="28" fill="{hexcolor(EX3["kind_color"](tasks[t][2]))}"/>')
        x += w
    return "".join(parts), x


def fig_switch():
    """切り替えの分を 0 → 15 と変えていくと、2本の帯と「bitDP で早く終わる分」がどう変わるか。"""
    from s13_parts import EX3, task_facts
    f = task_facts()
    rows = f["rows"]
    k = len(rows)
    x0, bw = 96, 560
    longest = max(max(EX3["compare"](EX3["TASKS"], s)[0]["end"] for s, _g, _d in rows) - EX3["START_CLOCK"], 1)
    scale = bw / longest
    s = [svg_text(350, 24, "頭の切り替えの分を変えながら、同じタスクで2つを比べる", GREEN, 15, weight=700),
         svg_text(14, 82, "貪欲法", AMBER, 13, anchor="start", weight=700),
         svg_text(14, 142, "bitDP", GREEN, 13, anchor="start", weight=700)]
    for i, (sw, _g, _d) in enumerate(rows):
        a, b = 0.02 + 0.8 * i / k, 0.02 + 0.8 * (i + 1) / k
        if i == k - 1:
            b = 0.999
        g, d = EX3["compare"](EX3["TASKS"], sw)
        gb, gx = _band(EX3, 64, g, sw, scale, x0)
        db, dx = _band(EX3, 124, d, sw, scale, x0)
        clk = EX3["clock"]
        s.append(f'        <g opacity="0">{_frame(a, b)}'
                 + svg_text(350, 48, f"頭の切り替え {sw}分", "#E0E0E0", 13.5, weight=700)
                 + gb + db
                 + svg_text(gx + 6, 83, clk(g["end"]), AMBER, 11, anchor="start", weight=700)
                 + svg_text(dx + 6, 143, clk(d["end"]), GREEN, 11, anchor="start", weight=700)
                 + '</g>')
    base, hmax = 300, 90
    top = max(g - d for _s, g, d in rows) or 1
    s.append(svg_text(350, 186, "bitDP のほうが何分早く終わるか", "#E0E0E0", 12.5, weight=700))
    s.append(f'        <line x1="{x0}" y1="{base}" x2="{x0 + bw}" y2="{base}" stroke="#666" stroke-width="1.5"/>')
    gw = bw / k
    for i, (sw, g, d) in enumerate(rows):
        a = 0.02 + 0.8 * i / k + 0.02
        h = max((g - d) / top * hmax, 1)
        x = x0 + i * gw + 18
        s.append(f'        <g opacity="0">{appear(a)}<rect x="{x:.1f}" y="{base - h:.1f}" width="{gw - 36:.1f}" height="{h:.1f}" fill="{GREEN}"/>'
                 + svg_text(x + (gw - 36) / 2, base - h - 5, f"{g - d}分", "#E0E0E0", 11)
                 + svg_text(x + (gw - 36) / 2, base + 15, f"切り替え{sw}分", GRAY, 10.5) + '</g>')
    gap_max = max(g - d for _s, g, d in rows)
    bs = "・".join(str(sw) for sw, g, d in rows if g - d == gap_max)
    s.append(f'        <g opacity="0">{appear(0.84)}<rect x="70" y="326" width="560" height="50" rx="8" fill="#1a1a10" stroke="{AMBER}"/>'
             + svg_text(350, 346, "0分では同じ順番。中くらい（{}分）で差がいちばん大きい".format(bs), "#E0E0E0", 12.5, weight=700)
             + svg_text(350, 366, "重すぎると、貪欲法も同じ種類の仕事を続けるので、差は小さくなる", "#E0E0E0", 12.5, weight=700)
             + '</g>')
    s.append(svg_text(350, 394, "帯の色 = 仕事の種類、灰色 = 移動と頭の切り替え。右の時刻 = 終わる時刻", GRAY, 11))
    return fig(700, 406, "\n".join(s))
