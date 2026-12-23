# 第14回 例1: 展示で「知らない人が自由に触っても止まらない」ように仕上げた配送ルート
# 第11回のひな形2（宅配の配送ルート）に、展示のための4つを足したもの。
#   ① はじめの画面: 作品名と遊び方を出しておき、クリックかキーで始まる
#   ② 変な操作への返事: できない操作をされたら、止まらずに理由を画面に出す
#   ③ 最初に戻す  : R キー、または だれも触らないまま IDLE_SECONDS 秒たつと、はじめの画面に戻る
#   ④ 説明パネル  : E キーで「どの関数が、何を受け取り、何を返したか」とコードの行番号を出す
#
# 使い方（画面の中）
#   左クリック : 地点を足す      右クリック : いちばん近い地点を消す
#   E          : 説明パネルを出す / しまう
#   R          : 最初に戻す      Esc        : 終わる
#
# ★ が付いた部分を自分の作品に合わせて書き換える。
import math
import os

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")   # pygame のあいさつ文を出さない
import pygame  # noqa: E402

# ★ 作品名と、はじめの画面に出す文（1行目 = 何をする作品か、2行目から = 遊び方）
TITLE = "宅配の配送ルート: どの順番で回ると近い？"
GUIDE = [
    "全部の届け先を回って配送センターに戻る、近い順番をさがします",
    "左クリックで届け先を足す・右クリックで消す",
    "オレンジ = 貪欲法（近い所から順に）  緑 = bitDP（いちばん短い）",
]

# ★ 回る地点 (名前, x, y)。0番が出発して最後に戻る拠点。x は 0〜20、y は 0〜12
SPOTS = [
    ("配送センター", 2, 10), ("駅前ビル", 5, 3), ("市立図書館", 9, 6), ("さくら保育園", 14, 2),
    ("中央公民館", 18, 7), ("商店街の薬局", 12, 10), ("市役所", 7, 8), ("川沿いの工場", 16, 11),
]

# ★ 展示のための決まり
IDLE_SECONDS = 40    # だれも触らないまま、この秒数がたったら はじめの画面に戻る
MAX_SPOTS = 12       # 2か所増えるごとに bitDP の計算はおよそ5倍。おそいPCでも待たせない数で止める
MIN_SPOTS = 3        # これより少ないと、回る順番を選ぶ意味がなくなる
TOO_CLOSE = 0.8      # ほかの地点とこれより近い所には足せない（文字が重なって読めないため）


# ------------------------------------------------------------
# アルゴリズム（第11回のひな形2と同じ。展示ではここを指して説明する）
# ------------------------------------------------------------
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


# ------------------------------------------------------------
# 触られたときの動き。add_spot と remove_spot は (新しい地点のリスト, 画面に出す返事) を返す
# ------------------------------------------------------------
def add_spot(spots, x, y):
    """(x, y) に地点を足す。足せないときは、地点を変えずに理由を返す。"""
    if not (0 <= x <= 20 and 0 <= y <= 12):
        return spots, "地図の外です。地図の中をクリックしてください"
    if len(spots) >= MAX_SPOTS:
        return spots, f"届け先は{MAX_SPOTS}か所までです。右クリックで消すと、また足せます"
    if any(math.dist(s[1:3], (x, y)) < TOO_CLOSE for s in spots):
        return spots, "ほかの地点に近すぎます。少しはなれた所をクリックしてください"
    return spots + [("新しい届け先", x, y)], "届け先を足しました"


def remove_spot(spots, x, y):
    """(x, y) にいちばん近い地点を消す。0番（出発点）は消さない。"""
    if not (0 <= x <= 20 and 0 <= y <= 12):
        return spots, "地図の外です。消したい地点の近くを右クリックしてください"
    if len(spots) <= MIN_SPOTS:
        return spots, f"これ以上は消せません（最低{MIN_SPOTS}か所）"
    near = min(range(1, len(spots)), key=lambda i: math.dist(spots[i][1:3], (x, y)))
    return spots[:near] + spots[near + 1:], f"「{spots[near][0]}」を消しました"


def solve(spots):
    """同じ地点を2つのやり方で解き、(名前, 関数, ルート, 長さ) を2つ並べて返す。"""
    results = []
    for name, func in (("貪欲法", greedy), ("bitDP", bit_dp)):
        route = func(spots)
        results.append((name, func, route, route_length(spots, route)))
    return results


def line_of(func):
    """その関数が、このファイルの何行目から始まるか。説明のときにすぐ開けるようにする。"""
    return func.__code__.co_firstlineno


def first_state():
    """はじめの画面の状態。R キーと、だれも触らないときは、必ずここに戻る。"""
    return {"scene": "title", "spots": list(SPOTS), "explain": False, "message": ""}


def rehearsal():
    """展示の前の点検: 困る操作をわざとして、返事をターミナルに出す（画面は使わない）。"""
    print("説明で指す関数:")
    for name, func, _route, length in solve(SPOTS):
        print(f"  {name:<5} {func.__name__} … {line_of(func)}行目から（最初の地図では {length:.1f}）")
    full = [(f"地点{i}", i, 6) for i in range(MAX_SPOTS)]
    tests = [("地図の外をクリック", add_spot(SPOTS, 25, 6)),
             ("同じ所をもう一度クリック", add_spot(SPOTS, 5, 3)),
             (f"{MAX_SPOTS}か所あるのに足す", add_spot(full, 10, 1)),
             (f"{MIN_SPOTS}か所しかないのに消す", remove_spot(SPOTS[:MIN_SPOTS], 5, 3))]
    print("困る操作への返事:")
    for what, (_spots, message) in tests:
        print(f"  {what} → {message}")


# ------------------------------------------------------------
# ここから下は画面を描く部分
# ------------------------------------------------------------
FONT_FILES = ["/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
              "C:/Windows/Fonts/meiryo.ttc", "C:/Windows/Fonts/YuGothM.ttc"]
UNIT, LEFT, TOP = 34, 30, 90                  # 地図の1目もりの大きさ・左の余白・上の余白（ピクセル）
MAP_W, MAP_H = 20 * UNIT, 12 * UNIT
PANEL_X = LEFT + MAP_W + 40
WIDTH, HEIGHT = PANEL_X + 310, TOP + MAP_H + 100
TEXT, DIM, BACK = (230, 230, 235), (150, 150, 160), (24, 24, 30)
COLORS = {"貪欲法": (255, 184, 0), "bitDP": (118, 185, 0)}


def load_font(size):
    """日本語が出せるフォントを読む（Mac → Windows の順にさがす）。"""
    for path in FONT_FILES:
        if os.path.exists(path):
            return pygame.font.Font(path, size)
    return pygame.font.SysFont("hiraginosans,meiryo,yugothic,notosanscjkjp", size)


def write(screen, font, text, x, y, color=TEXT):
    screen.blit(font.render(text, True, color), (x, y))


def to_screen(spot, shift=0):
    """地点の (x, y) を画面のピクセルに直す。shift は2本の線が重ならないようにずらす分。"""
    return (LEFT + spot[1] * UNIT + shift, TOP + spot[2] * UNIT + shift)


def draw_title(screen, fonts):
    """① はじめの画面。作った人がいなくても、何の作品で、どう触ればよいか分かるようにする。"""
    big, normal, _small = fonts
    write(screen, big, TITLE, 80, 150)
    for i, line in enumerate(GUIDE):
        write(screen, normal, line, 80, 230 + i * 40, TEXT if i == 0 else DIM)
    write(screen, big, "クリックすると始まります", 80, 400, COLORS["bitDP"])


def draw_map(screen, small, spots, results):
    """地図と、2つのやり方のルートを重ねて描く。"""
    pygame.draw.rect(screen, (34, 37, 48), (LEFT - 14, TOP - 14, MAP_W + 28, MAP_H + 28), border_radius=8)
    for (name, _func, route, _length), shift in zip(results, (-3, 3)):
        pygame.draw.lines(screen, COLORS[name], False, [to_screen(spots[i], shift) for i in route], 4)
    for i, spot in enumerate(spots):
        x, y = to_screen(spot)
        pygame.draw.circle(screen, (225, 85, 85) if i == 0 else (90, 150, 220), (x, y), 9)
        label = small.render(f"{i} {spot[0]}", True, TEXT)    # 番号は、説明パネルの「回る順番」と同じ
        screen.blit(label, (min(x + 12, LEFT + MAP_W + 10 - label.get_width()), y - 22))


def draw_panel(screen, fonts, spots, results, explain):
    """右側に比べた結果を出す。explain なら④ 説明パネルも出す。"""
    _big, normal, small = fonts
    write(screen, normal, f"{len(spots)}か所を回る長さ", PANEL_X, TOP - 10)
    for i, (name, _func, _route, length) in enumerate(results):
        write(screen, normal, f"{name}  {length:.1f}", PANEL_X, TOP + 26 + i * 32, COLORS[name])
    gap = results[0][3] - results[1][3]
    write(screen, normal, f"→ bitDP が {gap:.1f} 短い" if gap > 0.05 else "→ 今回は同じ長さ", PANEL_X, TOP + 96)
    if not explain:
        write(screen, small, "E キー: どうやって計算している？", PANEL_X, TOP + 150, DIM)
        return
    y = TOP + 150
    for name, func, route, _length in results:
        write(screen, normal, f"{func.__name__}（{line_of(func)}行目から）", PANEL_X, y, COLORS[name])
        write(screen, small, f"入るもの: 地点 {len(spots)}か所のリスト", PANEL_X, y + 30)
        write(screen, small, "出るもの: 回る順番の番号", PANEL_X, y + 52)
        numbers = [str(i) for i in route]
        write(screen, small, "  " + " ".join(numbers[:9]), PANEL_X, y + 74, DIM)
        write(screen, small, "  " + " ".join(numbers[9:]), PANEL_X, y + 94, DIM)
        y += 134


def draw(screen, fonts, state, results):
    screen.fill(BACK)
    if state["scene"] == "title":
        draw_title(screen, fonts)
    else:
        write(screen, fonts[0], TITLE, LEFT - 14, 20)
        draw_map(screen, fonts[2], state["spots"], results)
        draw_panel(screen, fonts, state["spots"], results, state["explain"])
        write(screen, fonts[1], state["message"], LEFT - 14, HEIGHT - 72, (255, 210, 120))
        write(screen, fonts[2], "左クリック=足す  右クリック=消す  E=説明  R=最初に戻す  Esc=終わる",
              LEFT - 14, HEIGHT - 34, DIM)
    pygame.display.flip()


def next_state(state, event):
    """1つの操作を受けて、新しい状態を返す（元の state は変えない）。関係のない操作なら state をそのまま返す。"""
    if event.type not in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
        return state
    if state["scene"] == "title":
        return {**state, "scene": "play", "message": "地図をクリックして、届け先を足してみよう"}
    if event.type == pygame.KEYDOWN:
        if event.key == pygame.K_r:
            return first_state()
        if event.key == pygame.K_e:
            return {**state, "explain": not state["explain"]}
        return state
    if event.button not in (1, 3):              # ホイールなどは何もしない
        return state
    x, y = (event.pos[0] - LEFT) / UNIT, (event.pos[1] - TOP) / UNIT
    change = add_spot if event.button == 1 else remove_spot
    spots, message = change(state["spots"], x, y)
    return {**state, "spots": spots, "message": message}


def main():
    rehearsal()
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    pygame.key.stop_text_input()                # 日本語入力がオンでも、E と R のキーが効くようにする
    fonts = (load_font(26), load_font(18), load_font(14))
    state = first_state()
    results = solve(state["spots"])
    if os.environ.get("AL2_CAPTURE"):           # 授業ページの画像を作るときだけ使う
        shown = {**state, "scene": "play", "explain": True, "message": add_spot(SPOTS, 5, 3)[1]}
        draw(screen, fonts, shown, results)
        pygame.image.save(screen, os.environ["AL2_CAPTURE"])
        return

    draw(screen, fonts, state, results)
    while True:
        event = pygame.event.wait(IDLE_SECONDS * 1000)      # 操作を待つ。時間切れなら NOEVENT が返る
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            break
        new = first_state() if event.type == pygame.NOEVENT else next_state(state, event)   # ③ 時間切れなら最初に戻す
        if new["spots"] != state["spots"]:
            results = solve(new["spots"])                   # 地点が変わったときだけ計算し直す
        state = new
        draw(screen, fonts, state, results)
    pygame.quit()


main()
