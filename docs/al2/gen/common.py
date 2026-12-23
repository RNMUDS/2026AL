"""授業ページ本文（parts/sNN.html）を組み立てるための共通部品。"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
from pyhl import highlight   # noqa: E402
from build import SESSIONS   # noqa: E402


def apply_blanks(src, items):
    """src の中の、items で指定された部分を ____ にして返す（行末に穴番号を付ける）。"""
    for i, b in enumerate(items, 1):
        pos = -1
        for _ in range(b["nth"] + 1):
            pos = src.index(b["find"], pos + 1)
        line_start = src.rfind("\n", 0, pos) + 1
        line_end = src.find("\n", pos)
        if line_end < 0:
            line_end = len(src)
        line = src[line_start:line_end]
        blanked = line.replace(b["answer"], "____", 1)
        if "#" in blanked:
            blanked = blanked.split("#")[0].rstrip()
        blanked = blanked + f"      # ← 穴{i}"
        src = src[:line_start] + blanked + src[line_end:]
    return src


FOLD_WEEKS = ("02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12", "14")     # コードを開閉できる箱に入れる回（第2回から）
COMMENTED_REF_WEEKS = ("04",)      # 参考のコードにもコメントを付け、★ の行を実践の穴のヒントにする回
CREATIVE_WEEKS = ("05", "06", "07", "08", "09", "10")      # 実践を穴埋めではなく、★ の部分を書き換えて作品を作る「クリエイティブ演習」にする回
# クリエイティブ演習の回の「参考と演習」の説明: (参考の中身と見方, 演習の中身, ★ で書き換える部分, 標準課題で使うもの)
CREATIVE_NOTES = {
    "05": ("第4回と同じ新宿の路線図）。コメントを読みながら動かし、窓でダイクストラ法の進み方を見る", "ディズニーランドの地図のひな形", "地図・題名・通行止め・回る順番・案内文",
           "演習1で作った自分の地図"),
    "06": ("heapq の使い方と、第5回と同じ新宿の路線図を heapq で解くもの）。コメントを読みながら動かし、窓で heapq の箱の中身の変わり方を見る", "ディズニーランドの待ち時間ボードと、第5回の地図を heapq で解き直すひな形",
           "待ち時間・お知らせ・ひとこと・地図・行き先・案内文", "演習1の自分の待ち時間ボードと、演習2の自分の地図"),
    "07": ("床コスト付きの迷路を幅優先探索とダイクストラ法で解いて比べるものと、すべてのマスへの最小の秒数を求めて速さを測るもの）。コメントを読みながら動かし、窓でマスが決まっていく順番を見る",
           "ディズニーランドの園内をマス目にした地図のひな形と、その地図の時間マップのひな形",
           "地図・記号の時間・題名・行き先・案内文・時間の区切り・広さ", "演習1と演習2の自分の園内マップ"),
    "08": ("5つの都市の距離の表を作るものと、全探索で最短ルートを求め、都市を増やしたときの時間を測るもの）。コメントを読みながら動かし、窓で表が埋まっていく順番と、全探索が順番を1つずつ試すようすを見る",
           "USJ で回りたい場所の「歩く時間の表」と、全部回ってエントランスへ戻るいちばん早い順番をさがすひな形",
           "題名・回りたい場所と位置・歩く速さ・最初に行きたい場所・案内文", "演習1と演習2の自分の USJ の回り方"),
    "09": ("5つの都市を貪欲法で回るものと、8つの都市で貪欲法と全探索を比べるもの）。コメントを読みながら動かし、窓で「いちばん近い都市」を1つずつえらぶようすと、2つのルートのちがいを見る",
           "ナガシマスパーランドで回りたい場所を貪欲法で回るひな形と、その回り方を全探索の答えと比べるひな形",
           "題名・回りたい場所と位置・歩く速さ・出発する場所・案内文", "演習1と演習2の自分のナガシマスパーランドの回り方"),
    "10": ("5つの都市の「回った集合」を数1つで表す練習と、5つの都市の最短ルートを bitDP で求めるもの）。コメントを読みながら動かし、窓で 1 と 0 のけたが変わるようすと、表が埋まっていく順番を見る",
           "ナガシマスパーランドの「行った場所のスタンプカード」を数1つで作るひな形と、第9回の自分の場所の本当にいちばん早い回り方を bitDP で求めるひな形",
           "題名・回りたい場所と位置・行った場所・次に行く場所・なぞの数・歩く速さ・案内文", "演習2の自分のナガシマスパーランドの回り方"),
}


def fold(pre, filename, src):
    """コードの <pre> を、見出しをクリックすると開閉できる箱（details）に入れる。最初は開いた状態。
    FOLD_WEEKS にない回のファイルは、そのまま返す。"""
    if not any(filename.startswith(f"AL2-{w}-") for w in FOLD_WEEKS):
        return pre
    lines = src.count("\n") + 1
    return (f'<details class="code-fold" open>\n'
            f'<summary><span class="fold-name">{filename}</span>'
            f'<span class="fold-meta">{lines}行</span><span class="fold-hint"></span></summary>\n'
            f'{pre}\n</details>')


def code(filename, label=None):
    """src/ に置いた Python ファイルを、色つきの <pre> ブロックに変換する。
    blanks.BLANKS に載っているファイルは、要になる行を ____ にして載せ、
    下にヒントと候補の表を付ける（答えは解答セクションに入る）。"""
    from blanks import BLANKS
    src = (HERE / "src" / filename).read_text(encoding="utf-8").rstrip("\n")
    label = label or ("Python ── " + filename)
    items = BLANKS.get(filename, [])
    src = apply_blanks(src, items)
    body = highlight(src).replace("____", '<span class="blank">____</span>')
    pre = fold(f'<pre data-blanks="{len(items)}"><span class="code-label">{label}</span>\n{body}</pre>', filename, src)
    if not items:
        return pre
    return pre + "\n" + blank_hints(filename, items)


def strip_comments(src):
    """# コメントを取り除いた「参考」用のコード。docstring は残す。空行が続く場合は1行にする。"""
    import io
    import tokenize
    cuts = {}   # 行番号 → コメントが始まる桁
    for tok in tokenize.generate_tokens(io.StringIO(src).readline):
        if tok.type == tokenize.COMMENT:
            cuts[tok.start[0]] = tok.start[1]
    out = []
    for i, line in enumerate(src.split("\n"), 1):
        if i in cuts:
            line = line[:cuts[i]].rstrip()
        out.append(line)
    text = "\n".join(out)
    while "\n\n\n" in text:
        text = text.replace("\n\n\n", "\n\n")
    return text.strip("\n")


def example_pair(filename, note, extra="", creative=None):
    """例題を「参考」と「実践」の2つで載せる。
    参考: src/XX-ref.py（コメントなしの完成コード。データは本文の説明と同じ）と、その実行結果
    実践: src/XX.py（データを変えた別問題。要の行が穴、丁寧なコメント付き）と、埋めたときの実行結果"""
    import re
    n = re.search(r"ex(\d)", filename).group(1)
    ref_name = filename.replace(".py", "-ref.py")
    ref_src = (HERE / "src" / ref_name).read_text(encoding="utf-8").rstrip("\n")
    stem = re.sub(r"^AL2-(\d+)-", r"a\1_", filename).replace(".py", "")
    ref_img = stem.replace("_ex", "_ex").rsplit("_", 1)[0] + "_" + stem.rsplit("_", 1)[1] + "-ref_result.png"
    prac_img = stem + "_result.png"
    uses_window = "show_window(" in ref_src         # pygame の窓を開く例題は、窓の画像も載せる
    win = (lambda img: img.replace("_result.png", "_window.png")) if uses_window else (lambda img: None)
    week = re.search(r"AL2-(\d+)-", filename).group(1)
    ref_desc = ("完成したコード。<strong>★ の行が実践の穴</strong>にあたるので、そのコメントを穴埋めのヒントにする。"
                if week in COMMENTED_REF_WEEKS else "完成したコード。コメントなしで全体の流れをつかむ。")
    if week in CREATIVE_WEEKS:
        ref_desc = "完成したコード。コメントを読みながら動かし、窓のアニメーションと見比べて進み方をつかむ。"
    ref_pre = (f'<p class="run-label">例題{n}（参考）── {ref_desc}'
               f'保存するなら <code>{ref_name}</code> の名前で</p>\n'
               + fold(f'<pre data-blanks="0"><span class="code-label">Python ── {ref_name}</span>\n{highlight(ref_src)}</pre>',
                      ref_name, ref_src) + "\n"
               + run(ref_img, note, win(ref_img)))
    if week in CREATIVE_WEEKS:
        prac = (f'<p class="run-label" style="margin-top:1.8rem">演習{n}（クリエイティブ）── '
                f'<code>{filename}</code> の名前で保存し、まずそのまま実行する。'
                f'次に <strong>★ の部分を書き換えて</strong>、自分の作品にする</p>\n'
                + (creative + "\n" if creative else "")
                + code(filename) + "\n"
                + run(prac_img, "書き換える前（ひな形のまま）の実行結果です。自分の地図や文に書き換えると、ターミナルも窓も変わります。",
                      win(prac_img)))
        return ref_pre + "\n" + (extra + "\n" if extra else "") + prac
    prac = (f'<p class="run-label" style="margin-top:1.8rem">例題{n}（実践）── 参考と同じ方法を<strong>別のデータ</strong>で。'
            f'要の行が ____ になっているので、コメントを読みながら埋めて、<code>{filename}</code> の名前で保存して実行する</p>\n'
            + code(filename) + "\n"
            + run(prac_img, "埋めて実行した結果が、この画像と同じになれば正解です。ちがうときは、どの穴がちがうかを考えて直してください。",
                  win(prac_img)))
    return ref_pre + "\n" + (extra + "\n" if extra else "") + prac


def _choices(filename, i, b):
    """答えとまちがい2つを、ファイル名と穴番号で決まる順に並べる（毎回同じ順になる）。"""
    import random
    options = [b["answer"]] + list(b["wrong"])
    random.Random(f"{filename}-{i}").shuffle(options)
    return options


def blank_hints(filename, items):
    import html as H
    rows = []
    for i, b in enumerate(items, 1):
        choices = "<br>".join(f"{'ABC'[k]}. <code>{H.escape(c)}</code>" for k, c in enumerate(_choices(filename, i, b)))
        rows.append(f'        <tr><td style="white-space:nowrap"><strong>穴{i}</strong></td><td>{b["hint"]}</td>'
                    f'<td style="white-space:nowrap">{choices}</td></tr>')
    return f"""      <div class="concept-box" style="margin-top:0.8rem">
      <h4>穴埋め（____ を埋めてから実行する）</h4>
      <table>
        <tr><th>穴</th><th>ヒント</th><th>候補（1つが正解）</th></tr>
{chr(10).join(rows)}
      </table>
      <p style="font-size:0.9rem;color:#888;margin-top:0.6rem">
        埋めたら保存して実行し、下の実行結果と同じになるか見比べる。ちがえば、どの穴がちがうかを考えて直す（上の「参考」のコードと見比べてもよい）。
        答えは次回の授業の時刻に、ページのいちばん下の「解答例」に出ます。</p>
    </div>"""


def blank_answers(week):
    """その回の穴埋めの答え一覧（解答セクション用）。"""
    import html as H
    from blanks import BLANKS
    rows = []
    for fname in sorted(BLANKS):
        if not fname.startswith(f"AL2-{week}-"):
            continue
        for i, b in enumerate(BLANKS[fname], 1):
            rows.append(f"          <tr><td><code>{fname}</code></td><td>穴{i}</td>"
                        f"<td><code>{H.escape(b['answer'])}</code></td></tr>")
    if not rows:
        return ("穴埋めの答え", "        <p>この回に穴埋めはありません。</p>")
    body = f"""        <table>
          <tr><th>ファイル</th><th>穴</th><th>答え</th></tr>
{chr(10).join(rows)}
        </table>"""
    return ("穴埋めの答え", body)


def plain(text, label):
    """Python 以外（ターミナル出力・フォルダ構成など）をそのまま <pre> に入れる。"""
    import html as H
    return f'<pre><span class="code-label">{label}</span>\n{H.escape(text.rstrip())}</pre>'


def run(img, note, window=None, window_label="開いた窓（最後まで進めたところ）"):
    """実行結果のキャプチャと、読み取り方の説明をまとめて出力する。
    window を渡すと、pygame の窓の画面（最後まで進めたところ）も並べる。"""
    win = (f"""
      <p class="run-label">▶ {window_label}</p>
      <div class="run-capture">
        <img src="images/{window}">
      </div>""" if window else "")
    label = "▶ 実行結果（ターミナル）" if window else "▶ 実行結果"
    return f"""      <p class="run-label">{label}</p>
      <div class="run-capture">
        <img src="images/{img}">
      </div>{win}
      <p class="run-note">{note}</p>"""


def card(tag_class, tag_label, title, body, border="example"):
    return f"""    <div class="card {border}">
      <div class="card-header">
        <span class="tag {tag_class}">{tag_label}</span>
        <h3>{title}</h3>
      </div>
{body}
    </div>"""


def example(n, title, body):
    return card("tag-example", f"例題 {n}", title, body, "example")


def standard(n, title, body):
    return card("tag-standard", f"標準課題 {n}", title, body, "standard")


def notion(text):
    return f'      <div class="slide-hint"><span><strong>図のヒント:</strong> {text}</span></div>'


def section(sid, num, title, body, color="#76B900"):
    return f"""
<section id="{sid}">
  <div class="container">
    <div class="section-header">
      <div class="section-num" style="background:{color}">{num}</div>
      <h2>{title}</h2>
    </div>
{body}
  </div>
</section>"""


def answers(items):
    """解答例セクション。items は (見出し, 本文HTML) の一覧。"""
    inner = "\n".join(
        f'      <div class="ans-item">\n        <h4>{h}</h4>\n{b}\n      </div>'
        for h, b in items)
    return f"""
<!-- ============ ANSWERS ============ -->
<section style="background:#0A0A0A" id="answers-section" data-release="{{{{RELEASE}}}}">
  <div class="container">
    <div class="section-header">
      <div class="section-num" style="background:#616161">解</div>
      <h2>解答例</h2>
    </div>

    <div id="answers-content">
{inner}
    </div>

  </div>
</section>"""


def _pair_note(no):
    """setup_guide の最後に付ける「参考と実践」の説明。"""
    ref_line = ("完成したコード。大事な行にコメントが付いていて、<strong>★ の行が実践の穴</strong>にあたる。まず読んで流れをつかみ、穴埋めのヒントにする"
                if no in COMMENTED_REF_WEEKS else "コメントなしの完成したコード。まず読んで、全体の流れをつかむ")
    if no in CREATIVE_WEEKS:
        ref, prac, stars, use = CREATIVE_NOTES[no]
        return f"""      <div class="note-warn">
        <strong>今回は「参考」と「クリエイティブ演習」の2つで載せてあります。</strong>
        <ol style="margin:0.4rem 0 0 1.2rem;padding:0;line-height:1.9">
          <li><strong>参考</strong>: 完成したコード（{ref}</li>
          <li><strong>クリエイティブ演習</strong>: {prac}。<strong>穴埋めはありません</strong>。
              そのまま動くので、まず実行してから、<strong>★ の付いた部分</strong>（{stars}）を自由に書き換えて、自分の作品にする</li>
        </ol>
        <p style="margin-top:0.5rem">ファイル名は、参考が <code>AL2-{no}-ex1-ref.py</code>（ref = reference、参考）、
        演習が <code>AL2-{no}-ex1.py</code> のように分けます（同じ名前にすると上書きされてしまうため）。
        標準課題で使うのは<strong>{use}</strong>です。
        書き換えたあとに動かなくなったら、ターミナルや窓に出る説明を読んで直します（各演習の「うまくいかないとき」の表も見る）。</p>
      </div>"""
    return f"""      <div class="note-warn">
        <strong>例題は「参考」と「実践」の2つで載せてあります。</strong>
        <ol style="margin:0.4rem 0 0 1.2rem;padding:0;line-height:1.9">
          <li><strong>参考</strong>: {ref_line}</li>
          <li><strong>実践</strong>: アルゴリズムの要になる行が <code>____</code>（穴）になっている。
              丁寧なコメントと、コードの下の「ヒント」「候補」を見て、<strong>自分で埋めてから</strong>実行する</li>
        </ol>
        <p style="margin-top:0.5rem">ファイル名は、参考が <code>AL2-{no}-ex1-ref.py</code>（ref = reference、参考）、
        実践が <code>AL2-{no}-ex1.py</code> のように分けます（同じ名前にすると上書きされてしまうため）。
        課題で使うのは<strong>実践</strong>のファイルです。
        実行結果がページの画像と同じになれば正解です。ちがえば、どの穴がちがうかを考えて直します。
        どうしても分からないときだけ、参考のコードと見比べてください。</p>
      </div>"""


def setup_guide(no, files):
    """VS Code でフォルダとファイルを用意する手順。no は "01" のような回番号。"""
    prev = f"No{int(no) - 1:02d}" if int(no) > 1 else None
    prev_line = (f'          &nbsp;&nbsp;&nbsp;&nbsp;├── {prev}/&nbsp;&nbsp;&nbsp;'
                 f'<span style="color:#555">← 前回のファイル</span><br>\n') if prev else ""
    filelist = ", ".join(f"<code>{f}</code>" for f in files)
    kind = "演習" if no in CREATIVE_WEEKS else "実践"
    return f"""    <div class="card" style="border-left:4px solid #76B900;margin-bottom:2rem">
      <div class="card-header">
        <span class="tag" style="background:#1a2e0a;color:#76B900">準備</span>
        <h3>VS Code でフォルダとファイルを用意する</h3>
      </div>

      <div class="setup-step">
        <p class="step-title">Step 1: 作業フォルダを作る</p>
        <ol>
          <li>デスクトップに <strong>AL2</strong> という名前のフォルダを作る（後期の授業ではずっと同じフォルダを使う）</li>
          <li>AL2 フォルダの中に <strong>No{no}</strong> という名前のフォルダを作る</li>
        </ol>
        <div class="tree">
          デスクトップ/<br>
          └── AL2/<br>
{prev_line}          &nbsp;&nbsp;&nbsp;&nbsp;└── <span style="color:#76B900;font-weight:600">No{no}/</span>&nbsp;&nbsp;&nbsp;<span style="color:#76B900">← 第{int(no)}回はここに保存</span>
        </div>
      </div>

      <div class="setup-step">
        <p class="step-title">Step 2: VS Code でフォルダを開く</p>
        <ol>
          <li><strong>Visual Studio Code</strong> を起動する</li>
          <li>メニューから <strong>「ファイル」→「フォルダーを開く」</strong>を選ぶ</li>
          <li>Step 1 で作った <strong>AL2/No{no}</strong> フォルダを選んで開く</li>
        </ol>
        <p style="color:#888;font-size:0.85rem;margin-top:0.5rem">左側のエクスプローラーに No{no} フォルダの中身が表示される（最初は空）。</p>
      </div>

      <div class="setup-step">
        <p class="step-title">Step 3: 例題ごとにファイルを作って実行する</p>
        <ol>
          <li>左側エクスプローラーの No{no} の横にある <strong>新しいファイルアイコン</strong>をクリック</li>
          <li>ファイル名を入力して Enter（例題1なら <code>{files[0]}</code>）</li>
          <li>例題のコードブロック右上の <strong>コピー</strong>ボタンをクリック</li>
          <li>VS Code の編集画面に <strong>貼り付ける</strong>（Ctrl+V / Cmd+V）</li>
          <li><strong>保存する</strong>（Ctrl+S / Cmd+S）</li>
          <li>右上の <strong>▷（再生ボタン）</strong>をクリックして実行する</li>
        </ol>
        <p style="color:#888;font-size:0.85rem;margin-top:0.5rem">今回作るファイル（{kind}）: {filelist}。参考のコードを保存するときは、名前の最後に <code>-ref</code> を付ける</p>
      </div>

{_pair_note(no)}
    </div>"""


def keywords(rows):
    body = "\n".join(
        f'        <tr><td><strong style="color:#76B900">{term}</strong></td>'
        f'<td>{desc}</td></tr>'
        for term, _reading, desc in rows)
    return f"""    <div class="concept-box" style="margin-bottom:1.5rem">
      <h4>今回のキーワード</h4>
      <table>
        <tr><th>用語</th><th>説明</th></tr>
{body}
      </table>
    </div>"""


def write(num, nav, body):
    nav_block = "<!--NAV\n" + "\n".join(nav) + "\n-->\n"
    out = HERE / "parts" / f"s{num}.html"
    out.write_text(nav_block + body, encoding="utf-8")
    print(f"wrote parts/s{num}.html ({out.stat().st_size:,} bytes)")


# ── 図を描くための共通部品 ────────────────────────────────
GREEN, AMBER, GRAY, RED, BLUE = "#76B900", "#FFB800", "#888888", "#FF5252", "#4FC3F7"


def fig(w, h, inner, dark=True):
    """SVG図を <div class="diagram-container"> で包んで返す。"""
    bg = ' style="background:#0A0A0A"' if dark else ""
    return (f'      <div class="diagram-container">\n'
            f'        <svg viewBox="0 0 {w} {h}" width="{w}" xmlns="http://www.w3.org/2000/svg"'
            f' font-family="Noto Sans JP, sans-serif"{bg}>\n{inner}\n        </svg>\n'
            f'      </div>')


def reveal(i, n, dur, hold=0.12):
    """i 番目の要素を順番に出す opacity アニメーション（出たあとは消えない）。"""
    a = (1 - hold) * i / n
    return (f'<animate attributeName="opacity" values="0;0;1;1" '
            f'keyTimes="0;{a:.3f};{min(a + 0.03, 0.999):.3f};1" dur="{dur}s" '
            f'repeatCount="indefinite" fill="freeze"/>')


def blink(a, b, dur):
    """割合 a〜b のあいだだけ表示するアニメーション。"""
    return (f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
            f'keyTimes="0;{a:.3f};{min(a+0.01,0.999):.3f};{max(b-0.01,a+0.02):.3f};{b:.3f};1" '
            f'dur="{dur}s" repeatCount="indefinite"/>')


def svg_text(x, y, text, fill="#E0E0E0", size=12, anchor="middle", weight=None, extra=""):
    w = f' font-weight="{weight}"' if weight else ""
    return (f'        <text x="{x}" y="{y}" text-anchor="{anchor}" fill="{fill}" '
            f'font-size="{size}"{w}{extra}>{text}</text>')


# ── Googleスライド課題のための共通部品 ──────────────────
def jp_date(text):
    """'2026-10-21' → '10月21日'"""
    _y, m, d = text.split("-")
    return f"{int(m)}月{int(d)}日"


RULES = [
    "例題を自分で決めた数値で動かし、アルゴリズムの仕組みをコード上の変数や数値を用いて図形で説明する",
    "画像の貼り付けは不可（図形・矢印・テキストボックスで描く。クリックすると1つずつ選べる状態）",
    "図の中に自分の数値を入れる",
    "文章は1枚につき1〜2行まで",
]


def rules_box(first=None):
    """毎回同じ4つの約束。first を渡すと、1つ目だけその回の言い方に差し替える。"""
    rules = [first or RULES[0]] + RULES[1:]
    items = "\n".join(f"          <li>{t}</li>" for t in rules)
    return f"""      <div class="note-warn">
        <strong>毎回同じ4つの約束</strong>
        <ol style="margin:0.4rem 0 0 1.2rem;padding:0;line-height:1.9">
{items}
        </ol>
      </div>"""


def slide_submission(week):
    """ページ上部の提出ガイド。標準課題（70点）と発展課題（30点）。"""
    from slides_data import ADVANCED, advanced_of
    n = int(week)
    d = ADVANCED[advanced_of(week)]
    goal = d["milestones"][week]["goal"]
    label = d["title"] if d["algo"] == "─" else f'作品{advanced_of(week)} {d["title"]}'
    return f"""
<!-- ============ SUBMISSION GUIDE ============ -->
<section id="sec-submission" style="padding-top:2rem;padding-bottom:0">
  <div class="container">
    <div class="submission-box">
      <h3>提出ガイド（今回の提出物）</h3>
      <div class="submission-items">
        <a class="sub-item" href="#sec-slides"><span class="sub-count">70点</span><span class="tag tag-standard">標準課題</span>アルゴリズムの仕組みを、コード上の変数や数値を用いて図で説明する</a>
        <a class="sub-item" href="#sec-advanced"><span class="sub-count">30点</span><span class="tag tag-advanced">発展課題</span>{label} ─ 今回の到達点: {goal}</a>
      </div>
      <div style="background:#0a1a0a;border:1px solid #4A7A00;border-radius:8px;padding:0.8rem 1rem;margin-top:1rem;font-size:0.9rem;color:#93D500">
        <strong>提出方法:</strong> 第{n}回のGoogleスライドを新しく作る（発展課題に取り組んだ人は標準課題とは別ファイルを作成） →
        PDFに書き出してManabaに提出。
        締切は<strong>次回の授業が始まる時刻</strong>です。
      </div>
    </div>
  </div>
</section>"""


def _step1(d):
    """標準課題の手順1。run_file がない回は、例題を動かさずに自分の値を決めるだけにする。"""
    if d.get("run_file"):
        return f"""      <div class="setup-step">
        <p class="step-title">1. 自分の数値を決めて、例題を動かす</p>
        <p style="font-size:0.95rem"><code>{d["run_file"]}</code> を開き、{d["own"]}
        保存して実行し、実行結果をそのまま残しておく（あとで図と見比べる）。</p>
      </div>"""
    return f"""      <div class="setup-step">
        <p class="step-title">{d.get("step1_title", "1. 自分の値を決める")}</p>
        <p style="font-size:0.95rem">{d["own"]}</p>
      </div>"""


def _step3(d):
    """標準課題の手順3。quiz があれば理解度チェックの問いに答える形にする。"""
    if d.get("quiz"):
        return f"""      <div class="setup-step">
        <p class="step-title">3. 理解度チェック ── 次の問いに1〜2行で答える</p>
        <p style="font-size:0.95rem"><strong>問い:</strong> {d["quiz"]}</p>
        <p style="font-size:0.9rem;color:#888">答えはスライドの図の下に1〜2行で書く。図の中の自分の文字や数値を必ず1つ以上使う。</p>
      </div>"""
    return """      <div class="setup-step">
        <p class="step-title">3. 文章を1〜2行だけ書く</p>
        <p style="font-size:0.95rem">図から分かることを、自分の数値を使って1〜2行で書く。
        「自分の数値では○○が△△になった」の形。</p>
      </div>"""


def slides_section(week, d):
    """標準課題「アルゴリズムの仕組みを図で説明する」のセクション。"""
    n = int(week)
    el_items = "\n".join(f"          <li>{t}</li>" for t in d["elements"])
    body = f"""    <p style="margin-bottom:1.5rem">
      第{n}回のGoogleスライドを新しく作り、見出しを「第{n}回: {d["topic"]}」にしてください。
      その回のアルゴリズムの仕組みを、<strong>コード上の変数や自分で決めた数値を用いて図で説明</strong>します。
      枚数は自由です（1枚に収まらなければ分けてかまいません）。
    </p>

{rules_box(d.get("rule1"))}

    <div class="card standard">
      <div class="card-header">
        <span class="tag tag-standard">標準課題</span>
        <h3>{d.get("card_title", d["topic"] + "を図形で描く")}</h3>
      </div>
{_step1(d)}
      <div class="setup-step">
        <p class="step-title">{d.get("step2_title", "2. 実行結果を見ながら、図形で描く")}</p>
        <p style="font-size:0.95rem">{d["draw"]}</p>
{d.get("help", "")}
        <p class="step-title" style="margin-top:0.8rem">図に必ず入れる3つ</p>
        <ol>
{el_items}
        </ol>
      </div>
{_step3(d)}
      <div class="concept-box" style="margin-top:1rem">
        <h4>課題要件（満点の条件）</h4>
        <p style="font-size:0.95rem;margin:0">{d["check"]}</p>
      </div>
    </div>

    <div class="concept-box">
      <h4>Googleスライドでの図の描き方</h4>
      <table>
        <tr><th>描きたいもの</th><th>やり方</th></tr>
        <tr><td>マス目・箱・丸</td><td><strong>挿入 → 図形 → 図形</strong> から四角や丸を置く。Ctrl+D（Mac は Command+D）で複製すると速い</td></tr>
        <tr><td>矢印・線</td><td><strong>挿入 → 線 → 矢印</strong>。図形の端にくっつけると、動かしてもついてくる</td></tr>
        <tr><td>数値・文字</td><td><strong>挿入 → テキストボックス</strong>。図形をダブルクリックして中に直接書いてもよい</td></tr>
        <tr><td>色分け</td><td>図形を選んで、ツールバーの<strong>塗りつぶしの色</strong>・<strong>枠線の色</strong></td></tr>
        <tr><td>木（枝分かれ）</td><td>上に1つ箱を置き、下の段に箱を並べて矢印でつなぐ。段ごとに横にそろえる</td></tr>
      </table>
      <p style="font-size:0.9rem;color:#888;margin-top:0.6rem">
        授業ページの図のスクリーンショット、AIが作った画像、手描きの写真は<strong>すべて不可</strong>です。
        図形で描いたものだけを受けつけます。
      </p>
    </div>"""
    return section("sec-slides", "3", "標準課題: アルゴリズムの仕組みを図で説明する", body)


def slides_for(week, data):
    """slides_data.SLIDES から、その回の標準課題セクションを組み立てる。"""
    return slides_section(week, data[week])


def gradio_card():
    """Gradio の準備。第1回の発展課題に入れる。"""
    return f"""    <div class="card" style="border-left:4px solid #FFB800">
      <div class="card-header">
        <span class="tag tag-advanced">準備</span>
        <h3>Gradio で画面のあるアプリを動かす</h3>
      </div>
      <p style="font-size:0.95rem">Gradio（グラディオ）は、Python の関数に「入力欄・ボタン・図」の画面を付ける道具です。
      授業で作った関数を残したまま、外側に画面を付けられます。</p>
      <div class="setup-step">
        <p class="step-title">1. 1回だけ入れる</p>
        <p style="font-size:0.95rem">VS Code のターミナル（メニューの「ターミナル → 新しいターミナル」）で次を実行する。数分かかる。</p>
{plain("Windows:  py -m pip install gradio" + chr(10) + "Mac:      python3 -m pip install gradio", "ターミナル")}
      </div>
      <div class="setup-step">
        <p class="step-title">2. いちばん小さいアプリを動かしてみる</p>
        <p style="font-size:0.95rem"><code>AL2/work</code> フォルダを作り、<code>app.py</code> という名前で保存する。</p>
{code("AL2-app-min.py", "Python ── app.py（Gradio）")}
        <p style="font-size:0.95rem">例題と同じように、VS Code の右上の <strong>▷</strong> を押す。
        ターミナルに <code>Running on local URL: http://127.0.0.1:7860</code> と出て、ブラウザが自動で開く。
        名前を書き換え、スライダーを動かして「Submit」を押すと、結果の文が変わる。</p>
        <p style="font-size:0.9rem;color:#888">止めるときはターミナルで Ctrl+C。コードを直したら、止めてからもう一度 ▷ を押す。
        ブラウザが開かないときは、ターミナルに出た URL をブラウザに貼る。</p>
      </div>
    </div>"""


def milestone_card(week, num, d):
    """今回の到達点（30点）のカード。"""
    m = d["milestones"][week]
    must = "\n".join(f"          <li>{t}</li>" for t in m["must"])
    return f"""    <div class="card advanced">
      <div class="card-header">
        <span class="tag tag-advanced">今回の到達点（30点）</span>
        <h3>{m["goal"]}</h3>
      </div>
      <div class="setup-step">
        <p class="step-title">満たすこと（3つとも必要）</p>
        <ol>
{must}
        </ol>
      </div>
      <div class="setup-step">
        <p class="step-title">発展課題のスライドに貼るもの</p>
        <p style="font-size:0.95rem">{m["evidence"]}。文章は1〜2行まで。
        見出しは「第{int(week)}回 発展: {d["title"]}」にする。</p>
      </div>
      <div class="concept-box" style="margin-top:1rem">
        <h4>30点になる条件</h4>
        <p style="font-size:0.95rem;margin:0">3つをすべて満たし、<code>app.py</code> とスライドが締切までに提出されている。
        1つでも欠けていれば0点（部分点はありません）。</p>
      </div>
    </div>"""


def advanced_section(week):
    """発展課題（30点）のセクション。第1回は Gradio の準備、それ以外はその単元の作品の今回の到達点。"""
    from slides_data import ADVANCED, advanced_of
    num = advanced_of(week)
    d = ADVANCED[num]
    intro = """    <p style="margin-bottom:1.5rem">
      発展課題は<strong>やらなくてもよい</strong>課題です（標準課題だけで各回70点）。
      作り方の細かい説明はしません。
      到達点を満たすものを、自分で調べて作ってください。
    </p>"""

    if d["algo"] == "─":
        rows = "\n".join(
            f'        <tr><td>作品{k}</td><td>{v["title"]}</td><td>{v["algo"]}</td>'
            f'<td>第{int(v["weeks"][0])}〜{int(v["weeks"][-1])}回</td></tr>'
            for k, v in ADVANCED.items() if v["algo"] != "─")
        body = intro + f"""

    <div class="concept-box">
      <h4>4つの作品を、毎回の到達点に分けて育てる</h4>
      <table>
        <tr><th>作品</th><th>作るもの</th><th>使うアルゴリズム</th><th>取り組む回</th></tr>
{rows}
      </table>
      <p style="font-size:0.95rem;margin-top:0.8rem">
        各回のページに「今回の到達点」が書いてあります。その回の到達点を満たせば30点です。
      </p>
    </div>

{milestone_card(week, num, d)}

{gradio_card()}"""
        return section("sec-advanced", "4", "発展課題（30点・任意）: Gradio の準備", body, color="#FFB800")

    screen = "\n".join(f"          <li>{t}</li>" for t in d["screen"])
    body = intro + f"""

    <div class="card" style="border-left:4px solid #FFB800">
      <div class="card-header">
        <span class="tag tag-advanced">作品{num}</span>
        <h3>{d["title"]}（第{int(d["weeks"][0])}〜{int(d["weeks"][-1])}回で育てる）</h3>
      </div>
      <table>
        <tr><th>使うアルゴリズム</th><td>{d["algo"]}</td></tr>
        <tr><th>自分のデータ</th><td>{d["data"]}</td></tr>
        <tr><th>答え合わせ</th><td>{d["match"]}</td></tr>
      </table>
      <div class="setup-step" style="margin-top:1rem">
        <p class="step-title">完成したときに画面でできること</p>
        <ol>
{screen}
        </ol>
      </div>
    </div>

{milestone_card(week, num, d)}

    <p style="font-size:0.9rem;color:#888">
      Gradio の入れ方と最小のアプリは<a href="session01.html#sec-advanced" style="color:#FFB800">第1回のページ</a>にあります。</p>"""
    return section("sec-advanced", "4", f"発展課題（30点・任意）: 作品{num}「{d['title']}」", body, color="#FFB800")


def rubric_section(week):
    """提出のしかたと配点。学生に最初から見せる。"""
    n = int(week)
    body = f"""    <div class="card" style="border-left:4px solid #FFB800">
      <div class="card-header">
        <span class="tag tag-advanced">提出まとめ</span>
        <h3>提出のしかた</h3>
      </div>
      <div class="setup-step">
        <p class="step-title">標準課題（毎回）</p>
        <ol>
          <li>第{n}回のGoogleスライドを新しく作る（ファイル名は「AL2 第{n}回 学籍番号 名前」）</li>
          <li><strong>ファイル → ダウンロード → PDFドキュメント</strong> でPDFに書き出す</li>
          <li>ManabaにPDFを提出する</li>
        </ol>
      </div>
      <div class="setup-step">
        <p class="step-title">発展課題（取り組んだ回）</p>
        <ol>
          <li>発展課題のスライドは、標準課題とは<strong>別ファイル</strong>として作成し、PDFに書き出す</li>
          <li>PDFといっしょに <code>app.py</code> をManabaに添付する</li>
        </ol>
      </div>
    </div>

    <div class="concept-box" style="margin-top:1.5rem">
      <h4>配点（毎回100点。成績は15回の平均）</h4>
      <table>
        <tr><th>課題</th><th>点</th><th>条件</th></tr>
        <tr><td>標準課題</td><td>70点</td><td>〆切までに提出し、課題要件を満たしている場合。遅れた場合や、要件を満たしていない場合は減点</td></tr>
        <tr><td rowspan="2">発展課題</td><td>30点</td><td>「今回の到達点」の3つをすべて満たし、<code>app.py</code> とスライドが締切までに提出されている</td></tr>
        <tr><td>0点</td><td>1つでも欠けている。部分点はありません</td></tr>
      </table>
      <table style="margin-top:0.8rem">
        <tr><th>ねらう評価</th><th>必要なこと</th></tr>
        <tr><td>70点以上</td><td>標準課題を毎回満点にする。これだけで届く</td></tr>
      </table>
    </div>

    <div class="concept-box">
      <h4>減点になる例</h4>
      <table>
        <tr><th>減点になる例</th><th>どう直すか</th></tr>
        <tr><td>授業ページの図やAIの画像を貼る</td><td>同じ内容でよいので、図形を自分で並べて描く</td></tr>
        <tr><td>例題の数値のまま描いている</td><td>自分の数値に書き換えて実行し直し、図の数値も差し替える</td></tr>
        <tr><td>図の数値と実行結果が合っていない</td><td>実行結果を横に置いて、1つずつ見比べる</td></tr>
        <tr><td>文章が3行以上ある</td><td>図で伝え、文章は「自分の数値では○○が△△になった」の1〜2行にする</td></tr>
      </table>
    </div>"""
    return section("sec-submit", "5", "提出と評価", body, color="#FFB800")
