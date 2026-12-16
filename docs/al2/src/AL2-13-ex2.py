# 第13回 例2: 地点の数を増やしながら、貪欲法と bitDP を何度も比べ、グラフにする
# 第11回のひな形2（宅配の配送ルート）の greedy と bit_dp をそのまま使い、「場面を変えて比べる」部分を足したもの。
#   ・地点の数を 4か所 → 5か所 → … と増やし、それぞれ TRIALS 通りの地図を作って2つのやり方で解く
#   ・「貪欲法のルートは最短（bitDP）より何%長いか」と「計算時間」を、地点の数ごとに表とグラフにする
# 分かること: 貪欲法はいつもすぐ終わるが、少し遠回りになる。bitDP はいつも最短だが、地点が1つ増えるごとに計算が約2倍になる。
#
# 使い方: 実行するとターミナルに表が出て、グラフの画面が開く（Esc で終わる）。
#   地点が多いほど bitDP に時間がかかるので、表が出るまで数秒待つ。
#
# ★ が付いた部分を変えると、比べる場面が変わる。
import math
import os
import random
import time

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")   # pygame のあいさつ文を出さない
import pygame  # noqa: E402

# ★ 画面のいちばん上に出る題名
TITLE = "配送ルート: 地点を増やすと、2つのやり方はどう変わる？"

# ★ 比べる地点の数（4か所から13か所まで）。14以上にすると bitDP の計算がとても長くなる
SIZES = range(4, 14)

# ★ 地点の数ごとに、何通りの地図で比べるか（多いほど平均が安定するが、時間がかかる）
TRIALS = 5

# ★ 地図の広さ（x は 0〜20、y は 0〜12。1目もり = 500m のつもり）と、乱数のたね（同じなら毎回同じ地図になる）
AREA_W, AREA_H, SEED = 20, 12, 13


def distance(a, b):
    """2つの地点の間のまっすぐな距離。地点は (名前, x, y) なので、[1:3] が (x, y)。"""
    return math.dist(a[1:3], b[1:3])


def route_length(spots, route):
    """route（地点の番号の並び。最後は0番に戻る）の長さの合計。"""
    return sum(distance(spots[route[i]], spots[route[i + 1]]) for i in range(len(route) - 1))


def greedy(spots):
    """貪欲法（第9回）: いまいる地点からいちばん近い、まだ行っていない地点へ進む。"""
    route = [0]
    left = set(range(1, len(spots)))
    while left:
        here = spots[route[-1]]
        nearest = min(left, key=lambda j: distance(here, spots[j]))
        route.append(nearest)
        left.remove(nearest)
    return route + [0]


def bit_dp(spots):
    """bitDP（第10回）: 回った地点の集合といまいる地点ごとに、いちばん短い長さだけを表に残す。"""
    n = len(spots)
    full = (1 << n) - 1
    table = [[math.inf] * n for _ in range(1 << n)]
    came_from = [[-1] * n for _ in range(1 << n)]
    table[1][0] = 0
    for visited in range(1 << n):
        for here in range(n):
            if table[visited][here] == math.inf:
                continue
            for nxt in range(n):
                if visited & (1 << nxt):
                    continue
                new = table[visited][here] + distance(spots[here], spots[nxt])
                after = visited | (1 << nxt)
                if new < table[after][nxt]:
                    table[after][nxt] = new
                    came_from[after][nxt] = here
    last = min(range(n), key=lambda j: table[full][j] + distance(spots[j], spots[0]))
    return trace_back(came_from, full, last) + [0]


def trace_back(came_from, visited, here):
    """came_from を最後の地点から逆にたどって、0番から始まる順番にする。"""
    route = []
    while here != -1:
        route.append(here)
        before = came_from[visited][here]     # here の1つ前にいた地点
        visited = visited & ~(1 << here)      # here のけたを0にして、1つ前の状態に戻る
        here = before
    return route[::-1]


def make_spots(n, rng):
    """n か所の地点をでたらめな位置に作る（0番が配送センター）。rng は乱数を出す道具。"""
    return [(f"地点{i}", rng.uniform(0, AREA_W), rng.uniform(0, AREA_H)) for i in range(n)]


def measure(func, spots):
    """1つのやり方で解き、(ルートの長さ, 計算時間ミリ秒) を返す。どちらのやり方も、同じこの関数で測る。"""
    begin = time.perf_counter()
    route = func(spots)
    ms = (time.perf_counter() - begin) * 1000
    return route_length(spots, route), ms


def compare_sizes():
    """地点の数ごとに TRIALS 通りの地図で2つのやり方を測り、地点の数ごとの平均を1行ずつ返す。"""
    rng = random.Random(SEED)
    rows = []
    for n in SIZES:
        longer, greedy_ms, dp_ms = [], [], []
        for _ in range(TRIALS):
            spots = make_spots(n, rng)              # 2つのやり方には、必ず同じ地図を渡す
            g_len, g_ms = measure(greedy, spots)
            d_len, d_ms = measure(bit_dp, spots)
            longer.append(max(0, (g_len / d_len - 1) * 100))   # 貪欲法が最短より何%長いか（計算の誤差で負にならないよう0以上に）
            greedy_ms.append(g_ms)
            dp_ms.append(d_ms)
        rows.append({"n": n, "longer": sum(longer) / TRIALS, "worst": max(longer),
                     "greedy_ms": sum(greedy_ms) / TRIALS, "dp_ms": sum(dp_ms) / TRIALS})
    return rows


def report(rows):
    """ターミナルに表を出す。"""
    print(f"地点の数ごとに {TRIALS}通りの地図で比べた（数は平均）")
    print("地点 | 貪欲法が最短より長い | いちばん長かった | 貪欲法の計算 | bitDP の計算")
    for r in rows:
        print(f"{r['n']:>3}か所 | {r['longer']:>8.1f}% | {r['worst']:>8.1f}% |"
              f" {r['greedy_ms']:>7.2f}ミリ秒 | {r['dp_ms']:>9.2f}ミリ秒")


# ------------------------------------------------------------
# ここから下は画面を描く部分（2つの棒グラフ）
# ------------------------------------------------------------
FONT_FILES = ["/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
              "C:/Windows/Fonts/meiryo.ttc", "C:/Windows/Fonts/YuGothM.ttc"]
WIDTH, HEIGHT = 1000, 520
CHART_TOP, CHART_H, CHART_W = 122, 290, 440      # グラフの上の端・高さ・幅（ピクセル）
GREEDY_COLOR, DP_COLOR = (255, 184, 0), (118, 185, 0)
TEXT, DIM = (230, 230, 235), (150, 150, 160)


def load_font(size):
    """日本語が出せるフォントを読む（Mac → Windows の順にさがす）。"""
    for path in FONT_FILES:
        if os.path.exists(path):
            return pygame.font.Font(path, size)
    return pygame.font.SysFont("hiraginosans,meiryo,yugothic,notosanscjkjp", size)


def draw_bars(screen, fonts, x0, title, rows, series):
    """1つの棒グラフを描く。series は (値の名前, 色, 棒の上に書く単位) の並び。地点の数ごとに棒を横に並べる。
    棒の高さは「いちばん大きい値」に対する割合で決めるので、小さい値の棒はほとんど見えないこともある。"""
    big, small = fonts
    top = max(max(r[key] for r in rows) for key, _c, _u in series) or 1
    base = CHART_TOP + CHART_H
    group = CHART_W / len(rows)
    bar = (group - 8) / len(series)
    screen.blit(big.render(title, True, TEXT), (x0, CHART_TOP - 46))
    pygame.draw.line(screen, DIM, (x0, base), (x0 + CHART_W, base), 2)
    for i, r in enumerate(rows):
        gx = x0 + i * group + 4
        for j, (key, color, unit) in enumerate(series):
            h = r[key] / top * (CHART_H - 24)
            pygame.draw.rect(screen, color, (gx + j * bar, base - h, bar - 2, h))
        last_key, last_color, last_unit = series[-1]
        value = small.render(f"{r[last_key]:.0f}{last_unit}", True, last_color)     # いちばん右の棒の上に数を書く
        screen.blit(value, (gx + (len(series) - 1) * bar + bar / 2 - value.get_width() / 2,
                            base - r[last_key] / top * (CHART_H - 24) - 20))
        label = small.render(str(r["n"]), True, DIM)
        screen.blit(label, (gx + group / 2 - 4 - label.get_width() / 2, base + 6))
    screen.blit(small.render("地点の数（か所）", True, DIM), (x0 + CHART_W - 120, base + 28))


def draw(screen, fonts, rows):
    """題名・2つのグラフ・分かったことを描く。"""
    big, small = fonts
    screen.fill((24, 24, 30))
    screen.blit(big.render(TITLE, True, TEXT), (20, 10))
    screen.blit(small.render(f"地点の数ごとに {TRIALS}通りの地図で比べた平均", True, DIM), (20, 40))
    draw_bars(screen, fonts, 30, "貪欲法のルートは、最短より何%長いか", rows,
              [("longer", GREEDY_COLOR, "%")])
    draw_bars(screen, fonts, 530, "計算時間（ミリ秒）", rows,
              [("greedy_ms", GREEDY_COLOR, ""), ("dp_ms", DP_COLOR, "")])
    screen.blit(small.render("■ 貪欲法", True, GREEDY_COLOR), (530, CHART_TOP - 18))
    screen.blit(small.render("■ bitDP（いつも最短）", True, DP_COLOR), (620, CHART_TOP - 18))
    last = rows[-1]
    note = (f"{last['n']}か所では、貪欲法は平均 {last['longer']:.1f}% 遠回り。"
            f"bitDP は貪欲法の約 {last['dp_ms'] / max(last['greedy_ms'], 1e-6):,.0f}倍 の計算時間")
    screen.blit(big.render(note, True, TEXT), (20, HEIGHT - 60))
    screen.blit(small.render("Esc=終わる", True, DIM), (20, HEIGHT - 26))
    pygame.display.flip()


def main():
    if min(SIZES) < 2 or max(SIZES) > 14:
        raise SystemExit("SIZES は 2〜14 の範囲にしよう（それより多いと bitDP の計算がとても長くなる）")
    rows = compare_sizes()
    report(rows)

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    draw(screen, (load_font(20), load_font(14)), rows)
    if os.environ.get("AL2_CAPTURE"):           # 授業ページの画像を作るときだけ使う
        pygame.image.save(screen, os.environ["AL2_CAPTURE"])
        return
    while True:
        event = pygame.event.wait()
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            break
    pygame.quit()


main()
