"""content.json から診断のページを作る。
- data.js        … 質問と短い結果（トップの診断ページが読む）
- full/<鍵>.html … タイプごとの全文ページ（LINE で渡す限定リンク）
- tokens.json    … タイプと鍵の対応（一度決めたら変えない。変えると配ったリンクが切れる）
- LINE_キーワード.md … LINE の自動応答に入れる一覧
使い方: python3 build.py [公開URL]
"""
import html, json, os, secrets, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = (sys.argv[1] if len(sys.argv) > 1 else "https://korin2525.github.io/tsumugi-shindan").rstrip("/")
c = json.load(open(os.path.join(HERE, "content.json"), encoding="utf-8"))

tok_path = os.path.join(HERE, "tokens.json")
tokens = json.load(open(tok_path, encoding="utf-8")) if os.path.exists(tok_path) else {}
for k in c["types"]:
    tokens.setdefault(k, secrets.token_hex(5))
json.dump(tokens, open(tok_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# イラストが届くまでの仮のシンボル（img/<タイプ>.png を置くと、そちらが出る）
G, T, N = "#B08D57", "#B95F3C", "#2F4A3A"
SYM = {
    "director": f'<rect x="70" y="70" width="60" height="60" fill="none" stroke="{N}" stroke-width="2"/><line x1="70" y1="100" x2="130" y2="100" stroke="{G}" stroke-width="2"/><circle cx="100" cy="100" r="6" fill="{T}"/>',
    "supporter": f'<circle cx="88" cy="100" r="26" fill="none" stroke="{N}" stroke-width="2"/><circle cx="112" cy="100" r="26" fill="none" stroke="{T}" stroke-width="2"/>',
    "producer": f'<polygon points="100,62 110,92 142,92 116,110 126,140 100,122 74,140 84,110 58,92 90,92" fill="none" stroke="{T}" stroke-width="2"/><circle cx="100" cy="104" r="5" fill="{G}"/>',
    "creator": "".join(f'<ellipse cx="100" cy="78" rx="11" ry="22" fill="none" stroke="{T}" stroke-width="2" transform="rotate({a} 100 100)"/>' for a in range(0, 360, 72)) + f'<circle cx="100" cy="100" r="7" fill="{G}"/>',
    "analyst": f'<path d="M58 100 Q100 62 142 100 Q100 138 58 100Z" fill="none" stroke="{N}" stroke-width="2"/><circle cx="100" cy="100" r="13" fill="none" stroke="{T}" stroke-width="2"/><circle cx="100" cy="100" r="4" fill="{G}"/>',
    "manager": f'<path d="M100 62 L136 76 V104 Q136 128 100 142 Q64 128 64 104 V76Z" fill="none" stroke="{N}" stroke-width="2"/><path d="M86 102 L97 113 L116 92" fill="none" stroke="{T}" stroke-width="2"/>',
    "planner": f'<circle cx="100" cy="100" r="16" fill="none" stroke="{T}" stroke-width="2"/>' + "".join(f'<line x1="100" y1="70" x2="100" y2="58" stroke="{G}" stroke-width="2" transform="rotate({a} 100 100)"/>' for a in range(0, 360, 45)),
    "leader": f'<path d="M56 138 L92 76 L108 102 L118 88 L146 138Z" fill="none" stroke="{N}" stroke-width="2"/><line x1="92" y1="76" x2="92" y2="58" stroke="{T}" stroke-width="2"/><path d="M92 58 L108 63 L92 68" fill="{T}"/>',
    "coordinator": f'<circle cx="100" cy="84" r="20" fill="none" stroke="{T}" stroke-width="2"/><circle cx="84" cy="110" r="20" fill="none" stroke="{N}" stroke-width="2"/><circle cx="116" cy="110" r="20" fill="none" stroke="{G}" stroke-width="2"/>',
}
def emblem_svg(k):
    return (f'<svg viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg"><circle cx="100" cy="100" r="96" fill="#EFE5D6"/>'
            f'<circle cx="100" cy="100" r="86" fill="none" stroke="{G}" stroke-width="1" stroke-dasharray="2 5"/>{SYM[k]}</svg>')

def emblem(k, prefix=""):
    return (f'<div class="emblem"><img src="{prefix}img/{k}.png" alt="" '
            f'onerror="this.outerHTML=this.nextElementSibling.innerHTML"><template>{emblem_svg(k)}</template></div>')

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500&family=Shippori+Mincho:wght@500;600&family=Zen+Kaku+Gothic+New:wght@400;700&display=swap" rel="stylesheet">')

# data.js（全文は入れない）
short = {k: {"en": t["en"], "ja": t["ja"], "catch": t["catch"], "short": t["short"], "teaser": t["teaser"],
             "keywords": t["keywords"], "kw": t["ja"].replace("タイプ", ""), "svg": emblem_svg(k)} for k, t in c["types"].items()}
data = {"questions": c["questions"], "types": short, "line_url": c["line_url"], "note": c["note"]}
open(os.path.join(HERE, "data.js"), "w", encoding="utf-8").write("window.SHINDAN=" + json.dumps(data, ensure_ascii=False) + ";\n")

e = lambda s: html.escape(s)
os.makedirs(os.path.join(HERE, "full"), exist_ok=True)
for k, t in c["types"].items():
    strengths = "".join(f'<div class="str"><b>{e(a)}</b><p>{e(b)}</p></div>' for a, b in t["strengths"])
    jobs = "".join(f"<span>{e(j)}</span>" for j in t["jobs"])
    tags = "".join(f"<span>{e(w)}</span>" for w in t["keywords"])
    page = f"""<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>{e(t["ja"])}｜{e(c["site_title"])}</title>
{FONTS}<link rel="stylesheet" href="../style.css"></head>
<body><main class="wrap">
<p class="eyebrow en">YOUR WORK TYPE</p>
<div class="card">
{emblem(k, "../")}
<p class="typename en">{e(t["en"])}</p><p class="typeja">{e(t["ja"])}</p>
<p class="catch">{e(t["catch"])}</p>
<div class="tags">{tags}</div>
</div>
<section class="sec"><h2>あなたの才能<span class="en">TALENT</span></h2><p class="body">{e(t["talent"])}</p></section>
<section class="sec"><h2>お仕事で活きる強み<span class="en">STRENGTHS</span></h2>{strengths}</section>
<section class="sec"><h2>あなたが輝ける働き方<span class="en">WORK STYLE</span></h2><p class="body">{e(t["workstyle"])}</p></section>
<section class="sec"><h2>才能を活かせるお仕事<span class="en">CAREER IDEAS</span></h2><div class="jobs">{jobs}</div></section>
<section class="sec"><h2>才能が曇りやすいとき<span class="en">SHADOW</span></h2><p class="body">{e(t["cloud"])}</p></section>
<section class="sec"><h2>ここを越えると、一気に輝く<span class="en">BLOOM</span></h2><p class="body">{e(t["shine"])}</p></section>
<section class="sec"><h2>つむぎからのメッセージ<span class="en">MESSAGE</span></h2><div class="msg">{e(t["message"])}</div></section>
<section class="sec"><h2>つむぎの話<span class="en">MY STORY</span></h2><div class="voice">{e(c["voice"])}</div></section>
<section class="sec"><p class="body">{e(c["cta_lead"])}</p>
<a class="btn btn-terra" style="margin-top:20px" href="{e(c["posiwill_url"])}" target="_blank" rel="nofollow sponsored noopener">無料でお仕事の相談をしてみる</a>
<p class="meta">私が相談したキャリアのコーチングはこちら<span class="pr">#PR</span></p></section>
<p class="note">{e(c["note"])}</p>
<footer class="en">TSUMUGI</footer>
</main></body></html>
"""
    open(os.path.join(HERE, "full", f"{tokens[k]}.html"), "w", encoding="utf-8").write(page)

rows = "\n".join(f"| {t['ja'].replace('タイプ', '')} | {BASE}/full/{tokens[k]}.html |" for k, t in c["types"].items())
open(os.path.join(HERE, "LINE_キーワード.md"), "w", encoding="utf-8").write(
    "# LINE の自動応答に入れる一覧\n\n診断の結果ページで「LINEで◯◯と送ってね」と案内している。\n"
    "LINE公式アカウントの「自動応答」で、キーワードごとに下のリンクを返すように設定する。\n\n"
    "| キーワード | 返すリンク（全文ページ） |\n|---|---|\n" + rows + "\n")
print("ok", len(c["questions"]), "問 /", len(c["types"]), "タイプ")
