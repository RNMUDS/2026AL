# 第13回 例3: タスク管理で、貪欲法と bitDP の1日の予定を「上下に並べて」比べ、頭の切り替えの分を変えながら何度も比べる
# 第12回の例1（今日のタスク）と同じデータ・同じ関数を使い、比べるための2つを足したもの。
#   ① 2つの予定を、時刻の目もりをそろえた横長の帯にして上下に並べる（終わる時刻の差が、帯の長さの差として見える）
#   ② 「頭の切り替え」にかかる分を 0分 → 3分 → … と変えながら2つを測り、差（分）を棒グラフにする
# 分かること: 差は切り替えの分しだいで変わる。0分では同じ順番になり、中くらいで差がいちばん大きく、
#   重すぎると貪欲法も「同じ種類を続ける」ようになるので差が小さくなる（測ってみないと分からない）。
#
# 使い方（画面の中）
#   ← / →  : 頭の切り替えの分を 1分ずつ減らす / 増やす（上の2本の帯が変わる）
#   Esc    : 終わる
#
# ★ が付いた部分を自分の仕事に書き換える。greedy と bit_dp は第12回の例1と同じ（切り替えの分を引数で渡すようにしただけ）。
import math
import os

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")   # pygame のあいさつ文を出さない
import pygame  # noqa: E402

# ★ 画面のいちばん上に出る題名
TITLE = "今日のタスク: 2つのやり方の1日を並べて比べる"

# ★ 1日が始まる時刻（9時0分を「分」で書く）
START_CLOCK = 9 * 60

# ★ 会社の中の場所 (x, y)。1目もり = 歩いて1分
PLACES = {
    "自席": (0, 0),
    "コピー機": (2, 2),
    "会議室": (9, 0),
    "経理部": (1, 7),
    "倉庫": (10, 8),
}

# ★ 最初に画面に出す「頭の切り替え」の分と、グラフで比べる切り替えの分の並び
SWITCH_MINUTES = 6
SWITCH_RANGE = range(0, 16, 3)        # 0, 3, 6, 9, 12, 15 分

# ★ 今日のタスク (名前, 場所, 仕事の種類, 作業にかかる分)。0番が最初にやること（始業）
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


def change_time(a, b, switch):
    """タスク a を終えてからタスク b を始めるまでの時間（分）= 歩く分 + 頭の切り替えの分（switch）。"""
    (ax, ay), (bx, by) = PLACES[a[1]], PLACES[b[1]]
    walk = abs(ax - bx) + abs(ay - by)
    return walk + (0 if a[2] == b[2] else switch)


def total_change(tasks, order, switch):
    """order（タスクの番号の並び）の、移動と切り替えの時間の合計（分）。"""
    return sum(change_time(tasks[order[i]], tasks[order[i + 1]], switch) for i in range(len(order) - 1))


def greedy(tasks, switch):
    """貪欲法（第9回）: いま終えたタスクから、いちばん早く始められる残りのタスクへ進む。"""
    order = [0]
    left = set(range(1, len(tasks)))
    while left:
        here = tasks[order[-1]]
        nearest = min(left, key=lambda j: change_time(here, tasks[j], switch))
        order.append(nearest)
        left.remove(nearest)
    return order


def bit_dp(tasks, switch):
    """bitDP（第10回）: 終えたタスクの集合と、最後に終えたタスクごとに、いちばん短い合計だけを表に残す。"""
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
                new = table[done][here] + change_time(tasks[here], tasks[nxt], switch)
                after = done | (1 << nxt)
                if new < table[after][nxt]:
                    table[after][nxt] = new
                    came_from[after][nxt] = here
    last = min(range(n), key=lambda j: table[full][j])
    order, here = [], last
    while here != -1:                         # came_from を最後のタスクから逆にたどる
        order.append(here)
        before = came_from[full][here]
        full = full & ~(1 << here)
        here = before
    return order[::-1]


def measure(func, name, tasks, switch):
    """1つのやり方で順番を決め、移動と切り替えの合計と終わる時刻をまとめる。どちらのやり方もこの関数で測る。"""
    order = func(tasks, switch)
    change = total_change(tasks, order, switch)
    work = sum(task[3] for task in tasks)
    return {"name": name, "order": order, "change": change, "end": START_CLOCK + work + change}


def compare(tasks, switch):
    """同じタスク・同じ切り替えの分で、2つのやり方を測って (貪欲法, bitDP) で返す。"""
    return measure(greedy, "貪欲法", tasks, switch), measure(bit_dp, "bitDP", tasks, switch)


def compare_switches(tasks):
    """切り替えの分を SWITCH_RANGE のように変えながら比べ、(切り替えの分, 貪欲法, bitDP) を並べて返す。"""
    rows = []
    for switch in SWITCH_RANGE:
        g, d = compare(tasks, switch)
        rows.append((switch, g["change"], d["change"]))
    return rows


def clock(minutes):
    """540 → '9:00' のように、分を時刻の文字にする。"""
    return f"{minutes // 60}:{minutes % 60:02d}"


def report(rows):
    """ターミナルに、切り替えの分ごとの比べた表を出す。"""
    print("頭の切り替え | 貪欲法の移動と切り替え | bitDP の移動と切り替え | 差")
    for switch, g, d in rows:
        print(f"{switch:>6}分 | {g:>10}分 | {d:>10}分 | {g - d:>3}分")


# ------------------------------------------------------------
# ここから下は画面を描く部分
# ------------------------------------------------------------
FONT_FILES = ["/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
              "C:/Windows/Fonts/meiryo.ttc", "C:/Windows/Fonts/YuGothM.ttc"]
WIDTH, HEIGHT = 1060, 640
BAND_X, BAND_W, BAND_H = 110, 900, 46       # 帯の左の端・幅・高さ（ピクセル）
TEXT, DIM, GAP_COLOR = (230, 230, 235), (150, 150, 160), (70, 70, 80)
KIND_COLORS = [(90, 150, 230), (255, 184, 0), (118, 185, 0), (230, 110, 110),
               (180, 130, 230), (80, 200, 200), (220, 160, 110), (160, 160, 170)]


def load_font(size):
    """日本語が出せるフォントを読む（Mac → Windows の順にさがす）。"""
    for path in FONT_FILES:
        if os.path.exists(path):
            return pygame.font.Font(path, size)
    return pygame.font.SysFont("hiraginosans,meiryo,yugothic,notosanscjkjp", size)


def kind_color(kind):
    """仕事の種類ごとの色（TASKS に出てきた順に決める）。"""
    kinds = list(dict.fromkeys(task[2] for task in TASKS))
    return KIND_COLORS[kinds.index(kind) % len(KIND_COLORS)]


def draw_band(screen, fonts, y, result, switch, scale):
    """1日の予定を横長の帯で描く。色の部分が作業（数字は何番目か）、灰色の部分が移動と切り替え。"""
    big, small = fonts
    screen.blit(big.render(result["name"], True, TEXT), (12, y + 10))
    x = BAND_X
    for i, t in enumerate(result["order"]):
        if i:
            gap = change_time(TASKS[result["order"][i - 1]], TASKS[t], switch) * scale
            pygame.draw.rect(screen, GAP_COLOR, (x, y + 12, gap, BAND_H - 24))
            x += gap
        w = TASKS[t][3] * scale
        pygame.draw.rect(screen, kind_color(TASKS[t][2]), (x, y, w - 1, BAND_H))
        num = small.render(str(i + 1), True, (20, 20, 24))
        screen.blit(num, (x + w / 2 - num.get_width() / 2, y + 13))
        x += w
    end = f"{clock(result['end'])} 終わり（移動と切り替え {result['change']}分）"
    screen.blit(small.render(end, True, TEXT), (BAND_X, y + BAND_H + 4))


def draw_chart(screen, fonts, rows, switch):
    """下の棒グラフ: 切り替えの分ごとの「貪欲法 − bitDP」（bitDP で何分早く終わるか）。"""
    big, small = fonts
    top_y, h_max = 370, 140
    screen.blit(big.render("頭の切り替えの分を変えると、bitDP で何分早く終わるか", True, TEXT), (12, top_y - 70))
    top = max(g - d for _s, g, d in rows) or 1
    base = top_y + h_max
    w = 90
    for i, (s, g, d) in enumerate(rows):
        x = BAND_X + i * (w + 40)
        h = (g - d) / top * h_max
        color = (118, 185, 0) if s == switch else (90, 120, 60)    # いま帯に出している分を明るくする
        pygame.draw.rect(screen, color, (x, base - h, w, h))
        value = small.render(f"{g - d}分", True, TEXT)
        screen.blit(value, (x + w / 2 - value.get_width() / 2, base - h - 22))
        label = small.render(f"切り替え {s}分", True, DIM)
        screen.blit(label, (x + w / 2 - label.get_width() / 2, base + 6))
    pygame.draw.line(screen, DIM, (BAND_X - 10, base), (WIDTH - 20, base), 2)


def draw_legend(screen, small, y):
    """色の意味（仕事の種類）と、灰色の意味を1行で描く。"""
    x = 12
    for kind in dict.fromkeys(task[2] for task in TASKS):
        pygame.draw.rect(screen, kind_color(kind), (x, y + 4, 14, 14))
        label = small.render(kind, True, TEXT)
        screen.blit(label, (x + 18, y))
        x += label.get_width() + 34
    pygame.draw.rect(screen, GAP_COLOR, (x, y + 7, 22, 8))
    screen.blit(small.render("移動と頭の切り替え", True, TEXT), (x + 28, y))


def draw(screen, fonts, rows, switch):
    """題名・2本の帯・棒グラフ・操作の説明を描く。"""
    big, small = fonts
    screen.fill((24, 24, 30))
    screen.blit(big.render(f"{TITLE}（頭の切り替え {switch}分）", True, TEXT), (12, 8))
    g, d = compare(TASKS, switch)
    longest = max(g["end"], d["end"]) - START_CLOCK
    scale = BAND_W / longest                       # 2本の帯の時刻の目もりをそろえる
    for k in range(0, longest + 1, 60):            # 1時間ごとの目もり
        x = BAND_X + k * scale
        pygame.draw.line(screen, (50, 50, 58), (x, 60), (x, 250))
        screen.blit(small.render(clock(START_CLOCK + k), True, DIM), (x - 14, 42))
    draw_band(screen, fonts, 70, g, switch, scale)
    draw_band(screen, fonts, 170, d, switch, scale)
    draw_chart(screen, fonts, rows, switch)
    note = f"頭の切り替え {switch}分では、bitDP のほうが {g['end'] - d['end']}分 早く終わる（帯の数字 = 何番目のタスクか）"
    screen.blit(small.render(note, True, TEXT), (12, HEIGHT - 84))
    draw_legend(screen, small, HEIGHT - 58)
    screen.blit(small.render("←/→ = 頭の切り替えの分を変える   Esc = 終わる", True, DIM), (12, HEIGHT - 30))
    pygame.display.flip()


def main():
    rows = compare_switches(TASKS)
    report(rows)
    switch = SWITCH_MINUTES

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    fonts = (load_font(20), load_font(14))
    draw(screen, fonts, rows, switch)
    if os.environ.get("AL2_CAPTURE"):           # 授業ページの画像を作るときだけ使う
        pygame.image.save(screen, os.environ["AL2_CAPTURE"])
        return

    while True:
        event = pygame.event.wait()
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            break
        if event.type == pygame.KEYDOWN and event.key == pygame.K_RIGHT:
            switch = min(switch + 1, 30)
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_LEFT:
            switch = max(switch - 1, 0)
        else:
            continue
        draw(screen, fonts, rows, switch)
    pygame.quit()


main()
