# 第11回 ひな形2: 地点をすべて回って出発点に戻るルートを描く
# 貪欲法（第9回）と bitDP（第10回）を、キー 1 と 2 で切り替えて比べられる。
#
# 使い方（窓の中）
#   左クリック : そこに地点を足す（16か所まで）
#   右クリック : いちばん近い地点を消す（0番の出発点は消えない）
#   1 / 2      : 貪欲法 / bitDP に切り替える
#   Esc        : 終わる
#
# ★ が付いた部分を自分のテーマに書き換えて、作品の出発点にする。
# greedy と bit_dp（アルゴリズムの本体）は書き換えずに読み、展示で「ここで計算している」と指せるようにする。
#   例: 地点を自分の会社の取引先や店舗にする、地点ごとに荷おろしの時間を足す、2つのルートを同時に描く
import math
import os
import time

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")   # pygame のあいさつ文を出さない
import pygame  # noqa: E402

# ★ 窓のいちばん上に出る題名
TITLE = "宅配の配送ルート: 全部回って配送センターに戻る"

# ★ 回る地点 (名前, x, y)。0番が出発して最後に戻る拠点。x は 0〜20、y は 0〜12 くらい（1目もり = 500m のつもり）
SPOTS = [
    ("配送センター", 2, 10),
    ("駅前ビル", 5, 3),
    ("市立図書館", 9, 6),
    ("さくら保育園", 14, 2),
    ("中央公民館", 18, 7),
    ("商店街の薬局", 12, 10),
    ("市役所", 7, 8),
    ("川沿いの工場", 16, 11),
]

UNIT = 40           # 地図の1目もりの大きさ（ピクセル）
MAX_SPOTS = 16      # bitDP の表が大きくなりすぎないように、地点はここまで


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


ALGORITHMS = {"1": ("貪欲法", greedy), "2": ("bitDP", bit_dp)}


def solve(spots, key):
    """key のアルゴリズムで解き、ルート・長さ・かかった時間をまとめて返す。"""
    name, func = ALGORITHMS[key]
    if len(spots) < 2:
        return {"name": name, "route": [0, 0], "length": 0.0, "sec": 0.0}
    begin = time.perf_counter()
    route = func(spots)
    sec = time.perf_counter() - begin
    return {"name": name, "route": route, "length": route_length(spots, route), "sec": sec}


def report(spots, result):
    """ターミナルに結果を出す。"""
    names = " → ".join(spots[i][0] for i in result["route"])
    print(f"{result['name']}: 長さ {result['length']:.1f}（{result['sec']:.4f}秒）")
    print(f"   {names}")


def add_spot(spots, x, y):
    """(x, y) に地点を足した、新しいリストを返す（元のリストは変えない）。"""
    if len(spots) >= MAX_SPOTS:
        print(f"地点は {MAX_SPOTS}か所まで")
        return spots
    names = {spot[0] for spot in spots}
    number = len(spots)
    while f"地点{number}" in names:          # 同じ名前ができないように、空いている番号をさがす
        number += 1
    return spots + [(f"地点{number}", round(x, 1), round(y, 1))]


def remove_nearest(spots, x, y):
    """(x, y) にいちばん近い地点を消した、新しいリストを返す（0番は消さない）。"""
    if len(spots) <= 1:
        return spots
    target = min(range(1, len(spots)), key=lambda i: math.dist(spots[i][1:3], (x, y)))
    return spots[:target] + spots[target + 1:]


# ------------------------------------------------------------
# ここから下は画面を描く部分
# ------------------------------------------------------------
FONT_FILES = ["/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
              "C:/Windows/Fonts/meiryo.ttc", "C:/Windows/Fonts/YuGothM.ttc"]
TOP, WIDTH, HEIGHT = 64, 22 * UNIT, 64 + 14 * UNIT + 34


def load_font(size):
    """日本語が出せるフォントを読む（Mac → Windows の順にさがす）。"""
    for path in FONT_FILES:
        if os.path.exists(path):
            return pygame.font.Font(path, size)
    return pygame.font.SysFont("hiraginosans,meiryo,yugothic,notosanscjkjp", size)


def to_screen(spot):
    """地点の (x, y) を窓の中のピクセルの位置にする。"""
    return (UNIT + spot[1] * UNIT, TOP + UNIT // 2 + spot[2] * UNIT)


def draw(screen, fonts, spots, result):
    """ルートの線・地点・結果の文を描く。"""
    big, small = fonts
    screen.fill((24, 24, 30))
    color = (255, 184, 0) if result["name"] == "貪欲法" else (118, 185, 0)
    points = [to_screen(spots[i]) for i in result["route"]]
    if len(points) >= 2:
        pygame.draw.lines(screen, color, False, points, 4)
    for order, i in enumerate(result["route"][:-1]):
        x, y = to_screen(spots[i])
        pygame.draw.circle(screen, (230, 80, 80) if i == 0 else (90, 150, 230), (x, y), 14)
        screen.blit(small.render(str(order), True, (255, 255, 255)), (x - 5, y - 11))
        label = small.render(spots[i][0], True, (220, 220, 225))
        pygame.draw.rect(screen, (24, 24, 30), (x + 17, y - 11, label.get_width() + 4, label.get_height() + 2))
        screen.blit(label, (x + 19, y - 10))              # 名前の後ろを塗って、線と重なっても読めるようにする
    info = (f"{result['name']}: 長さ {result['length']:.1f}・計算 {result['sec'] * 1000:.1f}ミリ秒"
            f"・地点 {len(spots)}か所")
    screen.blit(big.render(TITLE, True, (230, 230, 235)), (12, 4))
    screen.blit(big.render(info, True, color), (12, 32))
    hint = "左クリック=地点を足す  右クリック=地点を消す  1/2=貪欲法/bitDP  丸の数字=回る順番"
    screen.blit(small.render(hint, True, (150, 150, 160)), (12, HEIGHT - 28))
    pygame.display.flip()


def main():
    spots, key = list(SPOTS), "1"
    if not 2 <= len(spots) <= MAX_SPOTS:
        raise SystemExit(f"SPOTS は 2〜{MAX_SPOTS}か所にしよう（いまは {len(spots)}か所）")
    for k in ALGORITHMS:                        # 最初の地点で2つを比べてターミナルに出す
        report(spots, solve(spots, k))

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    fonts = (load_font(20), load_font(14))
    result = solve(spots, key)
    draw(screen, fonts, spots, result)
    if os.environ.get("AL2_CAPTURE"):           # 授業ページの画像を作るときだけ使う
        pygame.image.save(screen, os.environ["AL2_CAPTURE"])
        return

    while True:
        event = pygame.event.wait()
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            break
        if event.type == pygame.KEYDOWN and event.unicode in ALGORITHMS:
            key = event.unicode
        elif event.type == pygame.MOUSEBUTTONDOWN and TOP <= event.pos[1] < HEIGHT - 34:
            x = (event.pos[0] - UNIT) / UNIT
            y = (event.pos[1] - TOP - UNIT // 2) / UNIT
            if event.button == 1:
                spots = add_spot(spots, x, y)
            elif event.button == 3:
                spots = remove_nearest(spots, x, y)
            else:
                continue                        # ホイールなどは何もしない
        else:
            continue
        result = solve(spots, key)
        report(spots, result)
        draw(screen, fonts, spots, result)
    pygame.quit()


main()
