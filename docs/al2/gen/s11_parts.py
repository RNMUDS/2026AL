# -*- coding: utf-8 -*-
"""第11回の図（SVG）。s11.py から使う。"""
from common import AMBER, BLUE, GRAY, GREEN, fig, svg_text

SCHEDULE = [
    ("11", "12/2", "テーマを決める", ["見本を触る", "ひな形を動かす"], "企画スライド", GREEN),
    ("12", "12/9", "アルゴリズムを動かす", ["自分のデータで", "中心の計算が動く"], "進み具合スライド", GREEN),
    ("13", "12/16", "比べる・整える", ["2つのやり方を比べる", "画面を見やすく"], "進み具合スライド", GREEN),
    ("14", "12/23", "仕上げ・準備", ["遊べる形に仕上げる", "説明の練習"], "提出なし", GREEN),
    ("15", "1/13", "展示発表会", ["PCで作品を動かす", "回って触り合う"], "作品", AMBER),
]


def fig_schedule():
    """第11〜15回の予定と、毎回出すもの。"""
    s = [svg_text(350, 26, "第15回までの5回の進め方", GREEN, 15, weight=700)]
    w, gap = 124, 10
    for i, (no, date, title, todo, out, color) in enumerate(SCHEDULE):
        x = 14 + i * (w + gap)
        s.append(f'        <rect x="{x}" y="44" width="{w}" height="188" rx="10" fill="#141414" stroke="{color}" stroke-width="1.6"/>')
        s.append(svg_text(x + w / 2, 68, f"第{int(no)}回", color, 14, weight=700))
        s.append(svg_text(x + w / 2, 86, date, GRAY, 11))
        s.append(svg_text(x + w / 2, 112, title, "#E0E0E0", 12, weight=700))
        for j, t in enumerate(todo):
            s.append(svg_text(x + w / 2, 138 + j * 20, t, "#bbb", 10.5))
        s.append(f'        <rect x="{x + 10}" y="190" width="{w - 20}" height="30" rx="6" fill="{color}22" stroke="{color}66"/>')
        s.append(svg_text(x + w / 2, 210, out, color, 11, weight=700))
        if i < len(SCHEDULE) - 1:
            ax = x + w + 1
            s.append(f'        <polygon points="{ax},134 {ax + 8},138 {ax},142" fill="#555"/>')
    s.append(svg_text(350, 258, "第11〜13回の提出は Googleスライド1枚（要件を満たせば100点）。第14回は提出なし。発展課題はありません", "#ccc", 12))
    return fig(700, 274, "\n".join(s))


THEMES = [
    ("道をさがす", GREEN, "幅優先探索・ダイクストラ法",
     ["倉庫の搬送ロボットの経路", "火事のときの避難誘導", "出張・乗り換えの移動時間",
      "病院・駅の構内案内"]),
    ("回る順番を決める", AMBER, "全探索・貪欲法・bitDP",
     ["営業の顧客訪問ルート", "宅配・出前の配送ルート", "倉庫のピッキングの順番",
      "設備点検・介護の訪問の巡回"]),
    ("つながりを調べる・作る", BLUE, "深さ優先探索（幅優先探索と比べる）",
     ["社内ネットワークのつながり確認", "停電・断線の影響範囲", "売り場のレイアウトを自動で作る",
      "部署・取引先のつながりをたどる"]),
]


def fig_themes():
    """問題の形ごとに、使うアルゴリズムと作品の例。"""
    s = [svg_text(350, 26, "仕事の場面 × アルゴリズムが解く問題 = 作品のテーマ", GREEN, 15, weight=700)]
    w = 218
    for i, (kind, color, algo, examples) in enumerate(THEMES):
        x = 12 + i * (w + 11)
        s.append(f'        <rect x="{x}" y="44" width="{w}" height="236" rx="12" fill="#141414" stroke="{color}" stroke-width="1.6"/>')
        s.append(svg_text(x + w / 2, 70, kind, color, 14, weight=700))
        s.append(svg_text(x + w / 2, 92, algo, GRAY, 11))
        for j, ex in enumerate(examples):
            y = 108 + j * 42
            s.append(f'        <rect x="{x + 12}" y="{y}" width="{w - 24}" height="34" rx="7" fill="#1A1A1A" stroke="#333"/>')
            s.append(svg_text(x + w / 2, y + 22, ex, "#ddd", 10.5))
    s.append(svg_text(350, 304, "仕事の場面: 物流・小売・医療・介護・観光・製造・行政・アルバイト先 …（ゲームの形にしてもよい）", "#ccc", 12))
    return fig(700, 320, "\n".join(s))


def fig_slide_layout():
    """企画スライドの置き方の例（16:9）。"""
    s = [svg_text(350, 22, "企画スライドの置き方の例（この通りでなくてよい）", GREEN, 14, weight=700)]
    s.append('        <rect x="70" y="36" width="560" height="315" rx="6" fill="#F5F5F5"/>')
    boxes = [
        (86, 48, 528, 40, "① 作品の名前とテーマ（例: コンビニの品出しルート ─ 棚を回る順番を決める）", GREEN),
        (86, 98, 258, 52, "② 使うアルゴリズムと使う場所", AMBER),
        (86, 160, 258, 176, "③ 画面のラフ（図形で描く）", BLUE),
        (356, 98, 258, 158, "④ ひな形を動かした画面（スクショ）", "#9E9E9E"),
        (356, 266, 258, 70, "⑤ これからの計画（第12〜14回）", "#E57373"),
    ]
    for x, y, w, h, text, color in boxes:
        s.append(f'        <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{color}33" stroke="{color}" stroke-width="1.5"/>')
        s.append(svg_text(x + w / 2, y + min(h / 2 + 4, 26), text, "#222", 11, weight=700))
    s.append(svg_text(215, 300, "アルゴリズムの結果が出る所に印", "#444", 10))
    s.append(svg_text(485, 230, "TITLE を自分の作品名に", "#444", 10))
    return fig(700, 362, "\n".join(s))
