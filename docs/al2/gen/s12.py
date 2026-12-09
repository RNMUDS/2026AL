# -*- coding: utf-8 -*-
"""第12回: 自由制作（2）アルゴリズムを作品の中で動かす の本文を組み立てる。
新しい例はタスク管理（src/AL2-12-ex1.py）: やるべきタスクを「回る地点」と見て、貪欲法と bitDP で順番を決める。
提出は進み具合スライド1枚（要件を満たせば100点）。"""
from common import AMBER, BLUE, code, keywords, run, section, write
from s11_parts import fig_schedule
from s12_parts import EX, TASKS, facts, fig_meeting_tree, fig_progress_layout, fig_task_graph, fig_two_days, meeting

WEEK = "12"
F = facts()
SW = EX["SWITCH_MINUTES"]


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
        <a class="sub-item" href="#sec-submit"><span class="sub-count">100点</span><span class="tag tag-standard">進み具合スライド</span>自分のデータでアルゴリズムが動いた画面・動いている関数・今日できたこと・次回やることを1枚にまとめる</a>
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
    ("自分のデータを書く", "ひな形の MAP や SPOTS（または自分で決めたデータ）を、自分のテーマのものに書き換える"),
    ("中心のアルゴリズムが動く", "作品の中心になる関数（<code>bfs</code>・<code>dijkstra</code>・<code>greedy</code>・<code>bit_dp</code> など）が、そのデータで答えを出す"),
    ("答えが正しそうか確かめる", "小さいデータで、自分の目や手計算で「たしかにこれが最短・最少だ」と言える"),
]


def goal_rows():
    return "\n".join(f"        <tr><td><strong>{i}. {t}</strong></td><td>{d}</td></tr>"
                     for i, (t, d) in enumerate(GOALS, 1))


intro = f"""    <p style="font-size:1.05rem;margin-bottom:1.5rem">
      第11回で作品のテーマを決め、ひな形を動かしました。今日は、<strong>自分のテーマのデータで、アルゴリズムが答えを出すところまで</strong>を動かします。
      画面の見た目や比べる仕組みは第13回で整えるので、今日は見た目が地味でもかまいません。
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
      <strong>「自分のテーマは、ひな形のどちらにも合わない」と感じている人へ。</strong>
      仕事の多くは、見方を変えると「道をさがす」か「回る順番を決める」問題になります。
      次の章では、その例として<strong>タスク管理</strong>を「回る順番」の問題にしてみせます。
    </div>"""


# ────────────────────────────────────────────────────────────
# 2. 新しい例: タスク管理
# ────────────────────────────────────────────────────────────
MAPPING = [
    ("回るもの", "訪問先（駅前ビル・市役所…）", "今日のタスク（見積書・定例会議…）"),
    ("最初にいる所", "配送センター（0番）", "始業のタスク（0番: メールを読む）"),
    ("2つの間のコスト", "地点の間の距離", "前のタスクを終えて次を始めるまでの時間（歩く分＋頭の切り替えの分）"),
    ("小さくしたいもの", "ルートの長さの合計", "移動と切り替えの時間の合計（＝早く仕事が終わる）"),
    ("最後", "配送センターに戻る", "戻らない（最後のタスクで1日が終わる）"),
]


def mapping_rows():
    return "\n".join(f"        <tr><td><strong>{a}</strong></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in MAPPING)


tasks_intro = f"""    <p style="margin-bottom:1.2rem">
      会社では、1日にたくさんのタスク（やるべき仕事）をこなします。
      見積書を作る、会議に出る、倉庫で在庫を数える、経理部に書類を出す……。
      やることの量は同じでも、<strong>やる順番</strong>によって、歩く時間や「頭の切り替え」の時間が変わります。
      例えば自席・倉庫・自席・倉庫と行ったり来たりすれば歩く時間がふえ、
      書類・会議・書類・会議と種類を行ったり来たりすれば、そのたびに頭を切り替える時間がかかります。
    </p>

{fig_two_days()}

    <p style="margin:1.2rem 0">
      上の図は、今日の例の{F['n']}個のタスクを2通りの順番でやったときの1日です。
      TASKS に書いた順のままだと移動と切り替えが合計<strong>{F['written']['change']}分</strong>、
      bitDP が選んだ順なら<strong>{F['dp']['change']}分</strong>で、
      仕事が<strong>{F['written']['change'] - F['dp']['change']}分早く</strong>終わります。
      この「いちばん良い順番」を探す問題は、第8〜10回の<strong>巡回セールスマン問題と同じ形</strong>です。
      タスクを「回る地点」、切り替えの時間を「地点の間の距離」と見れば、同じアルゴリズムがそのまま使えます。
    </p>

{fig_task_graph()}

    <div class="concept-box">
      <h4>配送ルート（第11回のひな形2）と、タスク管理の対応</h4>
      <table>
        <tr><th>問題の部品</th><th>配送ルート</th><th>タスク管理</th></tr>
{mapping_rows()}
      </table>
      <p style="font-size:0.95rem;margin-top:0.6rem">
        このように、<strong>何が「地点」で、何が「距離」か</strong>を決められれば、どんな仕事でもアルゴリズムが使えます。
        「距離」は長さでなくてよく、時間・お金・手間など、<strong>小さいほうがうれしい数</strong>なら何でもかまいません。</p>
    </div>

    <div class="note-warn">
      <strong>この図は、考え方を見せるためにかなり単純にしたものです。</strong>
      実際の仕事では、やることが最初から全部見えているとは限らず、「資料は数字を集めてから」のような順番の決まりもあります。
      そうした現実に近い形は、4章の<strong>例2（定例会議のまわりのタスク）</strong>で扱います。
    </div>

{keywords([
    ("タスク", "task", "やるべき仕事の1つ1つ。今日の例では (名前, 場所, 仕事の種類, 作業にかかる分) の4つで表す。"),
    ("切り替えの時間", "─", "前のタスクを終えてから次のタスクを始めるまでの時間。今日の例では「歩く分＋頭の切り替えの分」。"
     "配送ルートの「地点の間の距離」にあたる。"),
    ("頭の切り替え", "─", f"仕事の種類（メール・書類・会議など）が変わるときに、気持ちと準備を切り替える時間。今日の例では{SW}分とした。"),
    ("洗い出し", "─", "やるべきタスクを、もれなく書き出すこと。例2では、深さ優先探索で「考えると見つかるタスク」を奥までたどる。"),
    ("先にやること", "─", "そのタスクを始める前に、終わっていないといけないタスク。例2の AFTER に書く。"),
    ("巡回セールスマン問題", "─", "すべての地点を1回ずつ回るとき、合計がいちばん小さい順番を探す問題（第8〜10回）。"),
])}"""


# ────────────────────────────────────────────────────────────
# 3. 例のプログラム
# ────────────────────────────────────────────────────────────
HOWTO = """    <div class="setup-step">
      <p class="step-title">保存して動かす（第11回と同じ project フォルダで）</p>
      <ol>
        <li>VS Code で <strong>AL2/project</strong> フォルダを開き、新しいファイル <code>AL2-12-ex1.py</code> を作る</li>
        <li>下のコードブロック右上の <strong>コピー</strong>ボタンを押し、貼り付けて保存（Ctrl+S / Cmd+S）</li>
        <li>右上の <strong>▷</strong> を押す。ターミナルに結果が出て、画面が開く（画面が見えないときはタスクバーや Dock から前に出す）</li>
        <li>画面でキー <strong>1</strong> と <strong>2</strong> を押して、貪欲法と bitDP の予定表を見比べる。予定の行をクリックするとそのタスクを「今日はやらない」にでき、<strong>R</strong> で全部もどる</li>
      </ol>
    </div>"""

IDEAS = [
    "TASKS を自分のアルバイト先や、就きたい仕事の1日のタスクにする（PLACES もその職場の場所にする）",
    "「定例会議は11時から」のように、時刻が決まっているタスクを足す（見本デモの配送ルートプランナーの「むずかしい」は、時間帯つきの bitDP で解いている）",
    "締切や大事さを足し、「締切に間に合わないタスクの数」も表に出す",
    "自分のテーマが配送や点検なら、TASKS を訪問先に、場所を地図に変えるだけで、そのまま自分の作品の計算部分として使える",
]


def idea_rows():
    return "\n".join(f"          <li>{t}</li>" for t in IDEAS)


change_example = EX["change_time"](TASKS[1], TASKS[3]), EX["change_time"](TASKS[0], TASKS[2])

program = f"""    <p style="margin-bottom:1.5rem">
      タスク管理を、第11回のひな形2（配送ルート）とほとんど同じ形のプログラムにしました。
      アルゴリズムの関数 <code>greedy</code> と <code>bit_dp</code> のしくみは、ひな形2と同じです（変数の名前をタスク向けに変えただけ）。
      ちがいは、「2つの間のコスト」を計算する関数と、「最初の地点に戻らない」ことの2つです。
    </p>

    <div class="card example">
      <div class="card-header">
        <span class="tag tag-example">例1</span>
        <h3>今日のタスクを、移動と切り替えが少ない順番に並べる（貪欲法・bitDP）</h3>
      </div>
{HOWTO}
{code("AL2-12-ex1.py")}
{run("a12_ex1_result.png",
     f"貪欲法は切り替えが<strong>{F['greedy']['change']}分</strong>（{F['greedy']['end']}に終わる）、"
     f"bitDP は<strong>{F['dp']['change']}分</strong>（{F['dp']['end']}に終わる）でした。"
     "貪欲法は「いま、いちばん早く始められるタスク」を選び続けるので、初めは近い仕事を続けてよい調子ですが、"
     "後半に経理部から自席へ戻り（+14分）、会議室（+15分）、倉庫（+15分）と遠くまで歩くことになります。"
     "bitDP は自席 → コピー機 → 経理部 → 倉庫 → 会議室と1筆書きのように回り、全部の順番の中でいちばん少ない合計を選びます。"
     "画面の左は会社の地図（線が歩いた道すじ、数字が何番目のタスクか）、右は時刻つきの予定表です。予定の左の「+○分」が移動と切り替えの時間です。",
     "a12_ex1_window.png", "開いた画面（起動したところ。貪欲法の予定表）")}
      <div class="concept-box" style="margin-top:1rem">
        <h4>どこでアルゴリズムが動いているか</h4>
        <p style="font-size:0.95rem;margin:0">
          <code>greedy</code> 関数（いちばん早く始められるタスクを <code>min</code> で選ぶ）と
          <code>bit_dp</code> 関数（「終えたタスクの集合」と「最後に終えたタスク」ごとに、切り替えの合計の最小を表 <code>table</code> に書く）。
          キーを押す・タスクを消すたびに <code>solve</code> が呼ばれ、その中でどちらかが動く。</p>
      </div>
      <div class="concept-box" style="margin-top:1rem">
        <h4>「距離」を決めている関数 change_time</h4>
        <p style="font-size:0.95rem">配送ルートの <code>distance</code> にあたるのが <code>change_time(a, b)</code> です。
          「タスク a を終えてからタスク b を始めるまで」を、次の2つの和にしています。</p>
        <table>
          <tr><th>部分</th><th>計算</th><th>例</th></tr>
          <tr><td><strong>歩く分</strong></td><td>2つの場所の横の差＋縦の差（廊下を縦と横に歩くので）</td>
            <td>見積書を作る（自席 (0, 0)）→ 会議の資料を印刷（コピー機 (2, 2)）: 2＋2＝4分。種類はどちらも「書類」なので切り替えは0分。合計 <strong>{change_example[0]}分</strong></td></tr>
          <tr><td><strong>頭の切り替えの分</strong></td><td>仕事の種類がちがえば <code>SWITCH_MINUTES</code>（{SW}分）、同じなら0分</td>
            <td>メールを読む → 売上をまとめる: どちらも自席なので歩くのは0分。種類が「メール」→「集計」と変わるので{SW}分。合計 <strong>{change_example[1]}分</strong></td></tr>
        </table>
        <p style="font-size:0.9rem;color:#888;margin-top:0.6rem">自分の作品の「距離」を決めるときも、このように<strong>1つの関数</strong>にまとめておくと、
          あとで「荷おろしの時間を足す」「料金で比べる」などに変えるときに、そこだけ直せば済みます。</p>
      </div>
      <div class="concept-box" style="margin-top:1rem">
        <h4>ひな形2から変えた2か所（「戻らない」ための変更）</h4>
        <table>
          <tr><th>関数</th><th>ひな形2（配送ルート）</th><th>今日の例（タスク管理）</th></tr>
          <tr><td><code>greedy</code></td><td><code>return route + [0]</code>（最後に0番へ戻る）</td><td><code>return order</code>（戻らない）</td></tr>
          <tr><td><code>bit_dp</code></td><td>最後のタスクを選ぶとき、<code>table[full][j]</code> に「0番へ戻る距離」を足す</td><td><code>table[full][j]</code> だけで選ぶ</td></tr>
        </table>
      </div>
      <div class="setup-step">
        <p class="step-title">広げ方の例</p>
        <ol>
{idea_rows()}
        </ol>
      </div>
    </div>"""


# ────────────────────────────────────────────────────────────
# 4. 例2: 定例会議のまわりのタスク（現実に近い形）
# ────────────────────────────────────────────────────────────
M = meeting()

DIFF = [
    ("タスク", "最初から全部見えている（TASKS に11個）",
     f"最初は「定例会議」の1つしか見えていない。<strong>考えるたびに見つかり</strong>、全部で{M['n']}個になる"),
    ("探す作業", "なし", f"「何が要るか考える」も時間のかかるタスク（{M['think']}個）として予定に入る"),
    ("順番の決まり", "なし（どの順でもよい）", "<strong>先にやること</strong>がある（資料は数字を集めてから、議事録は会議のあと…）"),
    ("使うアルゴリズム", "貪欲法・bitDP", "<strong>深さ優先探索</strong>で洗い出し → 貪欲法・bitDP で順番"),
]


def diff_rows():
    return "\n".join(f"        <tr><td><strong>{a}</strong></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in DIFF)


IDEAS2 = [
    "自分の仕事やアルバイトの「1行の予定」（イベントの準備、新商品の入荷、引っ越しなど）を FIRST にして、FIND と AFTER を書く",
    "「定例会議は13時ちょうどに始まる」のように、時刻が決まっているタスクを足す（間に合わない順番は選ばない）",
    "「返信が来るまで30分待つ」のように、待ち時間のある決まりを足す（待っている間にほかのタスクを進める）",
    "2人で分担する。どのタスクをどちらがやると、2人とも早く終わるかを比べる",
]


def idea2_rows():
    return "\n".join(f"          <li>{t}</li>" for t in IDEAS2)


meeting_sec = f"""    <p style="margin-bottom:1.2rem">
      例1では、やることが最初から全部分かっていました。でも実際の仕事はそうではありません。
      予定表に「定例会議」と1行だけ書いてあっても、そのまわりには
      <strong>参加者への連絡・会議室の予約・資料の準備・司会と書記の役割分担・議事録の作成と共有</strong>など、やることが山ほどあります。
      しかも、それらは最初から見えているわけではなく、「会議に何が要るか」を<strong>考えてはじめて見つかります</strong>。
      つまり、<strong>やることを探す作業さえも、時間のかかるタスク</strong>です。
    </p>

{fig_meeting_tree()}

    <div class="concept-box">
      <h4>例1と例2のちがい</h4>
      <table>
        <tr><th></th><th>例1（シンプルな形）</th><th>例2（現実に近い形）</th></tr>
{diff_rows()}
      </table>
    </div>

    <div class="card example">
      <div class="card-header">
        <span class="tag tag-example">例2</span>
        <h3>「定例会議」のまわりのタスクを洗い出し、先にやることを守って順番を決める（深さ優先探索・貪欲法・bitDP）</h3>
      </div>
      <div class="setup-step">
        <p class="step-title">保存して動かす</p>
        <ol>
          <li>例1と同じ <strong>project</strong> フォルダに、新しいファイル <code>AL2-12-ex2.py</code> を作り、下のコードを貼り付けて保存する</li>
          <li><strong>▷</strong> で実行する。ターミナルに洗い出した木と、2つの順番が出て、画面が開く</li>
          <li>画面でキー <strong>1</strong> と <strong>2</strong> を押して、貪欲法と bitDP の予定表を見比べる</li>
        </ol>
      </div>
{code("AL2-12-ex2.py")}
{run("a12_ex2_result.png",
     f"最初に見えていた1つのタスクから、深さ優先探索で<strong>{M['n']}個</strong>のタスクが見つかりました（うち{M['think']}個が「考える」タスク）。"
     f"見つけた順にそのままやると移動と切り替えは<strong>{M['found_order']['change']}分</strong>（{M['found_order']['end']}に終わる）、"
     f"貪欲法は<strong>{M['greedy']['change']}分</strong>（{M['greedy']['end']}）、"
     f"bitDP は<strong>{M['dp']['change']}分</strong>（{M['dp']['end']}）でした。"
     "bitDP は、最初に「考える」タスクを3つまとめて済ませ、自席の集計 → 倉庫 → 営業課と、歩く道すじと仕事の種類がそろうように並べています。"
     "どの順番も、先にやることの決まりは守っています。",
     "a12_ex2_window.png", "開いた画面（起動したところ。貪欲法の予定表）")}
      <div class="concept-box" style="margin-top:1rem">
        <h4>どこでアルゴリズムが動いているか</h4>
        <table>
          <tr><th>関数</th><th>アルゴリズム</th><th>していること</th></tr>
          <tr><td><code>walk</code></td><td>深さ優先探索</td>
            <td>FIND をたどり、「考える」タスクで見つかったタスクを、1つずつ奥まで調べる。<strong>やることを探す作業</strong>そのもの</td></tr>
          <tr><td><code>need_mask</code></td><td>ビット演算（第10回）</td>
            <td>タスクごとに「先に終わっていないといけないタスク」の集まりを、ビットの並びで表す。
              例えば「資料を作る」は、売上の数字・在庫の数・資料に何が要るか考える、の3つのけたが1</td></tr>
          <tr><td><code>greedy</code></td><td>貪欲法</td>
            <td>先にやることが全部終わっているタスクだけを候補にし、その中でいちばん早く始められるものを選ぶ</td></tr>
          <tr><td><code>bit_dp</code></td><td>bitDP</td>
            <td>例1の bit_dp に、<code>if needs[nxt] &amp; done != needs[nxt]: continue</code>（先にやることが終わっていなければ進まない）の<strong>1行を足しただけ</strong></td></tr>
        </table>
      </div>
      <div class="setup-step">
        <p class="step-title">広げ方の例</p>
        <ol>
{idea2_rows()}
        </ol>
      </div>
    </div>"""


# ────────────────────────────────────────────────────────────
# 5. 自分のテーマをデータにする
# ────────────────────────────────────────────────────────────
THEME_ROWS = [
    ("タスク管理（今日の例）", "タスク", "歩く分＋頭の切り替えの分", "貪欲法・bitDP"),
    ("営業・宅配・介護の訪問", "訪問先", "移動の分（＋訪問先での作業の分）", "貪欲法・bitDP"),
    ("工場の段取り替え", "作る製品", "機械の設定を変える分", "貪欲法・bitDP"),
    ("店の品出し・倉庫のピッキング", "棚", "棚から棚へ歩く分", "貪欲法・bitDP"),
    ("倉庫の搬送ロボット・避難誘導", "マス（1文字＝1マス）", "そのマスを通るのにかかる秒（COST）", "幅優先探索・ダイクストラ法"),
    ("駅や病院の構内案内", "通路の分かれ目", "分かれ目の間を歩く分", "幅優先探索・ダイクストラ法"),
]


def theme_rows():
    return "\n".join(f"        <tr><td><strong>{a}</strong></td><td>{b}</td><td>{c}</td><td>{d}</td></tr>"
                     for a, b, c, d in THEME_ROWS)


TROUBLES = [
    ("<code>KeyError: '会議室 '</code> など", "場所や記号の名前が、辞書（PLACES・COST）に書いた名前と1文字でもちがう（空白・全角/半角も）",
     "エラーに出た名前をコピーして、辞書の側と見比べる。今日の例では、場所の名前の書きまちがいなら <code>check</code> 関数が直し方を表示する"),
    ("<code>IndexError</code>（地図）", "MAP の行ごとに文字数がちがう", "全部の行を同じ文字数にそろえる（等幅で見ると分かりやすい）"),
    ("bitDP がいつまでも終わらない", "地点が多すぎる（17か所以上）。1つ足すたびに計算は約2倍", "16か所以下にする。それより多いなら、bitDP ではなく貪欲法を中心にし、少ない地点で bitDP と比べる"),
    ("「たどり着けない」と出る", "壁（# や None）で、行き先が囲まれている", "地図を印刷するつもりで眺め、通路がつながっているかを確かめる"),
    ("答えが「なんだか変」", "距離の計算や記号の時間がまちがっている", "地点を3〜4か所に減らして実行し、自分で考えた最短と同じかを確かめる"),
]


def trouble_rows():
    return "\n".join(f"        <tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in TROUBLES)


PROMPTS = [
    ("自分のデータに変える",
     "（コードを貼って）この TASKS と PLACES を、コンビニの夜勤の仕事（品出し・レジ・清掃・発注など10個）に書き換えて。関数は変えないで。"),
    ("距離の決め方を変える",
     "change_time に「重い荷物を運ぶタスクのあとは、休けいとして5分足す」を加えたい。ほかの関数は変えないで。"),
    ("正しいか確かめる",
     "bit_dp の答えが本当に最小かを確かめたい。itertools.permutations で全部の順番を調べ、合計が同じになるかを表示するコードを、別の関数として書いて。"),
]


def prompt_rows():
    return "\n".join(f"        <tr><td><strong>{t}</strong></td><td>{p}</td></tr>" for t, p in PROMPTS)


own_data = f"""    <p style="margin-bottom:1.2rem">
      自分の作品でも、今日の例と同じように<strong>「何が地点（またはマス）で、何が距離（またはかかる時間）か」</strong>を先に決めます。
      決めたら、紙に1行で書いてから、コードのデータを書き換えます。
    </p>

    <div class="concept-box">
      <h4>テーマごとの「地点」と「距離」の例</h4>
      <table>
        <tr><th>テーマ</th><th>地点（マス）にあたるもの</th><th>距離（コスト）にあたるもの</th><th>使えるアルゴリズム</th></tr>
{theme_rows()}
      </table>
    </div>

    <div class="concept-box">
      <h4>データを書き換える3つのステップ</h4>
      <ol style="padding-left:1.5rem;font-size:0.95rem;line-height:2;color:#ccc">
        <li><strong>小さく書く</strong>: まず地点を3〜4か所（地図なら5×5マスくらい）だけ書いて実行する。答えが自分の予想と同じかを確かめる</li>
        <li><strong>少しずつ増やす</strong>: 動いたら、地点やマスを本番の数まで増やす。1回増やすたびに ▷ で実行し、動いたらファイルをコピーして残す（<code>game_v2.py</code> など）</li>
        <li><strong>関数を1行で言う</strong>: 中心の関数について「<code>bit_dp</code> にタスクの一覧を入れると、切り替えが最少の順番が出てくる」のように、<strong>入るもの</strong>と<strong>出るもの</strong>を1行で言えるようにする（スライドの②になる）</li>
      </ol>
    </div>

    <div class="concept-box">
      <h4>よくあるつまずきと直し方（自分の作品全般。地図や壁の行は、マス目の地図を使う作品の場合）</h4>
      <table>
        <tr><th>出たもの</th><th>原因</th><th>直し方</th></tr>
{trouble_rows()}
      </table>
    </div>

    <div class="concept-box">
      <h4>LLM への頼み方の例（今日の段階）</h4>
      <table>
        <tr><th>やりたいこと</th><th>頼み方の例</th></tr>
{prompt_rows()}
      </table>
      <p style="font-size:0.9rem;color:#888;margin-top:0.6rem">第11回の約束どおり、1回に1つだけ頼み、動かして確かめてから次を頼みます。
        返ってきたアルゴリズムの関数は、自分で読んで「入るもの・出るもの」を言えるようにしておきます。</p>
    </div>"""


# ────────────────────────────────────────────────────────────
# 6. 提出（進み具合スライド）と評価
# ────────────────────────────────────────────────────────────
ITEMS = [
    ("自分のデータで動いた画面", "自分の作品のプログラムを実行した画面のスクリーンショット。画面の題名（TITLE）が自分の作品名になっていて、地図・地点・タスクなどのデータが自分のテーマのものになっていること"),
    ("動いている関数と、入るもの・出るもの", "中心のアルゴリズムの関数名と、それに何を入れると何が出てくるかを1〜2行で。例: 「<code>bit_dp(tasks)</code> にタスクの一覧を入れると、切り替えの時間が最少の順番が出る」"),
    ("今日できたこと・企画から変えた点", "第11回の企画スライドから進んだこと。テーマやアルゴリズムを変えた人は、何をなぜ変えたか"),
    ("第13回にやること", "比べるもう1つのアルゴリズムを入れる、画面を整える、など（1〜2行）"),
]


def item_rows():
    return "\n".join(f"          <li><strong>{t}</strong>: {d}</li>" for t, d in ITEMS)


submit = f"""    <p style="margin-bottom:1.2rem">
      今回は<strong>進み具合スライド</strong>を1枚作って提出します。
    </p>

    <div class="card standard">
      <div class="card-header">
        <span class="tag tag-standard">進み具合スライド</span>
        <h3>自分のデータでアルゴリズムが動いたところを1枚にまとめる</h3>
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
          <li>①の画面の題名が<strong>自分の作品名</strong>で、データが自分のテーマのものに変わっている（ひな形や今日の例のデータのままは不可）</li>
          <li>①の画面に、アルゴリズムが出した答え（道・ルート・順番など）が表示されている</li>
          <li>②に、後期の6つのアルゴリズムのどれが動いているかと、その関数名・入るもの・出るものが書かれている</li>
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
        <li>Googleスライドを新しく作る（ファイル名は「AL2 第12回 学籍番号 名前」）</li>
        <li><strong>ファイル → ダウンロード → PDFドキュメント</strong> でPDFに書き出す</li>
        <li>ManabaにPDFを提出する（締切は次回の授業が始まる時刻）</li>
      </ol>
    </div>

    <div class="concept-box" style="margin-top:1.5rem">
      <h4>配点（第11〜14回）</h4>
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
    "タスク管理の例 #sec-tasks",
    "例1 #sec-examples",
    "例2 会議のまわり #sec-meeting",
    "自分のデータ #sec-own",
    "進み具合スライド #sec-submit nav-assignment",
]

body = "\n".join([
    submission,
    section("sec-explanation", "1", "今日のゴール: 自分のデータでアルゴリズムを動かす", intro),
    section("sec-tasks", "2", "新しい例: タスク管理も「回る順番」の問題", tasks_intro),
    section("sec-examples", "3", "例1: 今日のタスクの順番を決める（シンプルな形）", program),
    section("sec-meeting", "4", "例2: 定例会議のまわりのタスクを洗い出す（現実に近い形）", meeting_sec),
    section("sec-own", "5", "自分のテーマをデータにする", own_data, color=BLUE),
    section("sec-submit", "6", "進み具合スライドの提出と評価", submit, color=AMBER),
])

write(WEEK, NAV, body)
