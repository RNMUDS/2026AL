# -*- coding: utf-8 -*-
"""第11回: 自由制作（1）テーマを決めて動かしはじめる の本文を組み立てる。
第11〜14回は自由制作（個人）。第15回は展示発表。毎回の提出は「進み具合スライド」1枚（要件を満たせば100点）。
ひな形は src/AL2-11-ex1.py（マス目の地図＋最短の道）と src/AL2-11-ex2.py（地点を回るルート）。"""
from common import AMBER, BLUE, GREEN, code, keywords, run, section, write
from s11_parts import fig_schedule, fig_themes, fig_slide_layout

WEEK = "11"
DEMO = "final-demo.html"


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
        <a class="sub-item" href="#sec-submit"><span class="sub-count">100点</span><span class="tag tag-standard">企画スライド</span>作品のテーマ・使うアルゴリズム・画面のラフ・ひな形を動かした画面・これからの計画を1枚にまとめる</a>
      </div>
      <div style="background:#0a1a0a;border:1px solid #4A7A00;border-radius:8px;padding:0.8rem 1rem;margin-top:1rem;font-size:0.9rem;color:#93D500">
        <strong>提出方法:</strong> Googleスライドで1枚作る → PDFに書き出して Manaba に提出。
        締切は<strong>次回の授業が始まる時刻</strong>です。今回から第14回まで、発展課題はありません。
      </div>
    </div>
  </div>
</section>"""


# ────────────────────────────────────────────────────────────
# 1. 今日から自由制作
# ────────────────────────────────────────────────────────────
intro = f"""    <p style="font-size:1.05rem;margin-bottom:1.5rem">
      第10回までで、幅優先探索・深さ優先探索・ダイクストラ法・全探索・貪欲法・bitDP の6つを学びました。
      今日から第14回までの4回は<strong>自由制作</strong>です。
      学んだアルゴリズムを使って、<strong>会社の仕事で役立つアプリ</strong>を1人1作品つくり、
      第15回（1月13日）の<strong>展示発表会</strong>でみんなに使ってもらいます。
      社会人になると、配送ルート・人の配置・在庫の置き場所など、「いちばん良い選び方」を探す場面にたくさん出会います。
      その練習です（ゲームの形にしてもかまいません）。
    </p>

{fig_schedule()}

    <div class="concept-box">
      <h4>作品の条件</h4>
      <table>
        <tr><th>条件</th><th>詳細</th></tr>
        <tr><td><strong>アルゴリズム</strong>（必須）</td><td>後期に学んだアルゴリズム（幅優先探索・深さ優先探索・ダイクストラ法・全探索・貪欲法・bitDP）のうち
          <strong>1つ以上が作品の中で動いている</strong>こと。ボタンを押したら計算する、ロボットが毎回計算して動く、などの形で</td></tr>
        <tr><td><strong>比べる</strong>（必須）</td><td>後期のアルゴリズムを<strong>2つ</strong>使い、同じ問題で<strong>比べられる</strong>こと（第13回で取り組む）。
          例: 貪欲法と bitDP のルートの長さ、幅優先探索とダイクストラ法の道のちがい、調べたマスの数、計算にかかった時間。
          人が作ったルートとの勝負などは、その上に足すのは自由</td></tr>
        <tr><td>言語・道具</td><td>Python。画面は pygame でも Gradio でもよい（今日のひな形は pygame）</td></tr>
        <tr><td>人数</td><td>1人1作品</td></tr>
        <tr><td>LLM（ChatGPT・Claude・Gemini など）</td><td><strong>使ってよい</strong>。
          ただし展示発表で「<strong>アルゴリズムが動いているのはこの関数</strong>」とコードを指して、自分の言葉で説明できること</td></tr>
      </table>
    </div>

    <div class="note-warn">
      <strong>大事なのは「大作」ではなく「アルゴリズムが動いていることが見える作品」です。</strong>
      見た人が「あ、ここで最短の道を計算しているんだ」「この仕事で使えそう」と分かれば成功です。
      小さく作って動かし、少しずつ足していきます。
    </div>"""


# ────────────────────────────────────────────────────────────
# 2. 見本を触る
# ────────────────────────────────────────────────────────────
demo = f"""    <p style="margin-bottom:1.2rem">
      まず、どんな作品を作ればよいかのイメージをつかみます。
      下のリンクから見本デモを開き、<strong>2つとも5分ずつ触って</strong>ください（ブラウザで動きます）。
    </p>

    <p style="text-align:center;margin:1.5rem 0">
      <a href="{DEMO}" target="_blank" rel="noopener"
         style="display:inline-block;background:#76B900;color:#000;font-weight:700;padding:0.8rem 1.6rem;border-radius:10px;text-decoration:none">
        見本デモを開く（新しいタブ）</a>
    </p>

    <div class="concept-box">
      <h4>見本の2つの作品と、中で動いているアルゴリズム（どちらも会社の仕事で使われる場面）</h4>
      <table>
        <tr><th>作品</th><th>遊び方</th><th>中で動いているアルゴリズム</th><th>比べているもの</th></tr>
        <tr><td><strong style="color:{AMBER}">配送ルートプランナー</strong></td>
          <td>営業所や配送センターを出て、全部の訪問先を回って戻るルートを計画する。自分でもルートを作って勝負できる。「むずかしい」では川（橋でしか渡れない）と、訪問できる時間帯（30分だけ）が加わり、いちばん早く戻る回り方を競う</td>
          <td>貪欲法（第9回）、bitDP（第10回）。全探索（第8回）は調べる数だけ表示</td>
          <td>ルートの長さと、調べる数（地点は12か所まで）</td></tr>
        <tr><td><strong style="color:{GREEN}">警備ロボットの性能テスト</strong></td>
          <td>侵入者役になって倉庫から荷物を運び出し、警備ロボットの「頭脳」ごとの守りの強さを試す</td>
          <td>深さ優先探索（倉庫のレイアウトづくり）、ロボットの頭脳は「貪欲（近づくだけ）」「幅優先探索」「ダイクストラ法」の3種類</td>
          <td>頭脳ごとの守りの強さ</td></tr>
      </table>
    </div>

    <div class="slide-hint"><span><strong>触りながら考える:</strong>
      見本のページの下にある「どこでアルゴリズムが動いているか」を読み、
      「自分ならこの仕組みを、どんな仕事の場面に使うか」を1つ考えてメモしておく（企画スライドで使います）。</span></div>"""


# ────────────────────────────────────────────────────────────
# 3. テーマの決め方
# ────────────────────────────────────────────────────────────
themes = f"""    <p style="margin-bottom:1.2rem">
      テーマは「<strong>仕事の場面 × アルゴリズムが解く問題</strong>」の組み合わせで決めます。
      先に興味のある仕事や業界（物流・小売・医療・観光・製造・行政、アルバイト先など）を決め、
      その仕事の中に「道をさがす」「回る順番を決める」「つながっているかを調べる」場面がないかを探します。
    </p>

{fig_themes()}

    <div class="concept-box">
      <h4>迷ったときの3つの問い</h4>
      <ol style="padding-left:1.5rem;font-size:0.95rem;line-height:2;color:#ccc">
        <li><strong>どんな仕事に興味があるか</strong>: 就職したい業界・アルバイト先・家族の仕事・よく使うお店やサービス</li>
        <li><strong>その仕事で、人や物がどこからどこへ動くか</strong>: 動くものがあれば「道をさがす」問題になる</li>
        <li><strong>何を、どの順番で回るか・集めるか</strong>: 回る場所・集める物があれば「回る順番」の問題になる</li>
      </ol>
      <p style="font-size:0.95rem;margin-top:0.6rem">
        第5〜10回の演習で作った<strong>ディズニー・USJ・ナガシマの地図や場所</strong>を使い、
        「来園者に回り方を案内するテーマパークのアプリ」にしてもかまいません。すでに自分のデータがあるので、すぐに動かせます。
        仕事の場面を使った<strong>ゲーム</strong>（配達ゲーム、警備ロボットから逃げるゲームなど）にしてもよいです。</p>
    </div>"""


# ────────────────────────────────────────────────────────────
# 4. ひな形
# ────────────────────────────────────────────────────────────
TEMPLATE_HOWTO = """    <div class="card" style="border-left:4px solid #76B900;margin-bottom:2rem">
      <div class="card-header">
        <span class="tag" style="background:#1a2e0a;color:#76B900">準備</span>
        <h3>作品用のフォルダを作り、ひな形を保存して動かす</h3>
      </div>
      <div class="setup-step">
        <p class="step-title">Step 1: 作品用のフォルダを作る（第15回まで同じフォルダを使う）</p>
        <ol>
          <li>デスクトップの <strong>AL2</strong> フォルダの中に、<strong>project</strong> という名前のフォルダを作る（第1回の Gradio で使った work フォルダとは別にする）</li>
          <li>VS Code で <strong>「ファイル」→「フォルダーを開く」</strong>から <strong>AL2/project</strong> を開く</li>
        </ol>
        <div class="tree">
          デスクトップ/<br>
          └── AL2/<br>
          &nbsp;&nbsp;&nbsp;&nbsp;├── No10/<br>
          &nbsp;&nbsp;&nbsp;&nbsp;└── <span style="color:#76B900;font-weight:600">project/</span>&nbsp;&nbsp;&nbsp;<span style="color:#76B900">← 作品はここで育てる</span>
        </div>
      </div>
      <div class="setup-step">
        <p class="step-title">Step 2: ひな形を保存して実行する</p>
        <ol>
          <li>左側のエクスプローラーで <strong>新しいファイルアイコン</strong>をクリックし、<code>AL2-11-ex1.py</code> と入力して Enter</li>
          <li>下のコードブロック右上の <strong>コピー</strong>ボタンを押し、VS Code に<strong>貼り付けて保存</strong>（Ctrl+S / Cmd+S）</li>
          <li>右上の <strong>▷</strong> を押して実行する。窓が開き、ターミナルに結果が出る（ひな形1は2行、ひな形2は4行）。窓が見えないときは VS Code の後ろに隠れているので、タスクバー（Mac は Dock）から前に出す</li>
          <li>窓を <strong>Esc</strong> か ✕ で閉じてから、ひな形2（<code>AL2-11-ex2.py</code>）も同じように保存して実行する</li>
        </ol>
        <p style="color:#888;font-size:0.85rem;margin-top:0.5rem">
          <code>No module named 'pygame'</code> と出たら、ターミナルで
          Windows は <code>py -m pip install pygame</code>、Mac は <code>python3 -m pip install pygame</code> を実行してから、もう一度 ▷ を押す。</p>
      </div>
      <div class="setup-step">
        <p class="step-title">Step 3: 作品のファイルを分ける</p>
        <p style="font-size:0.95rem">使うほうのひな形を開き、「ファイル」→「名前を付けて保存」で、保存先が <strong>project</strong> フォルダになっていることを確かめて <code>game.py</code>（名前は自由。最後の <code>.py</code> は必ず付ける）として保存する。
        以後は <code>game.py</code> を書き換えていく。ひな形は残しておけば、いつでも動く状態に戻れる。</p>
      </div>
    </div>"""

IDEAS_1 = [
    "MAP を自分の職場や店の間取りにする（コンビニのバックヤード・病院の病棟・駅の構内）。記号を増やし、COST と COLOR に時間と色を足す",
    "フォークリフトや人を動かし、ロボットが1秒ごとに道を計算し直してよける。ゲームにするなら、警備ロボットから逃げる形にもできる（見本の警備ロボットの性能テスト）",
    "火事の場所を決めて、全員が出口まで逃げる最短の道を示す（避難誘導）。調べたマスの数を色で塗って、2つの探索の広がり方を見せる",
]
IDEAS_2 = [
    "SPOTS を自分の仕事の訪問先（取引先・店舗・設備・介護の訪問先）にする",
    "距離を「移動の分＋荷おろしの分」に変える。時間指定の配達や「最初にここへ行く」などの条件を足す",
    "プレイヤーがクリックでルートを作り、貪欲法・bitDP の長さと勝負する（見本の配送ルートプランナー）",
]


def ideas(items):
    return "\n".join(f"          <li>{t}</li>" for t in items)


templates = f"""    <p style="margin-bottom:1.5rem">
      ゼロから作るのは大変なので、<strong>出発点のひな形を2つ</strong>用意しました。
      見本デモの2作品と同じ形の問題です。作りたい作品に近いほうを選び、★ の部分を書き換えて広げていきます。
      どちらにも当てはまらない作品なら、これまでの回の演習のコードを出発点にしてもかまいません。
    </p>

{TEMPLATE_HOWTO}

{keywords([
    ("ひな形", "template", "書き換えて使うための下書き。動く状態から始めるので、こわれたらすぐに気づける。"),
    ("イベント", "event", "クリック・キー入力など、窓で起きたできごと。pygame は event.wait() で1つずつ受けとる。"),
    ("調べたマス・調べる数", "─", "答えが出るまでに、アルゴリズムが取り出して調べたマスや状態の数。少ないほど手間が少ない。2つのやり方の手間を比べるのに使える。"),
    ("came_from", "─", "「そのマスにはどこから来たか」のメモ。行き先から逆にたどると道になる（第2回・第6回と同じ）。"),
    ("LLM", "large language model", "ChatGPT・Claude・Gemini などの、文章で頼むとコードを書いてくれる AI。"),
])}

    <div class="card example">
      <div class="card-header">
        <span class="tag tag-example">ひな形 1</span>
        <h3>マス目の地図で、クリックした所までの最短の道を描く（幅優先探索・ダイクストラ法）</h3>
      </div>
      <p>地図の上を<strong>左クリックすると行き先</strong>が変わり、そこまでの道が描かれます。
      <strong>右クリックで壁</strong>を置けます（もう一度右クリックすると消えて平地になる。行き先を壁にすると「たどり着けない」と出る）。キー <strong>1</strong> と <strong>2</strong> で、
      幅優先探索（マスの数が最少）とダイクストラ法（時間の合計が最少）を切り替えます。</p>
{code("AL2-11-ex1.py")}
{run("a11_ex1_result.png",
     "同じ行き先でも、幅優先探索は<strong>19マス・31秒</strong>、ダイクストラ法は<strong>23マス・23秒</strong>でした。"
     "幅優先探索はマスの数だけを見るので、時間のかかる荷おろし場（^）をまっすぐ通ります。"
     "ダイクストラ法は遠回りしてでも、時間の合計が少ない道を選びます。この「ちがい」を見せられるのが比べられる作品です。"
     "地図の ~ は人が作業中の混雑エリア、^ は台車の多い荷おろし場、# は棚です。",
     "a11_ex1_window.png", "開いた窓（起動したところ）")}
      <div class="concept-box" style="margin-top:1rem">
        <h4>どこでアルゴリズムが動いているか</h4>
        <p style="font-size:0.95rem;margin:0">
          <code>bfs</code> 関数（キュー <code>deque</code> と <code>popleft</code>）と <code>dijkstra</code> 関数（<code>heapq</code>）。
          クリックやキー入力のたびに <code>solve</code> が呼ばれ、その中でどちらかが動く。
          展示ではこの2つの関数を指して説明する。</p>
      </div>
      <div class="setup-step">
        <p class="step-title">広げ方の例</p>
        <ol>
{ideas(IDEAS_1)}
        </ol>
      </div>
    </div>

    <div class="card example">
      <div class="card-header">
        <span class="tag tag-example">ひな形 2</span>
        <h3>地点をすべて回って戻るルートを描く（貪欲法・bitDP）</h3>
      </div>
      <p>窓を<strong>左クリックすると地点が増え</strong>、<strong>右クリックでいちばん近い地点が消えます</strong>。
      キー <strong>1</strong> と <strong>2</strong> で、貪欲法と bitDP のルートを切り替えます。地点は16か所まで置けます。</p>
{code("AL2-11-ex2.py")}
{run("a11_ex2_result.png",
     "8か所で、貪欲法は<strong>47.3</strong>、bitDP は<strong>44.8</strong>でした（約5%の差）。"
     "貪欲法は近い順に進むので、最後に商店街の薬局から配送センターまで長く戻っています。"
     "bitDP は全部の回り方の中でいちばん短い一周です。クリックで地点を16か所まで増やすと、bitDP の計算は約0.4秒かかり（貪欲法はほぼ0秒）、地点を1つ足すたびに約2倍になります。"
     "計算時間はパソコンによって変わります。",
     "a11_ex2_window.png", "開いた窓（起動したところ）")}
      <div class="concept-box" style="margin-top:1rem">
        <h4>どこでアルゴリズムが動いているか</h4>
        <p style="font-size:0.95rem;margin:0">
          <code>greedy</code> 関数（いちばん近い地点を <code>min</code> で選ぶ）と <code>bit_dp</code> 関数（表 <code>table</code> を埋める）。
          地点を足す・消す・キーを押すたびに <code>solve</code> が呼ばれ、<code>time.perf_counter</code> で計算時間も測る。</p>
      </div>
      <div class="setup-step">
        <p class="step-title">広げ方の例</p>
        <ol>
{ideas(IDEAS_2)}
        </ol>
      </div>
    </div>"""


# ────────────────────────────────────────────────────────────
# 5. LLM の使い方
# ────────────────────────────────────────────────────────────
PROMPTS = [
    ("地図を自分の職場にする",
     "（game.py のコードを貼って）この MAP をコンビニのバックヤードの地図にしたい。記号 D をドアとして足し、通るのに2秒、色は茶色にして。ほかの部分は変えないで。"),
    ("仕事の場面を1つ足す",
     "フォークリフトを1台足したい。フォークリフトは2秒ごとに通路を1マス往復する。ロボットはフォークリフトのいるマスを通れないものとして、dijkstra 関数で道を計算し直す。"),
    ("エラーを直す",
     "動かしたら次のエラーが出た。（ターミナルの赤い文を全部貼る）どの行が原因で、どう直せばいいか、理由も教えて。"),
]


def prompt_rows():
    return "\n".join(f"        <tr><td><strong>{t}</strong></td><td>{p}</td></tr>" for t, p in PROMPTS)


llm = f"""    <p style="margin-bottom:1.2rem">
      自由制作では LLM を使ってかまいません。うまく使うコツは<strong>「一度に全部を頼まない」</strong>ことです。
      「〇〇のゲームを作って」と丸ごと頼むと、長くて読めないコードが返ってきて、こわれたときに直せなくなります。
    </p>

    <div class="concept-box">
      <h4>小さく頼む例（ひな形をもとに、1回に1つだけ頼む）</h4>
      <table>
        <tr><th>やりたいこと</th><th>頼み方の例</th></tr>
{prompt_rows()}
      </table>
    </div>

    <div class="concept-box">
      <h4>使うときの4つの約束</h4>
      <ol style="padding-left:1.5rem;font-size:0.95rem;line-height:2;color:#ccc">
        <li><strong>1回に1つ</strong>だけ頼み、<strong>動かして確かめてから</strong>次を頼む</li>
        <li>うまく動いたら、ファイルをコピーして残す（<code>game_v1.py</code>、<code>game_v2.py</code>…）。こわれたら戻れる</li>
        <li>アルゴリズムの関数（<code>bfs</code>・<code>dijkstra</code>・<code>greedy</code>・<code>bit_dp</code> など）は<strong>自分で読んで</strong>、何をしているか1行で言えるようにする。分からなければ「この関数を1行ずつ説明して」と頼む</li>
        <li>展示発表では「<strong>アルゴリズムが動いているのはどの関数か</strong>」「<strong>もう1つのやり方と比べるとどうちがうか</strong>」を聞かれる。答えられるかを毎回たしかめる</li>
      </ol>
    </div>"""


# ────────────────────────────────────────────────────────────
# 6. 提出（企画スライド）と評価
# ────────────────────────────────────────────────────────────
ITEMS = [
    ("作品の名前とテーマ", "どんな仕事の、どんな場面で使うアプリか（ゲームにする人はどんなゲームか）（1〜2行）"),
    ("使うアルゴリズムと、使う場所", "例: 「搬送ロボットが棚までの道を、ダイクストラ法で計算する」。あわせて、比べるもう1つのアルゴリズム（例: 幅優先探索）と、何を比べるか（道の長さ・時間・調べたマスの数など）も書く"),
    ("画面のラフ", "完成したときの画面を、図形（四角・丸・矢印・テキストボックス）で描く。どこにアルゴリズムの結果が出るかに印を付ける"),
    ("ひな形を動かした画面", "ひな形の <code>TITLE</code> を自分の作品名に書き換え、MAP（ひな形1）か SPOTS（ひな形2）を少しでも自分のものに変えて実行した窓のスクリーンショット"),
    ("これからの計画", "第12回・第13回・第14回にそれぞれ何をするか（1行ずつ）"),
]


def item_rows():
    return "\n".join(f"          <li><strong>{t}</strong>: {d}</li>" for t, d in ITEMS)


submit = f"""    <p style="margin-bottom:1.2rem">
      今回は<strong>企画スライド</strong>を1枚作って提出します。
      第12・13回は、毎回「進み具合スライド」を1枚出します（中身は各回のページで示します）。第14回は提出物はありません。
    </p>

    <div class="card standard">
      <div class="card-header">
        <span class="tag tag-standard">企画スライド</span>
        <h3>作品の企画を1枚にまとめる</h3>
      </div>
      <div class="setup-step">
        <p class="step-title">スライドに入れる5つ</p>
        <ol>
{item_rows()}
        </ol>
      </div>
{fig_slide_layout()}
      <div class="concept-box" style="margin-top:1rem">
        <h4>窓のスクリーンショットの撮り方</h4>
        <table>
          <tr><th>PC</th><th>やり方</th></tr>
          <tr><td>Windows</td><td><strong>Windows キー＋Shift＋S</strong> → 窓のまわりをドラッグで囲む → Googleスライドで Ctrl+V で貼る</td></tr>
          <tr><td>Mac</td><td><strong>Command＋Shift＋4</strong> → <strong>スペース</strong>キー → 窓をクリック（デスクトップに画像ができる）→ スライドにドラッグして貼る</td></tr>
        </table>
        <p style="font-size:0.9rem;color:#888;margin-top:0.6rem">第10回までの標準課題では、窓のスクリーンショットを貼るのは不可でした。
        自由制作の回からは、<strong>自分のプログラムの窓に限って貼ってよい</strong>に変わります。授業ページの図・AI が作った画像は今までどおり不可です。</p>
      </div>
      <div class="concept-box" style="margin-top:1rem">
        <h4>課題要件（満点の条件）</h4>
        <ol style="padding-left:1.5rem;font-size:0.95rem;line-height:1.9;color:#ccc;margin:0">
          <li>5つがすべて1枚に入っている（文章の行数の制限はない。1枚に収まればよい）</li>
          <li>②に後期の6つのアルゴリズムのうち2つ（使う1つと、比べるもう1つ）と、何を比べるかが書かれている</li>
          <li>③のラフが図形で描かれている（手描きの写真・AI が作った画像は不可）</li>
          <li>④の窓の題名が<strong>自分の作品名</strong>に書き換わり、地図か地点が自分のものに変わっている</li>
        </ol>
        <p style="font-size:0.9rem;color:#888;margin-top:0.6rem">ひな形を使わずに、これまでの演習のコードから始める人は、④にそのコードの題名を自分の作品名に変えて動かした画面を貼る。</p>
      </div>
    </div>

    <div class="card" style="border-left:4px solid #FFB800">
      <div class="card-header">
        <span class="tag tag-advanced">提出まとめ</span>
        <h3>提出のしかた</h3>
      </div>
      <ol style="padding-left:1.5rem;font-size:0.95rem;line-height:2;color:#ccc">
        <li>Googleスライドを新しく作る（ファイル名は「AL2 第11回 学籍番号 名前」）</li>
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
      <p style="font-size:0.9rem;color:#888;margin-top:0.6rem">今回から第14回まで発展課題はありません。成績は今までどおり15回の平均です。</p>
    </div>

    <div class="concept-box">
      <h4>予告: 第15回（1月13日）の展示発表会</h4>
      <p style="font-size:0.95rem">
        <strong>展示式</strong>で行います。各自のPCで作品を動かしておき、教室を回ってお互いの作品を触り合います。
        見に来た人には、次の3つを短く説明します。</p>
      <ol style="padding-left:1.5rem;font-size:0.95rem;line-height:2;color:#ccc">
        <li>どんな作品か（遊んでもらいながら）</li>
        <li>どこでアルゴリズムが動いているか（コードの関数を指して）</li>
        <li>2つのやり方を比べると、どうちがうか</li>
      </ol>
      <p style="font-size:0.9rem;color:#888">詳細なやり方と評価のしかたは、第14回のページで示します。</p>
    </div>"""


# ────────────────────────────────────────────────────────────
NAV = [
    "提出 #sec-submission",
    "自由制作とは #sec-explanation",
    "見本 #sec-demo",
    "テーマ #sec-theme",
    "ひな形 #sec-examples",
    "LLM #sec-llm",
    "企画スライド #sec-submit nav-assignment",
]

body = "\n".join([
    submission,
    section("sec-explanation", "1", "今日から自由制作", intro),
    section("sec-demo", "2", "見本の作品を触る", demo),
    section("sec-theme", "3", "テーマの決め方", themes),
    section("sec-examples", "4", "出発点のひな形", templates),
    section("sec-llm", "5", "LLM を使うときのコツ", llm, color=BLUE),
    section("sec-submit", "6", "企画スライドの提出と評価", submit, color=AMBER),
])

write(WEEK, NAV, body)
