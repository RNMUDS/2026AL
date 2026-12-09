# -*- coding: utf-8 -*-
"""第12回の図（SVG）。s12.py から使う。数値は src/AL2-12-ex1.py を読みこんで計算し、コードと必ず一致させる。"""
import os
import pathlib

from common import AMBER, BLUE, GRAY, GREEN, fig, svg_text

SRC = pathlib.Path(__file__).resolve().parent.parent / "src" / "AL2-12-ex1.py"


def load_example(src=SRC):
    """例のプログラムの関数とデータを、画面を開かずに読みこむ（最後の main() だけ実行しない）。"""
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    code = src.read_text(encoding="utf-8")
    if not code.rstrip().endswith("main()"):
        raise SystemExit(f"{src.name} の最後が main() ではない。読みこみ方を見直そう")
    names = {"__name__": "ex12"}
    exec(compile(code.rstrip()[:-len("main()")], str(src), "exec"), names)
    return names


EX = load_example()
EX2 = load_example(SRC.with_name("AL2-12-ex2.py"))
TASKS = EX["TASKS"]
WRITTEN = list(range(len(TASKS)))                 # TASKS に書いた順にやる
DP = EX["bit_dp"](TASKS)
GREEDY = EX["greedy"](TASKS)


def facts():
    """本文で使う数値（書いた順・貪欲法・bitDP の切り替えの合計と終わる時刻）。"""
    clock, total = EX["clock"], EX["total_change"]
    work = sum(t[3] for t in TASKS)
    out = {"work": work, "n": len(TASKS)}
    for key, order in (("written", WRITTEN), ("greedy", GREEDY), ("dp", DP)):
        change = total(TASKS, order)
        out[key] = {"change": change, "end": clock(EX["START_CLOCK"] + work + change)}
    return out


def _timeline(s, y, label, order, color, scale):
    """1日の予定を横長の帯で描く。色の部分が作業、灰色の部分が移動と切り替え。"""
    s.append(svg_text(14, y + 19, label, color, 12, anchor="start", weight=700))
    x = 150
    for start, end, t, before in EX["schedule"](TASKS, order):
        if before:
            s.append(f'        <rect x="{x:.1f}" y="{y}" width="{before * scale:.1f}" height="28" fill="#555"/>')
            x += before * scale
        w = TASKS[t][3] * scale
        s.append(f'        <rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="28" fill="{color}" stroke="#0A0A0A"/>')
        x += w
    return x


def fig_two_days():
    """同じタスクでも、順番を変えると終わる時刻が変わる（書いた順 と bitDP の順）。"""
    f = facts()
    scale = 440 / (f["work"] + f["written"]["change"])
    s = [svg_text(350, 26, f"同じ{f['n']}個のタスクでも、順番しだいで終わる時刻が変わる", GREEN, 15, weight=700)]
    x1 = _timeline(s, 52, "TASKS に書いた順", WRITTEN, AMBER, scale)
    x2 = _timeline(s, 112, "bitDP が選んだ順", DP, GREEN, scale)
    s.append(svg_text(x1 + 8, 71, f"{f['written']['end']} 終わり", AMBER, 12, anchor="start", weight=700))
    s.append(svg_text(x2 + 8, 131, f"{f['dp']['end']} 終わり", GREEN, 12, anchor="start", weight=700))
    s.append(svg_text(150, 100, f"移動と切り替え 合計 {f['written']['change']}分", "#bbb", 11, anchor="start"))
    s.append(svg_text(150, 160, f"移動と切り替え 合計 {f['dp']['change']}分", "#bbb", 11, anchor="start"))
    s.append('        <rect x="420" y="176" width="14" height="12" fill="#555"/>')
    s.append(svg_text(440, 186, "= 歩く・頭を切り替える時間（何も進まない）", GRAY, 11, anchor="start"))
    s.append(svg_text(350, 212, f"作業の時間（合計 {f['work']}分）はどちらも同じ。ちがうのは灰色の部分だけ", "#ccc", 12))
    return fig(700, 226, "\n".join(s))


PICK = [0, 1, 3, 4]       # 図に出す4つのタスク（メール・見積書・資料を印刷・定例会議）
NODE_POS = [(120, 80), (580, 80), (120, 250), (580, 250)]


def fig_task_graph():
    """タスクを「回る地点」、切り替えの時間を「地点の間の距離」と見た図。"""
    change = EX["change_time"]
    s = [svg_text(350, 24, "タスク = 回る地点、切り替えの時間 = 地点の間の距離", GREEN, 15, weight=700)]
    for i in range(len(PICK)):
        for j in range(i + 1, len(PICK)):
            (x1, y1), (x2, y2) = NODE_POS[i], NODE_POS[j]
            m = change(TASKS[PICK[i]], TASKS[PICK[j]])
            s.append(f'        <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#555" stroke-width="2"/>')
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            if (i, j) == (0, 3):
                mx, my = mx - 70, my - 22          # 2本の斜めの線の交わる所を避ける
            elif (i, j) == (1, 2):
                mx, my = mx + 70, my - 22
            s.append(f'        <rect x="{mx - 26}" y="{my - 13}" width="52" height="22" rx="6" fill="#0A0A0A" stroke="{AMBER}"/>')
            s.append(svg_text(mx, my + 3, f"{m}分", AMBER, 12, weight=700))
    for k, (x, y) in zip(PICK, NODE_POS):
        name, place, kind, work = TASKS[k]
        s.append(f'        <rect x="{x - 92}" y="{y - 30}" width="184" height="60" rx="12" fill="#141414" stroke="{GREEN}" stroke-width="1.6"/>')
        s.append(svg_text(x, y - 6, name, "#E0E0E0", 13, weight=700))
        s.append(svg_text(x, y + 16, f"{place}・{kind}・作業{work}分", GRAY, 11))
    s.append(svg_text(350, 312, "線の上の数字 = 歩く分（縦の差＋横の差）＋ 仕事の種類が変わるなら頭の切り替えの"
                      f"{EX['SWITCH_MINUTES']}分", "#ccc", 12))
    return fig(700, 326, "\n".join(s))


def fig_progress_layout():
    """進み具合スライドの置き方の例（16:9）。"""
    s = [svg_text(350, 22, "進み具合スライドの置き方の例（この通りでなくてよい）", GREEN, 14, weight=700)]
    s.append('        <rect x="70" y="36" width="560" height="315" rx="6" fill="#F5F5F5"/>')
    boxes = [
        (86, 48, 528, 40, "作品名（第11回から変えてもよい）", "#9E9E9E"),
        (86, 98, 300, 238, "① 自分のデータで動いた画面（スクショ）", GREEN),
        (398, 98, 216, 92, "② 動いている関数と、入るもの・出るもの", AMBER),
        (398, 200, 216, 64, "③ 今日できたこと・企画から変えた点", "#4FC3F7"),
        (398, 274, 216, 62, "④ 第13回にやること", "#E57373"),
    ]
    for x, y, w, h, text, color in boxes:
        s.append(f'        <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{color}33" stroke="{color}" stroke-width="1.5"/>')
        s.append(svg_text(x + w / 2, y + min(h / 2 + 4, 26), text, "#222", 11, weight=700))
    s.append(svg_text(236, 230, "TITLE が自分の作品名・データが自分のもの", "#444", 10))
    s.append(svg_text(506, 150, "例: bit_dp(tasks) ← タスクの一覧", "#444", 10))
    s.append(svg_text(506, 168, "→ 切り替えが最少の順番", "#444", 10))
    return fig(700, 362, "\n".join(s))


PURPLE = "#B482E6"


def meeting():
    """例2の洗い出しの結果と、3つの順番（見つけた順・貪欲法・bitDP）の数値。"""
    found = EX2["walk"](EX2["FIRST"], 0, None, [])
    names = [f[0] for f in found]
    needs = EX2["need_mask"](names, found)
    work = sum(EX2["INFO"][t][2] for t in names)
    out = {"found": found, "n": len(found), "think": sum(EX2["INFO"][t][1] == "考える" for t in names)}
    for key, order in (("found_order", list(range(len(names)))),
                       ("greedy", EX2["greedy"](names, needs)), ("dp", EX2["bit_dp"](names, needs))):
        change = EX2["total_change"](names, order)
        out[key] = {"change": change, "end": EX2["clock"](EX2["START_CLOCK"] + work + change)}
    return out


def fig_meeting_tree():
    """「定例会議」1行から、考えるたびにタスクが見つかっていく木と、先にやることの決まり。"""
    m = meeting()
    after = EX2["AFTER"]
    row_h, top = 24, 74
    s = [svg_text(350, 24, f"予定表の「定例会議」1行のまわりに、やることが{m['n']}個ある", GREEN, 15, weight=700),
         svg_text(30, 52, "洗い出した順（深さ優先探索）", GRAY, 11, anchor="start"),
         svg_text(352, 52, "先に終わっていないとできないタスク（AFTER）", GRAY, 11, anchor="start")]
    pos = {}
    for i, (name, depth, parent) in enumerate(m["found"]):
        y = top + i * row_h
        x = 30 + depth * 34
        pos[name] = (x, y)
        if parent:
            px, py = pos[parent]
            s.append(f'        <path d="M{px + 8},{py + 5} V{y - 4} H{x - 4}" fill="none" stroke="#555" stroke-width="1.2"/>')
        think = EX2["INFO"][name][1] == "考える"
        s.append(svg_text(x, y, name, PURPLE if think else "#E0E0E0", 12.5, anchor="start",
                          weight=700 if think else None))
        if name in after:
            s.append(svg_text(352, y, "← " + "・".join(after[name]), "#bbb", 10.5, anchor="start"))
    y = top + m["n"] * row_h + 6
    s.append(svg_text(30, y, "紫 = 「何が要るか考える」タスク。考えるまでは、その下のタスクは見えていない（考えた後でしかできない）",
                      PURPLE, 11.5, anchor="start"))
    return fig(700, y + 18, "\n".join(s))
