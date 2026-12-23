# -*- coding: utf-8 -*-
"""第13回: 自由制作（3）比べて、見せ方を整える の本文を組み立てる。
例1（src/AL2-13-ex1.py）: 倉庫ロボットで、幅優先探索とダイクストラ法の道を左右に並べて比べる（同じ場面で並べる）。
例2（src/AL2-13-ex2.py）: 配送ルートで、地点の数を増やしながら貪欲法と bitDP を比べてグラフにする（場面を変えて比べる）。
提出は進み具合スライド1枚（要件を満たせば100点）。"""
from common import AMBER, BLUE, code, keywords, run, section, write
from s11_parts import fig_schedule
from s13_anim import fig_explore, fig_fair, fig_flow, fig_sizes, fig_switch
from s13_parts import fig_before_after, fig_progress_layout, fig_two_ways, robot_facts, route_facts, task_facts

WEEK = "13"
R = robot_facts()
L, RT, ALL = R["left"], R["right"], R["all"]
RF = route_facts()
LAST = RF["last"]


# ────────────────────────────────────────────────────────────
# 提出ガイド（ページ上部）
# ────────────────────────────────────────────────────────────
submission = """
<!-- ============ SUBMISSION GUIDE ============ -->
<section id="sec-submission" style="padding-top:2rem;padding-bottom:0">
  <div class="container">
    <div class="submission-box">
      <h3>提出ガイド（今回の提出物）</h3>
      <div class="submission-items">
        <a class="sub-item" href="#sec-submit"><span class="sub-count">100点</span><span class="tag tag-standard">進み具合スライド</span>2つのやり方を比べた画面・比べた数と分かったこと・見せ方で直したところ・次回やることを1枚にまとめる</a>
      </div>
      <div style="background:#0a1a0a;border:1px solid #4A7A00;border-radius:8px;padding:0.8rem 1rem;margin-top:1rem;font-size:0.9rem;color:#93D500">
        <strong>提出方法:</strong> Googleスライドで1枚作る → PDFに書き出して Manaba に提出。
        締切は<strong>次回の授業が始まる時刻</strong>です。発展課題はありません。
      </div>
    </div>
  </div>
</section>"""


# ────────────────────────────────────────────────────────────
# 1. 今日のゴール
# ────────────────────────────────────────────────────────────
GOALS = [
    ("2つのやり方を比べられる", "作品の中で、後期のアルゴリズム2つ（幅優先探索とダイクストラ法、貪欲法と bitDP など）に<strong>同じデータ</strong>を渡し、結果を両方見せる"),
    ("比べた数から一言言える", "「この場面ではダイクストラ法が8秒早い」「地点が12か所をこえると bitDP は待たされる」のように、数をもとに<strong>分かったこと</strong>を1文で言う"),
    ("見る人に伝わる画面にする", "題名・数の名前と単位・色の意味・操作の説明を画面に出し、作った本人がいなくても読める画面にする"),
]


def goal_rows():
    return "\n".join(f"        <tr><td><strong>{i}. {t}</strong></td><td>{d}</td></tr>"
                     for i, (t, d) in enumerate(GOALS, 1))


intro = f"""    <p style="font-size:1.05rem;margin-bottom:1.2rem">
      第12回で、自分のテーマのデータでアルゴリズムが答えを出すところまで動かしました。
      今日は、その答えを<strong>もう1つのやり方と比べ</strong>、<strong>見る人に伝わる画面</strong>に整えます。
    </p>
    <p style="margin-bottom:1.5rem">
      なぜ比べるのでしょうか。第15回の展示で、作品を見た人はきっと「それ、ほかのやり方ではだめなの？」と聞きます。
      1つのやり方の答えだけを見せても、それが<strong>よい答えなのかどうか</strong>は見ている人には分かりません。
      もう1つのやり方と並べて「こちらは8秒早い」「こちらは計算が一瞬で終わる」と見せてはじめて、
      <strong>そのアルゴリズムを選んだ理由</strong>が伝わります。会社で新しいやり方を提案するときに、今までのやり方との比べた表を付けるのと同じです。
    </p>

{fig_schedule()}

    <div class="concept-box">
      <h4>今日のゴール（この3つができたら、進み具合スライドを作る）</h4>
      <table>
        <tr><th>ゴール</th><th>中身</th></tr>
{goal_rows()}
      </table>
    </div>

    <div class="note-warn">
      <strong>第11回・第12回のひな形には、もう「1 / 2 キーで切り替える」仕組みがあります。</strong>
      でも切り替えるだけでは、前の画面の数を覚えておかないと比べられません。
      今日は、<strong>2つの結果を同時に画面に出す</strong>（並べる・表・グラフ）ところまで進めます。
    </div>"""


# ────────────────────────────────────────────────────────────
# 2. 比べるとは
# ────────────────────────────────────────────────────────────
RULERS = [
    ("道をさがす（幅優先探索・ダイクストラ法）", "かかる時間（秒・分）の合計、道のマス数",
     "調べたマスの数（探す手間）", "迷路・倉庫ロボット・避難誘導"),
    ("回る順番を決める（全探索・貪欲法・bitDP）", "ルートの長さ・移動と切り替えの時間の合計",
     "計算時間（ミリ秒）、表に書いた回数", "配送ルート・タスク管理・点検の巡回"),
    ("つながりを調べる（深さ優先探索・幅優先探索）", "見つかった数・つながりの深さ",
     "調べた頂点（地点）の数・調べた順番", "社内ネットワーク・停電の影響範囲"),
]


def ruler_rows():
    return "\n".join(f"        <tr><td><strong>{a}</strong></td><td>{b}</td><td>{c}</td><td>{d}</td></tr>"
                     for a, b, c, d in RULERS)


FAIR = [
    ("同じデータを渡す", "2つのやり方に、同じ地図・同じ地点・同じ行き先を渡す。ちがうデータで比べると、差がやり方のせいか、データのせいか分からない"),
    ("同じものさしで測る", "長さや時間を測る関数を1つ作り（例1〜3の <code>measure</code>）、どちらのやり方もその関数で測る。測り方がちがうと、数が比べられない"),
    ("1回で決めつけない", "1つの場面だけでは「たまたま」かもしれない。行き先・地点の数・切り替えの分などを変えて何回も比べる（例1の A キー、例2・例3のグラフ）"),
]


def fair_rows():
    return "\n".join(f"        <tr><td><strong>{a}</strong></td><td>{b}</td></tr>" for a, b in FAIR)


compare_sec = f"""    <p style="margin-bottom:1.2rem">
      「比べる」とは、2つのやり方に<strong>同じ問題</strong>を解かせて、出てきた答えと、答えを出すまでの手間を<strong>数で並べる</strong>ことです。
      下のアニメーションは、例1のプログラムの中で起きていることです。
    </p>

{fig_flow()}

    <p style="margin:1.2rem 0">
      比べ方には、大きく分けて次の2つがあります。
    </p>

{fig_two_ways()}

    <div class="concept-box">
      <h4>何を比べるか（ものさしの例）</h4>
      <p style="font-size:0.95rem">比べる数は、<strong>答えのよさ</strong>（短い・早いほどよい）と、<strong>答えを出す手間</strong>（少ないほどよい）の2種類を1つずつ選ぶと、話が分かりやすくなります。</p>
      <table>
        <tr><th>作品の形</th><th>答えのよさ</th><th>答えを出す手間</th><th>作品の例</th></tr>
{ruler_rows()}
      </table>
    </div>

{fig_fair()}

    <div class="concept-box">
      <h4>ずるくない比べ方の3つの約束</h4>
      <table>
        <tr><th>約束</th><th>なぜ</th></tr>
{fair_rows()}
      </table>
    </div>

{keywords([
    ("比べる", "compare", "2つのやり方に同じ問題を解かせて、答えと手間を数で並べること。例1〜3では関数 compare・compare_sizes・compare_switches がする。"),
    ("ものさし", "─", "比べるときに使う数（かかる時間・ルートの長さ・調べたマスの数など）。どちらのやり方にも同じものさしを当てる。"),
    ("計算時間", "─", "プログラムが答えを出すまでにかかった時間。time.perf_counter() で、計算の前と後の時刻の差を取って測る。同じ計算でも毎回少しゆれる。"),
    ("調べたマス", "─", "探索の途中で、キューやヒープから取り出して調べたマスの数。多いほど手間がかかっている。"),
    ("平均", "average", "何回か測った数を足して、回数でわった数。1回だけの「たまたま」に左右されにくくなる。"),
])}"""


# ────────────────────────────────────────────────────────────
# 3. 例1: 同じ場面で並べる
# ────────────────────────────────────────────────────────────
def howto(fname, steps):
    items = "\n".join(f"        <li>{s}</li>" for s in steps)
    return f"""    <div class="setup-step">
      <p class="step-title">保存して動かす（第11回と同じ project フォルダで）</p>
      <ol>
        <li>VS Code で <strong>AL2/project</strong> フォルダを開き、新しいファイル <code>{fname}</code> を作る</li>
        <li>下のコードブロック右上の <strong>コピー</strong>ボタンを押し、貼り付けて保存（Ctrl+S / Cmd+S）</li>
{items}
      </ol>
    </div>"""


ADDED1 = [
    ("<code>bfs</code> / <code>dijkstra</code>", "道と「調べたマスの<strong>数</strong>」を返す",
     "道と「調べたマスの<strong>集まり</strong>（set）」を返す。画面で薄く塗るため"),
    ("<code>measure</code>（新しい）", "─", "1つのやり方で解き、マス数・かかる時間・調べたマス・計算時間を辞書にまとめる。<strong>どちらのやり方もこの関数で測る</strong>"),
    ("<code>compare</code>（新しい）", "─", "同じ地図・同じ行き先で <code>measure</code> を2回呼び、(左, 右) で返す"),
    ("<code>compare_all</code>（新しい）", "─", "通れる全部のマスを行き先にして <code>compare</code> をくり返し、ダイクストラ法のほうが速かった回数を数える"),
    ("<code>draw_table</code>（新しい）", "結果は1行の文", "比べる表。小さいほうに ◎ を付ける"),
]


def added1_rows():
    return "\n".join(f"          <tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in ADDED1)


saved = L["time"] - RT["time"]
example1 = f"""    <p style="margin-bottom:1.5rem">
      第11回のひな形1（倉庫の搬送ロボット）を、<strong>2つの道を左右に並べて比べる</strong>画面にしました。
      <strong>道をさがす作品</strong>（迷路・倉庫・避難誘導など）を作っている人は、この形をまねしてください。
      まず、このプログラムが画面で見せることを、アニメーションで見てみましょう。
    </p>

{fig_explore()}

    <p style="margin:1.2rem 0 1.5rem">
      幅優先探索は S から<strong>マスの数が近い順</strong>に広がるので、混雑エリアの中もまっすぐ通ります。
      ダイクストラ法は<strong>かかる時間が少ない順</strong>に広がるので、混雑エリアと荷おろし場を後回しにし、下の通路を回る道を選びます。
      2つを<strong>同じ地図の上に、同時に</strong>並べると、このちがいがひと目で分かります。
    </p>

    <div class="card example">
      <div class="card-header">
        <span class="tag tag-example">例1</span>
        <h3>同じ地図・同じ行き先で、幅優先探索とダイクストラ法の道を並べて比べる</h3>
      </div>
{howto("AL2-13-ex1.py", [
    "右上の <strong>▷</strong> を押す。ターミナルに比べた結果が出て、画面が開く（画面が見えないときはタスクバーや Dock から前に出す）",
    "地図をクリックして行き先を変え、下の表の ◎ がどう動くかを見る。右クリックで棚（壁）を置き、<strong>A</strong> キーで全部の行き先で比べる",
])}
{code("AL2-13-ex1.py")}
{run("a13_ex1_result.png",
     f"最初の行き先 G までは、幅優先探索が<strong>{L['steps']}マス・{L['time']}秒</strong>、"
     f"ダイクストラ法が<strong>{RT['steps']}マス・{RT['time']}秒</strong>でした。"
     f"ダイクストラ法は{RT['steps'] - L['steps']}マス遠回りしますが、混雑エリア（~）と荷おろし場（^）をよけるので<strong>{saved}秒早く</strong>着きます。"
     f"通れる全部の{ALL['total']}マスを行き先にして比べると、ダイクストラ法のほうが速い道だったのは<strong>{ALL['faster']}か所</strong>、"
     f"同じだったのは{ALL['same']}か所でした。つまり「いつもダイクストラ法が勝つ」のではなく、"
     "<strong>混雑や荷おろし場が間にある行き先でだけ差が出る</strong>ことが分かります。1つの場面だけでは、ここまでは言えません。",
     "a13_ex1_window.png", "開いた画面（起動したところ。A キーのまとめも出している）")}
      <div class="concept-box" style="margin-top:1rem">
        <h4>画面の読み方</h4>
        <ul style="padding-left:1.5rem;font-size:0.95rem;line-height:1.9;color:#ccc;margin:0">
          <li><strong>丸</strong>: そのやり方が選んだ道（左が幅優先探索、右がダイクストラ法）</li>
          <li><strong>薄く色がついたマス</strong>: 答えが出るまでに調べたマス。幅優先探索は近いマスから順に、ダイクストラ法は「かかる時間が少ないマス」から順に広がる</li>
          <li><strong>下の表</strong>: 4つのものさし。どれも小さいほうがよいので、小さいほうに ◎（計算時間は毎回ゆれるので ◎ を付けない）</li>
        </ul>
      </div>
      <div class="concept-box" style="margin-top:1rem">
        <h4>第11回のひな形1から変えたところ</h4>
        <table>
          <tr><th>関数</th><th>ひな形1</th><th>例1</th></tr>
{added1_rows()}
        </table>
        <p style="font-size:0.9rem;color:#888;margin-top:0.6rem">自分の作品に入れるときは、<code>measure</code> と <code>compare</code> の2つを写すのがいちばんの近道です。
          アルゴリズムの関数（<code>bfs</code>・<code>dijkstra</code>）が返すものが自分の作品とちがうときは、<code>measure</code> の中だけ合わせます。</p>
      </div>
    </div>"""


# ────────────────────────────────────────────────────────────
# 4. 例2: 場面を変えて何度も比べる
# ────────────────────────────────────────────────────────────
def size_rows():
    return "\n".join(f"          <tr><td>{r['n']}か所</td><td>{r['longer']:.1f}%</td><td>{r['worst']:.1f}%</td></tr>"
                     for r in RF["rows"])


example2 = f"""    <p style="margin-bottom:1.5rem">
      第11回のひな形2（宅配の配送ルート）の <code>greedy</code> と <code>bit_dp</code> をそのまま使い、
      <strong>地点の数を4か所から{LAST['n']}か所まで増やしながら</strong>、2つのやり方を比べてグラフにしました。
      <strong>回る順番を決める作品</strong>（配送・タスク管理・巡回など）を作っている人は、この形をまねしてください。
    </p>

{fig_sizes()}

    <p style="margin:1.2rem 0 1.5rem">
      1つの地図で1回比べただけでは、「貪欲法は少し遠回り」「bitDP は少し遅い」としか言えません。
      地点の数を<strong>1つずつ増やしながら</strong>何度も測ってグラフにすると、
      「どのくらいの大きさから bitDP が待たされるか」「貪欲法の遠回りはどのくらいか」が見えてきます。
    </p>

    <div class="card example">
      <div class="card-header">
        <span class="tag tag-example">例2</span>
        <h3>地点の数を増やしながら、貪欲法と bitDP の「遠回り」と「計算時間」を比べる</h3>
      </div>
{howto("AL2-13-ex2.py", [
    "右上の <strong>▷</strong> を押す。数秒待つとターミナルに表が出て、グラフの画面が開く",
    "<code>SIZES</code> や <code>TRIALS</code>（何通りの地図で比べるか）、<code>SEED</code>（乱数のたね）を変えて、もう一度実行してみる",
])}
{code("AL2-13-ex2.py")}
{run("a13_ex2_result.png",
     f"左のグラフは「貪欲法のルートが、最短（bitDP）より何%長いか」です。4か所では平均{RF['first']['longer']:.1f}%とほぼ最短ですが、"
     f"地点が増えると遠回りがふえ、{LAST['n']}か所では平均<strong>{LAST['longer']:.1f}%</strong>長くなりました"
     f"（いちばん長かったのは{RF['max']['n']}か所のときの{RF['max']['worst']:.1f}%）。地図によって差が大きいので、グラフはでこぼこしています。"
     "右のグラフは計算時間です。貪欲法はいつも一瞬ですが、bitDP は<strong>地点が1つ増えるごとに約2倍</strong>になります。"
     "計算時間はPCによって変わるので、自分のPCの数で確かめてください。",
     "a13_ex2_window.png", "開いた画面（2つの棒グラフ）")}
      <div class="concept-box" style="margin-top:1rem">
        <h4>貪欲法は最短より何%長いか（{RF['trials']}通りの地図の平均と、いちばん長かったとき）</h4>
        <table>
          <tr><th>地点の数</th><th>平均</th><th>いちばん長かったとき</th></tr>
{size_rows()}
        </table>
        <p style="font-size:0.9rem;color:#888;margin-top:0.6rem">この表は <code>SEED = 13</code> のときの値です（乱数のたねが同じなら、だれのPCでも同じ地図になるので、この列は同じになります）。</p>
      </div>
      <div class="concept-box" style="margin-top:1rem">
        <h4>グラフから言えること（スライドの②に書く「分かったこと」の例）</h4>
        <ul style="padding-left:1.5rem;font-size:0.95rem;line-height:1.9;color:#ccc;margin:0">
          <li>地点が少ないうちは、貪欲法でもほとんど最短。計算も一瞬なので、貪欲法で十分</li>
          <li>地点が増えると、貪欲法は1〜2割遠回りすることがある。配送なら、その分だけガソリン代と時間がむだになる</li>
          <li>bitDP はいつも最短だが、地点が1つ増えるごとに計算が約2倍。16か所をこえるとPCでは待ちきれない</li>
          <li>→ <strong>少ない地点は bitDP、多い地点は貪欲法</strong>、のように使い分ける作品にもできる</li>
        </ul>
      </div>
      <div class="concept-box" style="margin-top:1rem">
        <h4>どこで比べているか</h4>
        <table>
          <tr><th>関数</th><th>していること</th></tr>
          <tr><td><code>make_spots</code></td><td>n か所の地点を、でたらめな位置に作る。<code>random.Random(SEED)</code> を使うので、同じ SEED なら毎回同じ地図になる</td></tr>
          <tr><td><code>measure</code></td><td>1つのやり方で解き、(ルートの長さ, 計算時間) を返す。例1と同じく、<strong>どちらのやり方もこの関数で測る</strong></td></tr>
          <tr><td><code>compare_sizes</code></td><td>地点の数ごとに TRIALS 通りの地図を作り、<strong>同じ地図</strong>を2つのやり方に渡して測り、平均を1行にまとめる</td></tr>
          <tr><td><code>draw_bars</code></td><td>棒グラフを1つ描く。いちばん高い棒がグラフの高さいっぱいになるように、ほかの棒の高さを割合で決める</td></tr>
        </table>
      </div>
    </div>"""


# ────────────────────────────────────────────────────────────
# 5. 例3: タスク管理（第12回の例を比べる形に）
# ────────────────────────────────────────────────────────────
TF = task_facts()
CLK = TF["clock"]
TG, TD = TF["greedy"], TF["dp"]
GAP_MAX = max(g - d for _s, g, d in TF["rows"])
GAP_AT = "・".join(f"{sw}分" for sw, g, d in TF["rows"] if g - d == GAP_MAX)


def switch_rows():
    return "\n".join(f"          <tr><td>{sw}分</td><td>{g}分</td><td>{d}分</td><td><strong>{g - d}分</strong></td></tr>"
                      for sw, g, d in TF["rows"])


example3 = f"""    <p style="margin-bottom:1.2rem">
      第12回の例1（今日のタスクの順番）を、<strong>比べる形</strong>にしました。データ（TASKS・PLACES）と、<code>greedy</code>・<code>bit_dp</code> の考え方は第12回と同じです。
      <strong>タスク管理・予定作り・作業の段取り</strong>のように「順番を決める」作品を作っている人は、この形をまねしてください。
    </p>
    <p style="margin-bottom:1.5rem">
      第12回では、頭の切り替えの分を <code>SWITCH_MINUTES = {TF['switch']}</code> と1つに決めていました。
      でも、職場によって切り替えの重さはちがいます。電話番と書類なら軽く、プログラムを書く仕事と会議なら重いでしょう。
      そこで、<strong>切り替えの分を変えながら何度も比べる</strong>と、「どんな職場なら、順番をよく考える価値が大きいか」が分かります。
    </p>

{fig_switch()}

    <div class="card example">
      <div class="card-header">
        <span class="tag tag-example">例3</span>
        <h3>貪欲法と bitDP の1日の予定を上下に並べ、頭の切り替えの分を変えながら比べる</h3>
      </div>
{howto("AL2-13-ex3.py", [
    "右上の <strong>▷</strong> を押す。ターミナルに切り替えの分ごとの表が出て、画面が開く",
    "画面で <strong>→</strong> と <strong>←</strong> キーを押し、頭の切り替えの分を1分ずつ変えて、上の2本の帯がどう変わるかを見る",
])}
{code("AL2-13-ex3.py")}
{run("a13_ex3_result.png",
     f"頭の切り替えが{TF['switch']}分のとき、貪欲法は移動と切り替えが{TG['change']}分で{CLK(TG['end'])}に終わり、"
     f"bitDP は{TD['change']}分で{CLK(TD['end'])}に終わります（<strong>{TG['end'] - TD['end']}分早い</strong>）。"
     "切り替えの分を変えて比べると、差は<strong>0分のときは0</strong>（どちらも同じ順番を選ぶ）、"
     f"<strong>{GAP_AT}のときにいちばん大きく{GAP_MAX}分</strong>、それより重くなると小さくなりました。"
     "切り替えがとても重いと、貪欲法も「同じ種類の仕事を続ける」ほうを選ぶので、bitDP の順番に近づくからです。"
     "「重いほど差が大きいはず」と思っていた人には意外な結果です。<strong>測ってみてはじめて分かること</strong>が、比べる価値です。",
     "a13_ex3_window.png", "開いた画面（起動したところ。頭の切り替え 6分）")}
      <div class="concept-box" style="margin-top:1rem">
        <h4>切り替えの分ごとの比べた表（移動と切り替えの合計）</h4>
        <table>
          <tr><th>頭の切り替え</th><th>貪欲法</th><th>bitDP</th><th>bitDP で早く終わる分</th></tr>
{switch_rows()}
        </table>
      </div>
      <div class="concept-box" style="margin-top:1rem">
        <h4>第12回の例1から変えたところ</h4>
        <table>
          <tr><th>関数</th><th>第12回</th><th>例3</th></tr>
          <tr><td><code>change_time</code> ほか</td><td>切り替えの分は <code>SWITCH_MINUTES</code> で決まっている</td>
            <td>切り替えの分を<strong>引数 <code>switch</code></strong> で受け取る（いろいろな分で比べるため）</td></tr>
          <tr><td><code>measure</code> / <code>compare</code>（新しい）</td><td>─</td>
            <td>同じタスク・同じ切り替えの分で、2つのやり方を同じ関数で測る</td></tr>
          <tr><td><code>compare_switches</code>（新しい）</td><td>─</td>
            <td>切り替えの分を <code>SWITCH_RANGE</code>（0, 3, 6, …15分）と変えながら <code>compare</code> をくり返す</td></tr>
          <tr><td><code>draw_band</code>（新しい）</td><td>予定表（1行ずつの文字）</td>
            <td>1日を横長の帯にする。2本の帯の<strong>時刻の目もりをそろえる</strong>（<code>scale</code> を共通にする）のが大事</td></tr>
        </table>
      </div>
      <div class="setup-step">
        <p class="step-title">自分の作品での使い方の例</p>
        <ol>
          <li>「何を変えながら比べるか」を1つ決める（切り替えの分・タスクの数・歩く速さ・締切の時刻など）</li>
          <li>それを関数の引数にして、<code>compare_switches</code> のように for 文でくり返す</li>
          <li>結果を表（ターミナル）と棒グラフ（画面）に出し、「どこで差が大きいか」を一言でまとめる（スライドの②になる）</li>
        </ol>
      </div>
    </div>"""


# ────────────────────────────────────────────────────────────
# 6. 見せ方を整える
# ────────────────────────────────────────────────────────────
CHECKS = [
    ("題名", "画面のいちばん上に、作品名と「何をする画面か」がある", "<code>TITLE</code> を書き換える"),
    ("名前と単位", "数の横に、何の数か（かかる時間・調べたマス）と単位（秒・か所・ミリ秒）が書いてある", "「31」ではなく「かかる時間 31秒」と出す"),
    ("どちらがどちらか", "2つのやり方に、名前と色が1つずつ決まっていて、画面のどこでも同じ色を使っている", "例1の <code>LEFT_COLOR</code> / <code>RIGHT_COLOR</code>"),
    ("色・記号の意味", "地図の色や記号が何を表すかが、画面の中に書いてある（凡例）", "例1のいちばん下の行（~=3秒 など）"),
    ("分かったことを一言", "比べた結果から言えることが、1文で画面に出ている", "例1の「全部の行き先…」、例2の下の文"),
    ("操作の説明", "どのキー・どのクリックで何が起きるかが、画面に書いてある", "画面の下に1行で書く"),
    ("文字の大きさ", "1〜2歩はなれても読める（題名は20ピクセル以上が目安）", "<code>load_font(20)</code> の数を変える"),
]


def check_rows():
    return "\n".join(f"        <tr><td><strong>{a}</strong></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in CHECKS)


PROMPTS = [
    ("2つを並べる",
     "（コードを貼って）いまは 1/2 キーで貪欲法と bitDP を切り替えている。同じ地点で両方を解き、画面の左右に2つのルートを並べて描くように変えて。greedy と bit_dp は変えないで。"),
    ("比べる表を出す",
     "画面の下に、2つのやり方の「ルートの長さ」と「計算時間」を表にして出したい。短いほうに ◎ を付けて。"),
    ("何回も比べる",
     "地点の数を 4〜12 に変えながら、それぞれ5通りのでたらめな地図で2つのやり方を比べ、平均を表にする関数を足して。random.Random(13) を使って、毎回同じ地図になるようにして。"),
    ("見せ方を直す",
     "この画面を、作品展示で初めて見る人にも分かるようにしたい。題名・数の単位・色の意味・操作の説明が足りないところを指摘して、直したコードを出して。"),
]


def prompt_rows():
    return "\n".join(f"        <tr><td><strong>{t}</strong></td><td>{p}</td></tr>" for t, p in PROMPTS)


show_sec = f"""    <p style="margin-bottom:1.2rem">
      比べる仕組みが入ったら、次は<strong>見せ方</strong>です。
      第15回の展示では、作品の前に立った人が、<strong>あなたが説明する前に</strong>画面を見て「何をしているか」をつかめると、話がずっと早くなります。
    </p>

{fig_before_after()}

    <div class="concept-box">
      <h4>見本: 比べた結果の見せ方3つ（どれか1つを自分の作品に入れる）</h4>
      <p style="font-size:0.95rem"><strong>見せ方A 左右に並べる</strong>（道をさがす作品向け。例1の実行画面）:
        同じ地図を2枚並べ、下に数の表を付ける。道のちがいが目で見える。</p>
      <div class="run-capture"><img src="images/a13_ex1_window.png" alt="例1の実行画面。幅優先探索とダイクストラ法の道を左右に並べ、下に比べる表" loading="lazy" style="max-width:100%"></div>
      <p style="font-size:0.95rem;margin-top:1.2rem"><strong>見せ方B 時間の帯を2本並べる</strong>（タスク管理・予定を作る作品向け。例3の実行画面）:
        予定を横長の帯にして、時刻の目もりをそろえて上下に並べる。終わる時刻の差が、帯の長さの差として見える。</p>
      <div class="run-capture"><img src="images/a13_ex3_window.png" alt="例3の実行画面。貪欲法と bitDP の予定の帯を上下に並べ、下に切り替えの分ごとの差の棒グラフ" loading="lazy" style="max-width:100%"></div>
      <p style="font-size:0.95rem;margin-top:1.2rem"><strong>見せ方C グラフにする</strong>（何度も比べる作品向け。例2の実行画面）:
        大きさを変えながら測った数を棒グラフにする。「どこから差が開くか」が見える。</p>
      <div class="run-capture"><img src="images/a13_ex2_window.png" alt="例2の実行画面。地点の数ごとの遠回りの割合と計算時間の棒グラフ" loading="lazy" style="max-width:100%"></div>
    </div>

    <div class="concept-box">
      <h4>見せ方のチェック表（自分の画面を見ながら、上から順に確かめる）</h4>
      <table>
        <tr><th>見るところ</th><th>できている状態</th><th>直し方の例</th></tr>
{check_rows()}
      </table>
      <p style="font-size:0.9rem;color:#888;margin-top:0.6rem">おすすめの確かめ方: 画面のスクリーンショットを隣の人に見せ、<strong>何も説明せずに</strong>「何の画面に見える？」と聞く。
        答えられなかったところが、直すところです。</p>
    </div>

    <div class="concept-box">
      <h4>自分の作品に入れる順番</h4>
      <ol style="padding-left:1.5rem;font-size:0.95rem;line-height:2;color:#ccc">
        <li><strong>測る関数を1つ作る</strong>: 例1〜3の <code>measure</code> のように、やり方（関数）とデータを入れると、比べる数を辞書で返す関数を作る</li>
        <li><strong>ターミナルで比べる</strong>: まず画面は気にせず、<code>print</code> で2つの数を並べて出す。数が「それらしい」かを確かめる</li>
        <li><strong>画面に2つとも出す</strong>: 並べる・表にする・グラフにする、のどれか1つを選んで画面に出す</li>
        <li><strong>チェック表で整える</strong>: 上の表を上から順に直す。1つ直すたびに ▷ で実行し、動いたらファイルをコピーして残す（<code>game_v3.py</code> など）</li>
      </ol>
    </div>

    <div class="concept-box">
      <h4>LLM への頼み方の例（今日の段階）</h4>
      <table>
        <tr><th>やりたいこと</th><th>頼み方の例</th></tr>
{prompt_rows()}
      </table>
      <p style="font-size:0.9rem;color:#888;margin-top:0.6rem">第11回の約束どおり、1回に1つだけ頼み、動かして確かめてから次を頼みます。
        出てきた数が本当に正しいかは、地点を3〜4か所に減らして、自分の目でも確かめましょう。</p>
    </div>"""


# ────────────────────────────────────────────────────────────
# 7. 提出（進み具合スライド）と評価
# ────────────────────────────────────────────────────────────
saved = L["time"] - RT["time"]
ITEMS = [
    ("2つのやり方を比べた画面", "自分の作品のプログラムの画面のスクリーンショット。<strong>2つのやり方の結果が両方見えている</strong>こと（左右に並べる・表・グラフのどれでもよい）"),
    ("比べた数と、分かったこと", f"比べた数（例: 31秒 と 23秒）と、そこから分かったことを1〜2文で。例: 「混雑エリアをよけるので、ダイクストラ法のほうが{saved}秒早く着く。全{ALL['total']}か所のうち{ALL['faster']}か所で差が出た」"),
    ("見せ方で直したところ", "見せ方のチェック表のうち、今日直したところを1つ以上（例: 数に単位を付けた、操作の説明を画面の下に出した）"),
    ("第14回にやること", "仕上げで足したいこと、展示で見せる順番など（1〜2行）"),
]


def item_rows():
    return "\n".join(f"          <li><strong>{t}</strong>: {d}</li>" for t, d in ITEMS)


submit = f"""    <p style="margin-bottom:1.2rem">
      今回も<strong>進み具合スライド</strong>を1枚作って提出します。
    </p>

    <div class="card standard">
      <div class="card-header">
        <span class="tag tag-standard">進み具合スライド</span>
        <h3>2つのやり方を比べたところと、整えた画面を1枚にまとめる</h3>
      </div>
      <div class="setup-step">
        <p class="step-title">スライドに入れる4つ</p>
        <ol>
{item_rows()}
        </ol>
      </div>
{fig_progress_layout()}
      <div class="concept-box" style="margin-top:1rem">
        <h4>課題要件（満点の条件）</h4>
        <ol style="padding-left:1.5rem;font-size:0.95rem;line-height:1.9;color:#ccc;margin:0">
          <li>4つがすべて1枚に入っている（文章の行数の制限はない。1枚に収まればよい）</li>
          <li>①が<strong>自分の作品</strong>の画面で（題名が自分の作品名・データが自分のテーマのもの）、<strong>2つのやり方の結果が両方</strong>見えている（例1〜3の画面のままは不可）</li>
          <li>比べている2つが、<strong>後期のアルゴリズムどうし</strong>（幅優先探索・深さ優先探索・ダイクストラ法・全探索・貪欲法・bitDP のうち2つ）である</li>
          <li>②に、比べた<strong>数</strong>と、そこから<strong>分かったこと</strong>が書かれている</li>
        </ol>
        <p style="font-size:0.9rem;color:#888;margin-top:0.6rem">画面のスクリーンショットの撮り方は<a href="session11.html#sec-submit" style="color:#76B900">第11回のページ</a>のとおり。
          自分のプログラムの画面に限って貼ってよい（授業ページの図・AI が作った画像は不可）。</p>
      </div>
    </div>

    <div class="card" style="border-left:4px solid #FFB800">
      <div class="card-header">
        <span class="tag tag-advanced">提出まとめ</span>
        <h3>提出のしかた</h3>
      </div>
      <ol style="padding-left:1.5rem;font-size:0.95rem;line-height:2;color:#ccc">
        <li>Googleスライドを新しく作る（ファイル名は「AL2 第13回 学籍番号 名前」）</li>
        <li><strong>ファイル → ダウンロード → PDFドキュメント</strong> でPDFに書き出す</li>
        <li>ManabaにPDFを提出する（締切は次回の授業が始まる時刻）</li>
      </ol>
    </div>

    <div class="concept-box" style="margin-top:1.5rem">
      <h4>配点（第11〜13回）</h4>
      <table>
        <tr><th>点</th><th>条件</th></tr>
        <tr><td>100点</td><td>締切までに提出し、その回の課題要件を満たしている</td></tr>
        <tr><td>50点</td><td>締切までに提出したが、課題要件が欠けている</td></tr>
        <tr><td>0点</td><td>締切（次回の授業が始まる時刻）より後の提出、または未提出</td></tr>
      </table>
    </div>"""


# ────────────────────────────────────────────────────────────
NAV = [
    "提出 #sec-submission",
    "今日のゴール #sec-explanation",
    "比べるとは #sec-compare",
    "例1 並べる #sec-examples",
    "例2 何度も #sec-sizes",
    "例3 タスク #sec-tasks",
    "見せ方 #sec-show",
    "進み具合スライド #sec-submit nav-assignment",
]

body = "\n".join([
    submission,
    section("sec-explanation", "1", "今日のゴール: 2つのやり方を比べ、伝わる画面にする", intro),
    section("sec-compare", "2", "比べるとは: 同じデータを、同じものさしで", compare_sec),
    section("sec-examples", "3", "例1: 同じ場面で2つの道を並べる（道をさがす作品向け）", example1),
    section("sec-sizes", "4", "例2: 地点の数を変えて何度も比べる（回る順番の作品向け）", example2),
    section("sec-tasks", "5", "例3: タスク管理の1日を並べて比べる（予定・順番の作品向け）", example3),
    section("sec-show", "6", "見せ方を整える", show_sec, color=BLUE),
    section("sec-submit", "7", "進み具合スライドの提出と評価", submit, color=AMBER),
])

write(WEEK, NAV, body)
