"""スプシ「Rakuten」の「診断アプリ確認」タブの文章を content.json に戻す。
使い方: python3 apply_sheet.py <get_values の結果を保存した JSON>
- 状態が OK / 修正OK の行の「文章」を content.json に入れる（確認待ち・修正の行はそのまま）。
- 区切り：強みは「見出し｜説明」、キーワードと合うお仕事は「／」。
入れたあと python3 build.py でページを作り直す。
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
raw = json.load(open(sys.argv[1], encoding="utf-8"))
rows = raw.get("values", raw)
p = os.path.join(HERE, "content.json")
c = json.load(open(p, encoding="utf-8"))
changed = []
for r in rows[1:]:
    r = r + [""] * (7 - len(r))
    key, text, state = r[0], r[4], r[5]
    if state not in ("OK", "修正OK") or not key:
        continue
    parts = key.split(".")
    if parts[0].startswith("q"):
        q = c["questions"][int(parts[0][1:]) - 1][parts[1]]
        old, q[0] = q[0], text
    elif parts[0] in ("voice", "cta_lead", "note"):
        old, c[parts[0]] = c[parts[0]], text
    else:
        t = c["types"][parts[0]]
        f = parts[1]
        if f == "strengths":
            i = int(parts[2]) - 1
            old = "｜".join(t[f][i])
            t[f][i] = [s.strip() for s in text.split("｜", 1)]
        elif f in ("keywords", "jobs"):
            old = "／".join(t[f])
            t[f] = [s.strip() for s in text.split("／") if s.strip()]
        else:
            old, t[f] = t[f], text
    if old != text:
        changed.append(key)
json.dump(c, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("変わった行:", len(changed), changed)
