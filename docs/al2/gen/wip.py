# -*- coding: utf-8 -*-
"""自由制作の回（第12〜15回）の「準備中」ページ。各回の前日に本文を作り直すまで、これを出しておく。"""
from common import SESSIONS, section, write   # common が build.py の場所を読みこみ先に足す

SUBMIT = {
    "12": "進み具合スライド1枚（要件を満たせば100点）",
    "13": "進み具合スライド1枚（要件を満たせば100点）",
    "14": "進み具合スライド1枚（要件を満たせば100点）",
    "15": "作品の展示発表（やり方と評価のしかたは第14回のページで示します）",
}


def wip_page(week):
    """その回のねらいと提出物だけを載せたページを書き出す。"""
    title, lead, _date, _next = SESSIONS[week]
    body = f"""    <div class="note-warn">
      <strong>このページは準備中です。</strong>
      授業の前日までに、この回の内容と提出物の詳細を載せます。
    </div>
    <div class="concept-box">
      <h4>第{int(week)}回のねらい</h4>
      <p style="font-size:0.95rem">{lead}。</p>
      <h4 style="margin-top:1rem">提出物</h4>
      <p style="font-size:0.95rem">{SUBMIT[week]}</p>
      <p style="font-size:0.9rem;color:#888;margin-top:0.6rem">
        自由制作の全体の進め方・作品の条件は<a href="session11.html" style="color:#76B900">第11回のページ</a>にあります。</p>
    </div>"""
    write(week, ["自由制作の進め方 session11.html#sec-explanation"],
          section("sec-explanation", "1", f"第{int(week)}回: {title}", body))
