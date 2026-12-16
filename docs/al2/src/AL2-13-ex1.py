# 第13回 例1: 同じ地図・同じ行き先で、幅優先探索とダイクストラ法の道を「左右に並べて」比べる
# 第11回のひな形1（倉庫の搬送ロボット）に、比べるための3つを足したもの。
#   ① 2つの地図を左右に並べ、それぞれの道と「調べたマス」（薄い色）を同時に描く
#   ② 下に比べる表（道のマス数・かかる時間・調べたマス・計算時間）を出し、よいほうに ◎ を付ける
#   ③ キー A で、通れる全部のマスを行き先にして比べ、「何回中何回ダイクストラ法のほうが速い道だったか」を出す
#
# 使い方（画面の中）
#   左クリック : 行き先を決める（どちらの地図をクリックしてもよい）
#   右クリック : 壁を置く / 消す
#   A          : 全部の行き先で比べる（結果は画面の下とターミナルに出る）
#   Esc        : 終わる
#
# ★ が付いた部分を自分のテーマに書き換える。bfs と dijkstra は第11回のひな形1と同じ考え方で、
# 「調べたマスの集まり」も返すようにしただけ（画面に薄く塗るため）。
import heapq
import os
import time
from collections import deque

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")   # pygame のあいさつ文を出さない
import pygame  # noqa: E402

# ★ 画面のいちばん上に出る題名
TITLE = "倉庫の搬送ロボット: 2つのやり方の道を比べる"

# ★ 倉庫の地図。1文字が1マス。S = ロボットの待機場所、G = 最初の行き先（荷物の棚）
#   . = 通路、~ = 混雑エリア（人が作業中）、^ = 荷おろし場（台車が多い）、# = 棚（通れない）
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

# ★ 比べる2つのやり方の名前と色（左の地図・右の地図）
LEFT_NAME, LEFT_COLOR = "幅優先探索", (118, 185, 0)
RIGHT_NAME, RIGHT_COLOR = "ダイクストラ法", (255, 184, 0)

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
    """幅優先探索（第2回）: マスの数がいちばん少ない道。(道, 調べたマスの集まり) を返す。"""
    came_from = {start: None}
    queue = deque([start])
    done = set()
    while queue:
        pos = queue.popleft()
        done.add(pos)
        if pos == goal:
            break
        for nxt in neighbors(grid, pos):
            if nxt not in came_from:
                came_from[nxt] = pos
                queue.append(nxt)
    return path_to(came_from, goal), done


def dijkstra(grid, start, goal):
    """ダイクストラ法（第6回）: かかる時間の合計がいちばん少ない道。(道, 調べたマスの集まり) を返す。"""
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
    return path_to(came_from, goal), done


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


def measure(func, name, grid, start, goal):
    """1つのやり方で解き、比べるための数をまとめて返す。どちらのやり方も、同じこの関数で測る。"""
    begin = time.perf_counter()
    path, done = func(grid, start, goal)
    ms = (time.perf_counter() - begin) * 1000
    return {"name": name, "path": path, "done": done, "steps": len(path) - 1,
            "time": total_time(grid, path), "checked": len(done), "ms": ms}


def compare(grid, start, goal):
    """同じ地図・同じ行き先で、2つのやり方を測って (左, 右) で返す。"""
    return (measure(bfs, LEFT_NAME, grid, start, goal),
            measure(dijkstra, RIGHT_NAME, grid, start, goal))


def compare_all(grid, start):
    """通れる全部のマスを行き先にして比べ、まとめの数を返す（たくさんの場面で比べる）。"""
    goals = [(r, c) for r in range(len(grid)) for c in range(len(grid[0]))
             if COST[grid[r][c]] is not None and (r, c) != start]
    faster = same = extra = 0
    for goal in goals:
        left, right = compare(grid, start, goal)
        if not left["path"]:
            continue                        # たどり着けない行き先は数えない
        if right["time"] < left["time"]:
            faster += 1
            extra += left["time"] - right["time"]
        else:
            same += 1
    return {"total": faster + same, "faster": faster, "same": same, "extra": extra}


def report(left, right):
    """ターミナルに比べた結果を出す。"""
    if not left["path"]:
        print("行き先までたどり着けない")
        return
    for res in (left, right):
        print(f"{res['name']}: {res['steps']}マス・{res['time']}秒（調べたマス {res['checked']}）")


def report_all(summary):
    """全部の行き先で比べた結果をターミナルに出す。"""
    print(f"全部の行き先 {summary['total']}か所で比べた: "
          f"{RIGHT_NAME}のほうが速い道 {summary['faster']}か所・同じ {summary['same']}か所")
    if summary["faster"]:
        print(f"   速い道だった所では、平均 {summary['extra'] / summary['faster']:.1f}秒 早く着く")


def toggle_wall(grid, pos, start, goal):
    """pos のマスを 壁 ⇔ 道 に切り替えた、新しい地図を返す（元の地図は変えない）。
    スタートと行き先には壁を置かない。壁を消したマスは、元が混雑エリアや荷おろし場でも通路 "." になる。"""
    r, c = pos
    if pos in (start, goal):
        return grid
    new_mark = "." if grid[r][c] == "#" else "#"
    row = grid[r][:c] + new_mark + grid[r][c + 1:]
    return grid[:r] + [row] + grid[r + 1:]


def check_map(grid):
    """書きまちがいを先に見つける（見つけたら、直し方を表示して止まる）。"""
    for r, row in enumerate(grid):
        if len(row) != len(grid[0]):
            raise SystemExit(f"MAP の {r}行目の長さが ほかの行とちがう。どの行も同じ文字数にそろえよう")
        for mark in row:
            if mark not in COST:
                raise SystemExit(f"MAP の記号 {mark} が COST にない。COST に \"{mark}\": 時間, を足そう")


# ------------------------------------------------------------
# ここから下は画面を描く部分
# ------------------------------------------------------------
FONT_FILES = ["/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
              "C:/Windows/Fonts/meiryo.ttc", "C:/Windows/Fonts/YuGothM.ttc"]
CELL, GAP, TOP = 36, 24, 92          # 1マスの大きさ・2つの地図のすき間・地図の上の余白（ピクセル）
MAP_W, MAP_H = len(MAP[0]) * CELL, len(MAP) * CELL
WIDTH = MAP_W * 2 + GAP + 24
TABLE_Y = TOP + MAP_H + 16
HEIGHT = TABLE_Y + 5 * 28 + 70
TEXT, DIM = (230, 230, 235), (150, 150, 160)


def load_font(size):
    """日本語が出せるフォントを読む（Mac → Windows の順にさがす）。"""
    for path in FONT_FILES:
        if os.path.exists(path):
            return pygame.font.Font(path, size)
    return pygame.font.SysFont("hiraginosans,meiryo,yugothic,notosanscjkjp", size)


def blend(a, b, rate):
    """色 a に色 b を rate の割合で混ぜる（調べたマスを薄く塗るため）。"""
    return tuple(int(x + (y - x) * rate) for x, y in zip(a, b))


def draw_map(screen, font, grid, start, goal, result, x0, color):
    """1つの地図に、調べたマス（薄い色）と道（丸）を描く。x0 は地図の左の端。"""
    for r, row in enumerate(grid):
        for c, mark in enumerate(row):
            base = COLOR.get(mark, (52, 56, 70))
            fill = blend(base, color, 0.28) if (r, c) in result["done"] else base
            pygame.draw.rect(screen, fill, (x0 + c * CELL, TOP + r * CELL, CELL - 2, CELL - 2))
    for r, c in result["path"]:
        pygame.draw.circle(screen, color, (x0 + c * CELL + CELL // 2 - 1, TOP + r * CELL + CELL // 2 - 1), CELL // 5)
    for (r, c), text in ((start, "S"), (goal, "G")):
        screen.blit(font.render(text, True, (255, 255, 255)), (x0 + c * CELL + 11, TOP + r * CELL + 5))
    screen.blit(font.render(result["name"], True, color), (x0, TOP - 28))


def draw_table(screen, fonts, left, right, summary):
    """下の比べる表。小さいほうがよい数なので、小さいほうに ◎ を付ける。"""
    big, small = fonts
    rows = [("道のマス数", "steps", "マス"), ("かかる時間", "time", "秒"),
            ("調べたマス", "checked", "マス"), ("計算時間", "ms", "ミリ秒")]
    cols = (12, 300, 300 + (WIDTH - 312) // 2)
    screen.blit(small.render("比べるもの（小さいほうがよい）", True, DIM), (cols[0], TABLE_Y))
    screen.blit(small.render(left["name"], True, LEFT_COLOR), (cols[1], TABLE_Y))
    screen.blit(small.render(right["name"], True, RIGHT_COLOR), (cols[2], TABLE_Y))
    for i, (label, key, unit) in enumerate(rows, 1):
        y = TABLE_Y + i * 28
        screen.blit(small.render(label, True, TEXT), (cols[0], y))
        a, b = left[key], right[key]
        for value, other, x, color in ((a, b, cols[1], LEFT_COLOR), (b, a, cols[2], RIGHT_COLOR)):
            text = f"{value:.2f}{unit}" if key == "ms" else f"{value}{unit}"
            best = " ◎" if value < other and key != "ms" else ""   # 計算時間は毎回ゆれるので ◎ を付けない
            screen.blit(small.render(text + best, True, color), (x, y))
    if summary:
        line = (f"全部の行き先 {summary['total']}か所: {RIGHT_NAME}のほうが速い道 {summary['faster']}か所・"
                f"同じ {summary['same']}か所")
    else:
        line = "A キーで、全部の行き先で比べる"
    screen.blit(big.render(line, True, TEXT), (12, HEIGHT - 62))


def draw(screen, fonts, grid, start, goal, left, right, summary):
    """2つの地図・比べる表・題名・操作の説明を描く。"""
    big, small = fonts
    screen.fill((24, 24, 30))
    screen.blit(big.render(TITLE, True, TEXT), (12, 8))
    if left["path"]:
        draw_map(screen, small, grid, start, goal, left, 12, LEFT_COLOR)
        draw_map(screen, small, grid, start, goal, right, 12 + MAP_W + GAP, RIGHT_COLOR)
        draw_table(screen, fonts, left, right, summary)
    else:
        screen.blit(big.render("行き先までたどり着けない（壁を消してみよう）", True, (230, 110, 110)), (12, TOP))
    legend = "  ".join(f"{m}={t}秒" for m, t in COST.items() if t is not None and m != "S" and m != "G")
    hint = f"左クリック=行き先  右クリック=壁  A=全部の行き先で比べる  薄い色=調べたマス  {legend}"
    screen.blit(small.render(hint, True, DIM), (12, HEIGHT - 26))
    pygame.display.flip()


def clicked_cell(pos):
    """クリックした位置が、どちらかの地図のどのマスかを返す（地図の外なら None）。"""
    x, y = pos
    for x0 in (12, 12 + MAP_W + GAP):
        if x0 <= x < x0 + MAP_W and TOP <= y < TOP + MAP_H:
            return ((y - TOP) // CELL, (x - x0) // CELL)
    return None


def main():
    grid = list(MAP)
    check_map(grid)
    start, goal = find(grid, "S"), find(grid, "G")
    left, right = compare(grid, start, goal)
    report(left, right)
    summary = compare_all(grid, start)
    report_all(summary)

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    fonts = (load_font(20), load_font(15))
    draw(screen, fonts, grid, start, goal, left, right, summary)
    if os.environ.get("AL2_CAPTURE"):           # 授業ページの画像を作るときだけ使う
        pygame.image.save(screen, os.environ["AL2_CAPTURE"])
        return

    while True:
        event = pygame.event.wait()
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            break
        if event.type == pygame.KEYDOWN and event.unicode in ("a", "A"):
            summary = compare_all(grid, start)
            report_all(summary)
        elif event.type == pygame.MOUSEBUTTONDOWN and clicked_cell(event.pos):
            pos = clicked_cell(event.pos)
            if event.button == 1 and COST[grid[pos[0]][pos[1]]] is not None:
                goal = pos
            elif event.button == 3:
                grid = toggle_wall(grid, pos, start, goal)
            else:
                continue                        # 壁の上の左クリック・ホイールなどは何もしない
            left, right = compare(grid, start, goal)
            report(left, right)
            summary = None                      # 地図や行き先を変えたら、A を押すまでまとめは出さない
        else:
            continue
        draw(screen, fonts, grid, start, goal, left, right, summary)
    pygame.quit()


main()
