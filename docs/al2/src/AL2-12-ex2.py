# 第12回 例2: 「定例会議」1件のまわりにあるタスクを洗い出し、先にやることを守って順番を決める
# 洗い出しは深さ優先探索（前期・第3回）、順番は貪欲法（第9回）と bitDP（第10回）。キー 1 と 2 で切り替えて比べられる。
#
# 予定表に「定例会議」と1行だけ書いても、実際には準備・連絡・役割分担・議事録など、やることが周りにたくさんある。
# しかも「何が要るかを考える」こと自体が時間のかかるタスクで、考えるまでは、その先のタスクは見えていない。
# このプログラムでは、
#   1. FIND（このタスクを考えると見つかるタスク）を深さ優先探索でたどり、全部のタスクを洗い出す
#   2. 「考える」タスクの後でしか、そこで見つかったタスクはできない、という決まりを足す
#   3. AFTER（先に終わっていないとできないタスク）も守りながら、移動と切り替えが少ない順番を決める
#
# 使い方（画面の中）
#   1 / 2 : 貪欲法 / bitDP に切り替える
#   Esc   : 終わる
#
# ★ が付いた部分を自分の仕事に書き換えると、自分のタスク洗い出しアプリになる。
import math
import os
import time

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")   # pygame のあいさつ文を出さない
import pygame  # noqa: E402

# ★ 画面のいちばん上に出る題名
TITLE = "定例会議のまわりのタスク: 洗い出して、順番を決める"

# ★ 1日が始まる時刻（9時0分を「分」で書く）
START_CLOCK = 9 * 60

# ★ 会社の中の場所 (x, y)。1目もり = 歩いて1分
PLACES = {
    "自席": (0, 0),
    "コピー機": (2, 2),
    "会議室": (9, 0),
    "営業課": (5, 4),
    "倉庫": (10, 8),
}

# ★ 仕事の種類が変わるときの「頭の切り替え」にかかる時間（分）
SWITCH_MINUTES = 6

# ★ 最初に見えているタスク（予定表に書いてある1行）
FIRST = "定例会議に何が要るか考える"

# ★ タスクの中身 (場所, 仕事の種類, 作業にかかる分)。「考える」も、時間のかかる立派なタスク
INFO = {
    "定例会議に何が要るか考える": ("自席", "考える", 10),
    "参加者の予定を聞く": ("自席", "メール", 10),
    "会議室を予約する": ("自席", "予約", 5),
    "招集メールを送る": ("自席", "メール", 10),
    "司会と書記を頼む": ("営業課", "相談", 5),
    "資料に何が要るか考える": ("自席", "考える", 5),
    "売上の数字を出す": ("自席", "集計", 20),
    "在庫を数える": ("倉庫", "集計", 25),
    "資料を作る": ("自席", "書類", 30),
    "資料を印刷する": ("コピー機", "書類", 10),
    "定例会議に出る": ("会議室", "会議", 30),
    "会議のあとを考える": ("自席", "考える", 5),
    "議事録を書く": ("自席", "書類", 20),
    "議事録を共有する": ("自席", "メール", 5),
    "宿題を担当者に伝える": ("営業課", "相談", 10),
}

# ★ そのタスクを考えると見つかるタスク（考えるまでは見えていない）
FIND = {
    "定例会議に何が要るか考える": ["参加者の予定を聞く", "会議室を予約する", "招集メールを送る",
                                   "司会と書記を頼む", "資料に何が要るか考える", "定例会議に出る",
                                   "会議のあとを考える"],
    "資料に何が要るか考える": ["売上の数字を出す", "在庫を数える", "資料を作る", "資料を印刷する"],
    "会議のあとを考える": ["議事録を書く", "議事録を共有する", "宿題を担当者に伝える"],
}

# ★ 先に終わっていないとできないタスク（例: 資料を作るには、売上と在庫の数字が先に要る）
AFTER = {
    "会議室を予約する": ["参加者の予定を聞く"],
    "招集メールを送る": ["会議室を予約する"],
    "資料を作る": ["売上の数字を出す", "在庫を数える"],
    "資料を印刷する": ["資料を作る"],
    "定例会議に出る": ["招集メールを送る", "司会と書記を頼む", "資料を印刷する"],
    "議事録を書く": ["定例会議に出る"],
    "議事録を共有する": ["議事録を書く"],
    "宿題を担当者に伝える": ["定例会議に出る"],
}

MAX_TASKS = 16      # bitDP の表が大きくなりすぎないように、タスクはここまで


def walk(task, depth, parent, found):
    """深さ優先探索: task を考えて見つかったタスクを、1つずつ奥まで調べる。
    (タスクの名前, 深さ, 見つけた「考える」タスクの名前) を、見つけた順に並べて返す。"""
    if any(name == task for name, _d, _p in found):     # 2回目に見つけたタスクは数えない
        return found
    found = found + [(task, depth, parent)]             # 元のリストは変えずに、1つ足した新しいリストにする
    for child in FIND.get(task, []):
        found = walk(child, depth + 1, task, found)
    return found


def need_mask(names, found):
    """タスクごとに「先に終わっていないといけないタスク」を、ビットの集まり（第10回）で表す。
    AFTER の決まりと、「見つけた『考える』タスクの後でしかできない」決まりの両方を入れる。"""
    index = {name: i for i, name in enumerate(names)}
    masks = []
    for name, _depth, parent in found:
        before = AFTER.get(name, []) + ([parent] if parent else [])
        mask = 0
        for b in before:
            mask = mask | (1 << index[b])
        masks.append(mask)
    return masks


def change_time(a, b):
    """タスク a を終えてからタスク b を始めるまでの時間（分）= 歩く分 + 頭の切り替えの分。"""
    (ax, ay), (bx, by) = PLACES[INFO[a][0]], PLACES[INFO[b][0]]
    walk_minutes = abs(ax - bx) + abs(ay - by)
    switch = 0 if INFO[a][1] == INFO[b][1] else SWITCH_MINUTES
    return walk_minutes + switch


def total_change(names, order):
    """order（タスクの番号の並び）の、切り替えの時間の合計（分）。"""
    return sum(change_time(names[order[i]], names[order[i + 1]]) for i in range(len(order) - 1))


def greedy(names, needs):
    """貪欲法: いまできるタスクの中から、いちばん早く始められるものへ進む。"""
    order, done = [0], 1
    while len(order) < len(names):
        here = names[order[-1]]
        ready = [j for j in range(len(names))
                 if not done & (1 << j)               # まだやっていない
                 and needs[j] & done == needs[j]]     # 先にやることが全部終わっている
        nearest = min(ready, key=lambda j: change_time(here, names[j]))
        order.append(nearest)
        done = done | (1 << nearest)
    return order


def bit_dp(names, needs):
    """bitDP: 終えたタスクの集合と最後に終えたタスクごとに、切り替えの合計の最小を表に残す。
    例1（AL2-12-ex1.py）とのちがいは、先にやることが終わっていないタスクへは進まない、の1行だけ。"""
    n = len(names)
    full = (1 << n) - 1
    table = [[math.inf] * n for _ in range(1 << n)]
    came_from = [[-1] * n for _ in range(1 << n)]
    table[1][0] = 0
    for done in range(1 << n):
        for here in range(n):
            if table[done][here] == math.inf:
                continue
            for nxt in range(n):
                if done & (1 << nxt):
                    continue
                if needs[nxt] & done != needs[nxt]:       # 先にやることが、まだ全部は終わっていない
                    continue
                new = table[done][here] + change_time(names[here], names[nxt])
                after = done | (1 << nxt)
                if new < table[after][nxt]:
                    table[after][nxt] = new
                    came_from[after][nxt] = here
    last = min(range(n), key=lambda j: table[full][j])
    return trace_back(came_from, full, last)


def trace_back(came_from, done, here):
    """came_from を最後のタスクから逆にたどって、0番から始まる順番にする。"""
    order = []
    while here != -1:
        order.append(here)
        before = came_from[done][here]
        done = done & ~(1 << here)
        here = before
    return order[::-1]


ALGORITHMS = {"1": ("貪欲法", greedy), "2": ("bitDP", bit_dp)}


def solve(names, needs, key):
    """key のアルゴリズムで解き、順番・切り替えの合計・終わる時刻・計算時間をまとめて返す。"""
    name, func = ALGORITHMS[key]
    begin = time.perf_counter()
    order = func(names, needs)
    sec = time.perf_counter() - begin
    change = total_change(names, order)
    work = sum(INFO[t][2] for t in names)
    return {"name": name, "order": order, "change": change, "end": START_CLOCK + work + change, "sec": sec}


def clock(minutes):
    """540 → '9:00' のように、分を時刻の文字にする。"""
    return f"{minutes // 60}:{minutes % 60:02d}"


def schedule(names, order):
    """順番どおりに進めたときの予定表。(始まる時刻, 終わる時刻, 番号, その前の切り替えの分) を並べて返す。"""
    rows, now = [], START_CLOCK
    for i, t in enumerate(order):
        before = change_time(names[order[i - 1]], names[t]) if i > 0 else 0
        now += before
        rows.append((now, now + INFO[names[t]][2], t, before))
        now += INFO[names[t]][2]
    return rows


def report_found(found):
    """洗い出しの結果を、字下げした木の形でターミナルに出す。"""
    print(f"洗い出し（深さ優先探索）: 最初に見えていたタスク 1個 → 見つかったタスク {len(found)}個")
    for name, depth, _parent in found:
        print("   " + "  " * depth + ("└ " if depth else "") + name)


def report(names, result):
    """ターミナルに順番の結果を出す。"""
    print(f"{result['name']}: 切り替え {result['change']}分・終わる時刻 {clock(result['end'])}"
          f"（計算 {result['sec']:.4f}秒）")
    order = [names[i] for i in result["order"]]
    for i in range(0, len(order), 5):              # 長くなるので5つずつ改行する
        print("   " + " → ".join(order[i:i + 5]) + (" →" if i + 5 < len(order) else ""))


def check(found):
    """書きまちがいを、直し方といっしょに知らせる。"""
    for name in list(FIND) + [c for cs in FIND.values() for c in cs] + list(AFTER) + \
            [b for bs in AFTER.values() for b in bs]:
        if name not in INFO:
            raise SystemExit(f"「{name}」が INFO にない。INFO に足すか、名前をそろえよう")
    for name, (place, _kind, _work) in INFO.items():
        if place not in PLACES:
            raise SystemExit(f"「{name}」の場所「{place}」が PLACES にない")
    names = [f[0] for f in found]
    for name, befores in AFTER.items():
        for b in befores:
            if name in names and b not in names:
                raise SystemExit(f"「{name}」の前にやる「{b}」が、洗い出しで見つからない。FIND のどこかに足そう")
    if len(found) > MAX_TASKS:
        raise SystemExit(f"タスクが {len(found)}個ある。bitDP のために {MAX_TASKS}個までにしよう")


# ------------------------------------------------------------
# ここから下は画面を描く部分
# ------------------------------------------------------------
FONT_FILES = ["/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
              "C:/Windows/Fonts/meiryo.ttc", "C:/Windows/Fonts/YuGothM.ttc"]
TOP, ROW = 76, 28                   # 上の余白・1行の高さ（ピクセル）
TREE_W = 330                        # 左の「洗い出した木」の幅
WIDTH, HEIGHT = TREE_W + 560, TOP + MAX_TASKS * ROW + 70
THINK_COLOR = (180, 130, 230)       # 「考える」タスクの色


def load_font(size):
    """日本語が出せるフォントを読む（Mac → Windows の順にさがす）。"""
    for path in FONT_FILES:
        if os.path.exists(path):
            return pygame.font.Font(path, size)
    return pygame.font.SysFont("hiraginosans,meiryo,yugothic,notosanscjkjp", size)


def draw_tree(screen, small, found, result):
    """左側: 洗い出した木。字下げが深さ、紫が「考える」タスク、右の数字が予定の何番目か。"""
    step = {t: row + 1 for row, t in enumerate(result["order"])}
    screen.blit(small.render("洗い出したタスク（深さ優先探索で見つけた順）", True, (150, 150, 160)), (12, TOP - 22))
    for i, (name, depth, _parent) in enumerate(found):
        y = TOP + i * ROW
        color = THINK_COLOR if INFO[name][1] == "考える" else (220, 220, 225)
        screen.blit(small.render(("└ " if depth else "") + name, True, color), (16 + depth * 22, y + 4))
        num = small.render(str(step[i]), True, (150, 150, 160))
        screen.blit(num, (TREE_W - 10 - num.get_width(), y + 4))


def draw_schedule(screen, fonts, names, result, color):
    """右側: 時刻つきの予定表。左の灰色の数字が、移動と切り替えの分。"""
    big, small = fonts
    x0 = TREE_W + 20
    pygame.draw.line(screen, (60, 60, 70), (TREE_W + 4, TOP - 20), (TREE_W + 4, HEIGHT - 50), 1)
    for row, (start, end, t, before) in enumerate(schedule(names, result["order"])):
        y = TOP + row * ROW
        place, kind, _work = INFO[names[t]]
        if before:
            screen.blit(small.render(f"+{before}分", True, (150, 150, 160)), (x0, y + 4))
        text_color = THINK_COLOR if kind == "考える" else (230, 230, 235)
        text = f"{row + 1}. {clock(start)}〜{clock(end)}  {names[t]}（{place}）"
        screen.blit(small.render(text, True, text_color), (x0 + 56, y + 4))
    info = f"切り替え合計 {result['change']}分 ・ 終わる時刻 {clock(result['end'])}"
    screen.blit(big.render(info, True, color), (x0, HEIGHT - 52))


def draw(screen, fonts, found, result):
    """木・予定表・結果の文を描く。"""
    big, small = fonts
    names = [f[0] for f in found]
    screen.fill((24, 24, 30))
    color = (255, 184, 0) if result["name"] == "貪欲法" else (118, 185, 0)
    draw_tree(screen, small, found, result)
    draw_schedule(screen, fonts, names, result, color)
    screen.blit(big.render(TITLE, True, (230, 230, 235)), (12, 6))
    head = f"{result['name']}（計算 {result['sec'] * 1000:.1f}ミリ秒・タスク {len(found)}個）"
    screen.blit(big.render(head, True, color), (TREE_W + 20, 36))
    hint = "1/2=貪欲法/bitDP  紫=考えるタスク  +○分=移動と頭の切り替え"
    screen.blit(small.render(hint, True, (150, 150, 160)), (12, HEIGHT - 24))
    pygame.display.flip()


def main():
    found = walk(FIRST, 0, None, [])
    check(found)
    names = [f[0] for f in found]
    needs = need_mask(names, found)
    report_found(found)
    for k in ALGORITHMS:
        report(names, solve(names, needs, k))

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    fonts = (load_font(20), load_font(14))
    result = solve(names, needs, "1")
    draw(screen, fonts, found, result)
    if os.environ.get("AL2_CAPTURE"):           # 授業ページの画像を作るときだけ使う
        pygame.image.save(screen, os.environ["AL2_CAPTURE"])
        return

    while True:
        event = pygame.event.wait()
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            break
        if event.type == pygame.KEYDOWN and event.unicode in ALGORITHMS:
            result = solve(names, needs, event.unicode)
            report(names, result)
            draw(screen, fonts, found, result)
    pygame.quit()


main()
