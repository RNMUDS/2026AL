# 第11回 ひな形1: マス目の地図で、クリックした所までの最短の道を描く
# 幅優先探索（第2回）とダイクストラ法（第5〜7回）を、キー 1 と 2 で切り替えて比べられる。
#
# 使い方（窓の中）
#   左クリック : 行き先を決める（そこまでの道を描く）
#   右クリック : 壁を置く / 消す
#   1 / 2      : 幅優先探索 / ダイクストラ法 に切り替える
#   Esc        : 終わる
#
# ★ が付いた部分を自分のテーマに書き換えて、作品の出発点にする。
# bfs と dijkstra（アルゴリズムの本体）は書き換えずに読み、展示で「ここで計算している」と指せるようにする。
#   例: 地図を自分の職場や店の間取りにする、記号と時間を増やす、ロボットが最短の道で動くようにする
import heapq
import os
from collections import deque

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")   # pygame のあいさつ文を出さない
import pygame  # noqa: E402

# ★ 窓のいちばん上に出る題名
TITLE = "倉庫の搬送ロボット: 最短の道をさがす"

# ★ 倉庫の地図。1文字が1マス。S = ロボットの待機場所、G = 最初の行き先（荷物の棚）
#   . = 通路、~ = 混雑エリア（人が作業中）、^ = 荷おろし場（台車が多い）、# = 棚（通れない）
#   通るのにかかる時間は下の COST で決める
MAP = [
    "S....~~~......",
    ".##..~~~.###..",
    ".#...^^^...#..",
    ".#.###^#####..",
    "...#.......~~.",
    ".###.####..~~.",
    ".....#..#....G",
]

# ★ 記号ごとに、そのマスに入るのにかかる時間（秒）。None は通れない
COST = {".": 1, "~": 3, "^": 5, "S": 1, "G": 1, "#": None}

# ★ 記号ごとの色 (赤, 緑, 青)
COLOR = {".": (52, 56, 70), "~": (40, 90, 150), "^": (120, 90, 50),
         "S": (52, 56, 70), "G": (52, 56, 70), "#": (18, 18, 22)}

CELL = 48           # 1マスの大きさ（ピクセル）
STEPS = [(1, 0), (-1, 0), (0, 1), (0, -1)]   # 右・左・下・上 に1マス動く


def find(grid, mark):
    """grid の中で mark の文字がある (行, 列) を返す。"""
    for r, row in enumerate(grid):
        if mark in row:
            return (r, row.index(mark))
    raise SystemExit(f"MAP に {mark} がない。スタート S と行き先 G を1つずつ書こう")


def neighbors(grid, pos):
    """pos から上下左右に動ける (行, 列) を順に返す。壁と地図の外は飛ばす。"""
    r, c = pos
    for dr, dc in STEPS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and COST[grid[nr][nc]] is not None:
            yield (nr, nc)


def bfs(grid, start, goal):
    """幅優先探索（第2回）: マスの数がいちばん少ない道。(道, 調べたマスの数) を返す。"""
    came_from = {start: None}
    queue = deque([start])
    done = set()                        # キューから取り出して調べたマス（ダイクストラ法と同じ数え方）
    while queue:
        pos = queue.popleft()
        done.add(pos)
        if pos == goal:
            break
        for nxt in neighbors(grid, pos):
            if nxt not in came_from:
                came_from[nxt] = pos
                queue.append(nxt)
    return path_to(came_from, goal), len(done)


def dijkstra(grid, start, goal):
    """ダイクストラ法（第6回）: かかる時間の合計がいちばん少ない道。(道, 調べたマスの数) を返す。"""
    came_from = {start: None}
    best = {start: 0}
    heap = [(0, start)]
    done = set()
    while heap:
        time_so_far, pos = heapq.heappop(heap)
        if pos in done:
            continue
        done.add(pos)
        if pos == goal:
            break
        for nxt in neighbors(grid, pos):
            new_time = time_so_far + COST[grid[nxt[0]][nxt[1]]]
            if new_time < best.get(nxt, float("inf")):
                best[nxt] = new_time
                came_from[nxt] = pos
                heapq.heappush(heap, (new_time, nxt))
    return path_to(came_from, goal), len(done)


def path_to(came_from, goal):
    """came_from（どこから来たかのメモ）を goal から逆にたどって、道のリストにする。"""
    if goal not in came_from:
        return []                       # たどり着けない
    path = [goal]
    while came_from[path[-1]] is not None:
        path.append(came_from[path[-1]])
    return path[::-1]


def total_time(grid, path):
    """道を通るのにかかる時間の合計（スタートのマスは数えない）。"""
    return sum(COST[grid[r][c]] for r, c in path[1:])


ALGORITHMS = {"1": ("幅優先探索", bfs), "2": ("ダイクストラ法", dijkstra)}


def solve(grid, start, goal, key):
    """key のアルゴリズムで解き、画面と表示に使う値をまとめて返す。"""
    name, func = ALGORITHMS[key]
    path, checked = func(grid, start, goal)
    return {"name": name, "path": path, "checked": checked,
            "steps": len(path) - 1, "time": total_time(grid, path)}


def report(result):
    """ターミナルに1行で結果を出す。"""
    if not result["path"]:
        print(f"{result['name']}: 行き先までたどり着けない")
        return
    print(f"{result['name']}: {result['steps']}マス・{result['time']}秒"
          f"（調べたマス {result['checked']}）")


def toggle_wall(grid, pos, start):
    """pos のマスを 壁 ⇔ 道 に切り替えた、新しい地図を返す（元の地図は変えない）。
    壁を消したマスは、元が混雑エリアや荷おろし場でも通路 "." になる。"""
    r, c = pos
    if pos == start:
        return grid
    new_mark = "." if grid[r][c] == "#" else "#"
    row = grid[r][:c] + new_mark + grid[r][c + 1:]
    return grid[:r] + [row] + grid[r + 1:]


# ------------------------------------------------------------
# ここから下は画面を描く部分
# ------------------------------------------------------------
FONT_FILES = ["/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
              "C:/Windows/Fonts/meiryo.ttc", "C:/Windows/Fonts/YuGothM.ttc"]


def load_font(size):
    """日本語が出せるフォントを読む（Mac → Windows の順にさがす）。"""
    for path in FONT_FILES:
        if os.path.exists(path):
            return pygame.font.Font(path, size)
    return pygame.font.SysFont("hiraginosans,meiryo,yugothic,notosanscjkjp", size)


def draw(screen, font, grid, start, goal, result):
    """地図・道・スタートと行き先・結果の文を描く。"""
    screen.fill((24, 24, 30))
    top = 60
    for r, row in enumerate(grid):
        for c, mark in enumerate(row):
            rect = (c * CELL, top + r * CELL, CELL - 2, CELL - 2)
            pygame.draw.rect(screen, COLOR.get(mark, (52, 56, 70)), rect)
    color = (118, 185, 0) if result["name"] == "幅優先探索" else (255, 184, 0)
    for r, c in result["path"]:
        center = (c * CELL + CELL // 2 - 1, top + r * CELL + CELL // 2 - 1)
        pygame.draw.circle(screen, color, center, CELL // 5)
    for (r, c), text in ((start, "S"), (goal, "G")):
        label = font.render(text, True, (255, 255, 255))
        screen.blit(label, (c * CELL + 14, top + r * CELL + 8))
    if result["path"]:
        info = f"{result['name']}: {result['steps']}マス・{result['time']}秒・調べたマス {result['checked']}"
    else:
        info = f"{result['name']}: 行き先までたどり着けない"
    screen.blit(font.render(TITLE, True, (230, 230, 235)), (12, 4))
    screen.blit(font.render(info, True, color), (12, 30))
    legend = "  ".join(f"{m}={t}秒" for m, t in COST.items() if t is not None and m not in "SG")
    hint = f"左クリック=行き先  右クリック=壁  1/2=切り替え   {legend}"
    screen.blit(font.render(hint, True, (150, 150, 160)), (12, top + len(grid) * CELL + 6))
    pygame.display.flip()


def check_map(grid):
    """書きまちがいを先に見つける（見つけたら、直し方を表示して止まる）。"""
    for r, row in enumerate(grid):
        if len(row) != len(grid[0]):
            raise SystemExit(f"MAP の {r}行目の長さが ほかの行とちがう。どの行も同じ文字数にそろえよう")
        for mark in row:
            if mark not in COST:
                raise SystemExit(f"MAP の記号 {mark} が COST にない。COST に \"{mark}\": 時間, を足そう")


def main():
    grid = list(MAP)
    check_map(grid)
    start, goal, key = find(grid, "S"), find(grid, "G"), "1"
    for k in ALGORITHMS:                        # 最初の行き先で2つを比べてターミナルに出す
        report(solve(grid, start, goal, k))

    pygame.init()
    screen = pygame.display.set_mode((len(grid[0]) * CELL, 60 + len(grid) * CELL + 34))
    pygame.display.set_caption(TITLE)
    font = load_font(18)
    result = solve(grid, start, goal, key)
    draw(screen, font, grid, start, goal, result)
    if os.environ.get("AL2_CAPTURE"):           # 授業ページの画像を作るときだけ使う
        pygame.image.save(screen, os.environ["AL2_CAPTURE"])
        return

    while True:
        event = pygame.event.wait()
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            break
        if event.type == pygame.KEYDOWN and event.unicode in ALGORITHMS:
            key = event.unicode
        elif event.type == pygame.MOUSEBUTTONDOWN and 60 <= event.pos[1] < 60 + len(grid) * CELL:
            pos = ((event.pos[1] - 60) // CELL, event.pos[0] // CELL)
            if event.button == 1 and COST[grid[pos[0]][pos[1]]] is not None:
                goal = pos
            elif event.button == 3:
                grid = toggle_wall(grid, pos, start)
            else:
                continue                        # 壁の上の左クリック・ホイールなどは何もしない
        else:
            continue
        result = solve(grid, start, goal, key)
        report(result)
        draw(screen, font, grid, start, goal, result)
    pygame.quit()


main()
