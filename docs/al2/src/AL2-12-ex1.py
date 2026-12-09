# 第12回 例: 1日のタスクを「回る地点」と見て、むだな移動と切り替えが少ない順番を決める
# 貪欲法（第9回）と bitDP（第10回）を、キー 1 と 2 で切り替えて比べられる。
# 第11回のひな形2（配送ルート）と同じ問題の形。「地点」が「タスク」に、「距離」が「切り替えの時間」に変わっただけ。
#
# 使い方（画面の中）
#   1 / 2          : 貪欲法 / bitDP に切り替える
#   予定の行をクリック : そのタスクを「今日はやらない」にする（0番の始業は消えない）
#   R              : 消したタスクを全部もどす
#   Esc            : 終わる
#
# ★ が付いた部分を自分の仕事に書き換えると、自分のタスク管理アプリになる。
# greedy と bit_dp（アルゴリズムの本体）は第11回のひな形2とほぼ同じ。ちがいは、距離の計算（change_time）と、
# 最初のタスクに戻らないことの2つ。
import math
import os
import time

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")   # pygame のあいさつ文を出さない
import pygame  # noqa: E402

# ★ 画面のいちばん上に出る題名
TITLE = "今日のタスク: むだな移動と切り替えが少ない順番"

# ★ 1日が始まる時刻（9時0分を「分」で書く）
START_CLOCK = 9 * 60

# ★ 会社の中の場所 (x, y)。1目もり = 歩いて1分。x と y は 0〜12 くらいまで（大きいと画面が大きくなる）
PLACES = {
    "自席": (0, 0),
    "コピー機": (2, 2),
    "会議室": (9, 0),
    "経理部": (1, 7),
    "倉庫": (10, 8),
}

# ★ 仕事の種類が変わるときの「頭の切り替え」にかかる時間（分）。同じ種類が続けば0分
SWITCH_MINUTES = 6

# ★ 今日のタスク (名前, 場所, 仕事の種類, 作業にかかる分)。0番が最初にやること（始業）。名前は15字くらいまで
TASKS = [
    ("メールを読む", "自席", "メール", 15),
    ("見積書を作る", "自席", "書類", 30),
    ("売上をまとめる", "自席", "集計", 20),
    ("会議の資料を印刷", "コピー機", "書類", 10),
    ("定例会議", "会議室", "会議", 30),
    ("お客様とオンライン打合せ", "会議室", "会議", 20),
    ("在庫を数える", "倉庫", "集計", 25),
    ("届いた荷物を確かめる", "倉庫", "検品", 15),
    ("経費を精算する", "経理部", "書類", 10),
    ("請求書を出す", "経理部", "書類", 10),
    ("お客様に返信", "自席", "メール", 10),
]

MAX_TASKS = 16      # bitDP の表が大きくなりすぎないように、タスクはここまで


def change_time(a, b):
    """タスク a を終えてからタスク b を始めるまでの時間（分）= 歩く分 + 頭の切り替えの分。
    タスクは (名前, 場所, 種類, 作業の分) なので、[1] が場所、[2] が種類。"""
    (ax, ay), (bx, by) = PLACES[a[1]], PLACES[b[1]]
    walk = abs(ax - bx) + abs(ay - by)          # 廊下を縦と横に歩くので、縦の差 + 横の差
    switch = 0 if a[2] == b[2] else SWITCH_MINUTES
    return walk + switch


def total_change(tasks, order):
    """order（タスクの番号の並び）の、切り替えの時間の合計（分）。"""
    return sum(change_time(tasks[order[i]], tasks[order[i + 1]]) for i in range(len(order) - 1))


def greedy(tasks):
    """貪欲法（第9回）: いま終えたタスクから、いちばん早く始められる残りのタスクへ進む。"""
    order = [0]
    left = set(range(1, len(tasks)))
    while left:
        here = tasks[order[-1]]
        nearest = min(left, key=lambda j: change_time(here, tasks[j]))
        order.append(nearest)
        left.remove(nearest)
    return order                                 # 1日の仕事なので、最初のタスクには戻らない


def bit_dp(tasks):
    """bitDP（第10回）: 終えたタスクの集合と、最後に終えたタスクごとに、いちばん短い切り替えの合計だけを表に残す。"""
    n = len(tasks)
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
                new = table[done][here] + change_time(tasks[here], tasks[nxt])
                after = done | (1 << nxt)
                if new < table[after][nxt]:
                    table[after][nxt] = new
                    came_from[after][nxt] = here
    last = min(range(n), key=lambda j: table[full][j])   # 0番に戻らないので、戻る分を足さない
    return trace_back(came_from, full, last)


def trace_back(came_from, done, here):
    """came_from を最後のタスクから逆にたどって、0番から始まる順番にする。"""
    order = []
    while here != -1:
        order.append(here)
        before = came_from[done][here]       # here の1つ前に終えたタスク
        done = done & ~(1 << here)           # here のけたを0にして、1つ前の状態に戻る
        here = before
    return order[::-1]


ALGORITHMS = {"1": ("貪欲法", greedy), "2": ("bitDP", bit_dp)}


def solve(tasks, key):
    """key のアルゴリズムで解き、順番・切り替えの合計・終わる時刻・計算時間をまとめて返す。"""
    name, func = ALGORITHMS[key]
    begin = time.perf_counter()
    order = func(tasks)
    sec = time.perf_counter() - begin
    change = total_change(tasks, order)
    work = sum(task[3] for task in tasks)
    return {"name": name, "order": order, "change": change, "end": START_CLOCK + work + change, "sec": sec}


def clock(minutes):
    """540 → '9:00' のように、分を時刻の文字にする。"""
    return f"{minutes // 60}:{minutes % 60:02d}"


def schedule(tasks, order):
    """順番どおりに進めたときの予定表。(始まる時刻, 終わる時刻, 番号, その前の切り替えの分) を並べて返す。"""
    rows, now = [], START_CLOCK
    for i, t in enumerate(order):
        before = change_time(tasks[order[i - 1]], tasks[t]) if i > 0 else 0
        now += before
        rows.append((now, now + tasks[t][3], t, before))
        now += tasks[t][3]
    return rows


def report(tasks, result):
    """ターミナルに結果を出す。"""
    print(f"{result['name']}: 切り替え {result['change']}分・終わる時刻 {clock(result['end'])}"
          f"（計算 {result['sec']:.4f}秒）")
    order = [tasks[i][0] for i in result["order"]]
    for i in range(0, len(order), 6):              # 長くなるので6つずつ改行する
        print("   " + " → ".join(order[i:i + 6]) + (" →" if i + 6 < len(order) else ""))


def check(tasks):
    """TASKS の書きまちがいを、直し方といっしょに知らせる。"""
    if not 2 <= len(tasks) <= MAX_TASKS:
        raise SystemExit(f"TASKS は 2〜{MAX_TASKS}個にしよう（いまは {len(tasks)}個）")
    for task in tasks:
        if len(task) != 4:
            raise SystemExit(f"{task} は (名前, 場所, 種類, 作業の分) の4つで書こう")
        if task[1] not in PLACES:
            raise SystemExit(f"「{task[0]}」の場所「{task[1]}」が PLACES にない。PLACES に足すか、名前をそろえよう")


# ------------------------------------------------------------
# ここから下は画面を描く部分
# ------------------------------------------------------------
FONT_FILES = ["/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
              "C:/Windows/Fonts/meiryo.ttc", "C:/Windows/Fonts/YuGothM.ttc"]
UNIT, TOP, ROW = 34, 70, 30         # 地図の1目もり・上の余白・予定表の1行の高さ（ピクセル）
MAP_W = (max(x for x, y in PLACES.values()) + 2) * UNIT + 50      # 左の地図の幅（いちばん右の場所に合わせる）
MAP_H = TOP + 40 + (max(y for x, y in PLACES.values()) + 2) * UNIT  # 地図の下の端
WIDTH, HEIGHT = MAP_W + 530, max(TOP + MAX_TASKS * ROW, MAP_H) + 80
KIND_COLORS = [(90, 150, 230), (255, 184, 0), (118, 185, 0), (230, 110, 110),
               (180, 130, 230), (80, 200, 200), (220, 160, 110), (160, 160, 170)]


def load_font(size):
    """日本語が出せるフォントを読む（Mac → Windows の順にさがす）。"""
    for path in FONT_FILES:
        if os.path.exists(path):
            return pygame.font.Font(path, size)
    return pygame.font.SysFont("hiraginosans,meiryo,yugothic,notosanscjkjp", size)


def kind_color(tasks, kind):
    """仕事の種類ごとの色。tasks に出てきた順に色を決める（タスクを消しても色が変わらないよう、元の TASKS を渡す）。"""
    kinds = list(dict.fromkeys(task[2] for task in tasks))
    return KIND_COLORS[kinds.index(kind) % len(KIND_COLORS)]


def place_pos(place):
    """場所の (x, y) を画面の中のピクセルの位置にする。"""
    x, y = PLACES[place]
    return (50 + x * UNIT, TOP + 40 + y * UNIT)


def draw_map(screen, fonts, tasks, result, color):
    """左側: 会社の地図と、歩く道すじ（縦と横に歩く）を描く。"""
    small = fonts[1]
    order = result["order"]
    for a, b in zip(order, order[1:]):
        (ax, ay), (bx, by) = place_pos(tasks[a][1]), place_pos(tasks[b][1])
        if (ax, ay) != (bx, by):
            pygame.draw.lines(screen, color, False, [(ax, ay), (bx, ay), (bx, by)], 3)
    for place in PLACES:                        # 線の上に箱を描いて、場所の名前が読めるようにする
        x, y = place_pos(place)
        label = small.render(place, True, (230, 230, 235))
        w = max(56, label.get_width() + 14)
        pygame.draw.rect(screen, (45, 48, 60), (x - w // 2, y - 15, w, 30), border_radius=8)
        screen.blit(label, (x - label.get_width() // 2, y - 10))
        steps = [str(row + 1) for row, t in enumerate(order) if tasks[t][1] == place]
        if steps:                               # その場所で何番目のタスクをするか
            mark = small.render("・".join(steps) + "番目", True, color)
            screen.blit(mark, (max(4, x - mark.get_width() // 2), y + 17))   # 画面の左からはみ出さない


def draw_schedule(screen, fonts, tasks, result, color):
    """右側: 時刻つきの予定表。タスクの前の灰色の数字が、移動と切り替えの分。"""
    big, small = fonts
    x0 = MAP_W + 10
    for row, (start, end, t, before) in enumerate(schedule(tasks, result["order"])):
        y = TOP + row * ROW
        name, place, kind, _work = tasks[t]
        pygame.draw.rect(screen, kind_color(TASKS, kind), (x0, y + 3, 8, ROW - 6))
        if before:
            screen.blit(small.render(f"+{before}分", True, (150, 150, 160)), (x0 + 14, y + 6))
        text = f"{row + 1}. {clock(start)}〜{clock(end)}  {name}（{place}・{kind}）"
        screen.blit(small.render(text, True, (230, 230, 235)), (x0 + 72, y + 6))
    info = f"切り替え合計 {result['change']}分 ・ 終わる時刻 {clock(result['end'])}"
    screen.blit(big.render(info, True, color), (x0, HEIGHT - 70))


def draw(screen, fonts, tasks, result):
    """地図・予定表・結果の文を描く。"""
    big, small = fonts
    screen.fill((24, 24, 30))
    color = (255, 184, 0) if result["name"] == "貪欲法" else (118, 185, 0)
    draw_map(screen, fonts, tasks, result, color)
    draw_schedule(screen, fonts, tasks, result, color)
    screen.blit(big.render(TITLE, True, (230, 230, 235)), (12, 6))
    head = f"{result['name']}（計算 {result['sec'] * 1000:.1f}ミリ秒・タスク {len(tasks)}個）"
    screen.blit(big.render(head, True, color), (12, 36))
    hint = "1/2=貪欲法/bitDP  予定の行をクリック=今日はやらない  R=全部もどす  +○分=移動と頭の切り替え"
    screen.blit(small.render(hint, True, (150, 150, 160)), (12, HEIGHT - 28))
    pygame.display.flip()


def clicked_task(tasks, result, pos):
    """クリックした予定の行のタスクの番号を返す（行の外や0番なら None）。"""
    x, y = pos
    row = (y - TOP) // ROW
    if x < MAP_W or y < TOP or row >= len(result["order"]):
        return None
    t = result["order"][row]
    return None if t == 0 else t


def main():
    check(TASKS)
    tasks, key = list(TASKS), "1"
    for k in ALGORITHMS:                        # 最初のタスクで2つを比べてターミナルに出す
        report(tasks, solve(tasks, k))

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    fonts = (load_font(20), load_font(14))
    result = solve(tasks, key)
    draw(screen, fonts, tasks, result)
    if os.environ.get("AL2_CAPTURE"):           # 授業ページの画像を作るときだけ使う
        pygame.image.save(screen, os.environ["AL2_CAPTURE"])
        return

    while True:
        event = pygame.event.wait()
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            break
        if event.type == pygame.KEYDOWN and event.unicode in ALGORITHMS:
            key = event.unicode
        elif event.type == pygame.KEYDOWN and event.unicode in ("r", "R"):
            tasks = list(TASKS)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            t = clicked_task(tasks, result, event.pos)
            if t is None:
                continue
            tasks = tasks[:t] + tasks[t + 1:]   # 元のリストは変えずに、そのタスクを除いた新しいリストを作る
        else:
            continue
        result = solve(tasks, key)
        report(tasks, result)
        draw(screen, fonts, tasks, result)
    pygame.quit()


main()
