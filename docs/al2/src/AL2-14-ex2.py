# 第14回 例2: 展示の前に「答えが正しいか」をプログラムに確かめさせる
# 小さい問題なら、全探索（第8回）で本当の最短が分かる。それと比べて、自分の関数の答えを点検する。
# 画面は使わない。結果はターミナルに OK / NG で出る。
#
# ★ 自分の作品で使うときは、greedy と bit_dp（と、そこから呼ばれる trace_back）だけを入れ替える。
#   distance は、このファイルのものを残す（ここの地点は、名前なしの (x, y) なので）。
import math
import random
from itertools import permutations


def distance(a, b):
    """2つの地点 (x, y) の間のまっすぐな距離。"""
    return math.dist(a, b)


def route_length(spots, route):
    """route（地点の番号の並び）の順に進んだ長さの合計。"""
    return sum(distance(spots[route[i]], spots[route[i + 1]]) for i in range(len(route) - 1))


def greedy(spots):
    """貪欲法（第9回）: いちばん近い、まだ行っていない地点へ進む。"""
    route = [0]
    left = set(range(1, len(spots)))
    while left:
        nearest = min(left, key=lambda j: distance(spots[route[-1]], spots[j]))
        route.append(nearest)
        left.remove(nearest)
    return route + [0]


def greedy_wrong(spots):
    """わざとまちがえた貪欲法: 最後に出発点 0 へ戻るのを忘れている。"""
    return greedy(spots)[:-1]


def bit_dp(spots):
    """bitDP（第10回）: 回った地点の集合といまいる地点ごとに、最短の (長さ, ルート) を残す。
    点検用に短く書くため、ルートそのものを表に入れている。"""
    n = len(spots)
    table = {(1, 0): (0, [0])}
    for visited in range(1, 1 << n):
        for here in range(n):
            if (visited, here) not in table:
                continue
            length, route = table[(visited, here)]
            for nxt in range(n):
                if visited & (1 << nxt):
                    continue
                key = (visited | (1 << nxt), nxt)
                new = length + distance(spots[here], spots[nxt])
                if key not in table or new < table[key][0]:
                    table[key] = (new, route + [nxt])
    full = (1 << n) - 1
    ends = [table[(full, j)] for j in range(n) if (full, j) in table]
    best = min(ends, key=lambda e: e[0] + distance(spots[e[1][-1]], spots[0]))
    return best[1] + [0]


def shortest_length(spots):
    """全探索（第8回）: 全部の順番を試して、本当の最短の長さを返す。地点は7か所くらいまで。"""
    others = range(1, len(spots))
    return min(route_length(spots, [0, *order, 0]) for order in permutations(others))


def check(func, spots, must_be_shortest):
    """func の答えを点検する。問題がなければ ""、あればその理由を返す。"""
    route = func(spots)
    if len(route) < 2 or route[0] != 0 or route[-1] != 0:
        return "出発点に戻っていない"
    if sorted(route[:-1]) != list(range(len(spots))):
        return "行っていない地点か、2回行った地点がある"
    gap = route_length(spots, route) - shortest_length(spots)
    if must_be_shortest and gap > 1e-9:             # 1e-9 は、小数の計算で出るごく小さなずれを見のがすため
        return f"最短より {gap:.2f} 長い"
    return ""


# ★ 展示で起きそうな、特別な入力
rng = random.Random(14)                             # 14 を決めておくと、毎回同じ地図になる
CASES = [
    ("地点が1つだけ", [[(3, 3)]]),
    ("地点が2つだけ", [[(0, 0), (4, 3)]]),
    ("同じ場所に2つ", [[(0, 0), (5, 5), (5, 5), (9, 1)]]),
    ("一直線に並ぶ", [[(0, 0), (6, 0), (2, 0), (9, 0), (4, 0)]]),
    ("でたらめな地図30枚", [[(rng.randint(0, 20), rng.randint(0, 12)) for _ in range(7)] for _ in range(30)]),
]

# 点検する関数。bitDP は「必ず最短」のはず、貪欲法は「最短とは限らない」ので、そこは調べない
TARGETS = [("貪欲法", greedy, False), ("bitDP", bit_dp, True), ("まちがい入り", greedy_wrong, False)]


def main():
    for name, func, must_be_shortest in TARGETS:
        print(f"[{name}] {func.__name__}")
        for title, maps in CASES:
            reasons = []                            # NG になった地図の理由を集める
            for spots in maps:
                reason = check(func, spots, must_be_shortest)
                if reason != "":
                    reasons.append(reason)
            if len(reasons) == 0:
                print(f"  OK  {title}")
            else:
                print(f"  NG  {title} … {reasons[0]}（{len(reasons)}/{len(maps)}枚）")


main()
