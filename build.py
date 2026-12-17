#!/usr/bin/env python3
"""Builds the static pages from the app repo's docs (the source of truth): python3 build.py ../pachinko-ledger"""
import html, re, sys
from pathlib import Path

app = Path(sys.argv[1]); out = Path(__file__).parent
MAIL = "tomodahinata@gmail.com"; NAME = "友田 陽大"
privacy = app.joinpath("docs/PRIVACY.md").read_text().split("## 6. Public privacy policy")[1]
support = app.joinpath("docs/SUPPORT.md").read_text().split("\n---\n")

def inline(t):
    t = html.escape(t, quote=False)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)

def md(src):
    blocks, cur = [], None
    for line in src.strip().split("\n"):
        s = line.strip()
        m = re.match(r"^(#{2,3}) (.*)|^(\d+)\. (.*)|^- (.*)", s)
        if not s:
            cur = None
        elif m and m.group(1):
            blocks.append(["h2" if len(m.group(1)) == 2 else "h3", m.group(2)]); cur = None
        elif m and m.group(3):
            blocks.append(["ol", m.group(4), m.group(3)]); cur = blocks[-1]
        elif m and m.group(5):
            blocks.append(["ul", m.group(5)]); cur = blocks[-1]
        elif s.startswith("**") and s.endswith("**"):
            blocks.append(["h3", s.strip("*")])
        elif cur:
            sep = "" if re.search(r"[^\x00-\x7f]$", cur[1]) else " "
            cur[1] += sep + s
        else:
            blocks.append(["p", s]); cur = blocks[-1]
    res, open_list = [], None
    for tag, text, *num in blocks:
        kind = tag if tag in ("ol", "ul") else None
        if kind != open_list:
            if open_list: res.append(f"</{open_list}>")
            if kind: res.append(f"<{kind}>")
            open_list = kind
        t = "li" if kind else tag
        attr = f' value="{num[0]}"' if num else ""
        res.append(f"<{t}{attr}>{inline(text)}</{t}>")
    if open_list: res.append(f"</{open_list}>")
    return "\n".join(res)

L = {"ja": dict(app="パチンコ収支帳", sup="サポート", pp="プライバシーポリシー", law="特定商取引法に基づく表記", other="English", skip="本文へ移動", by=f"個人の開発者 {NAME} が提供しています。"),
     "en": dict(app="Pachinko Ledger", sup="Support", pp="Privacy Policy", law="Legal notice (Japan)", other="日本語", skip="Skip to content", by=f"Provided by {NAME}, an individual developer.")}
PATHS = {"sup": "", "pp": "privacy/", "law": "tokushoho/"}

def page(lang, key, body):
    l = L[lang]; rel = ("en/" if lang == "en" else "") + PATHS[key]
    up = "../" * rel.count("/"); base = "en/" if lang == "en" else ""
    other = up + ("" if lang == "en" else "en/") + PATHS[key]
    nav = "".join(f'<li><a href="{up + base + PATHS[k] or "./"}">{l[k]}</a></li>' for k in PATHS)
    d = out / rel; d.mkdir(parents=True, exist_ok=True)
    d.joinpath("index.html").write_text(f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{l[key]} | {l['app']}</title>
<link rel="stylesheet" href="{up}style.css">
</head>
<body>
<a class="skip" href="#main">{l['skip']}</a>
<div class="page">
<header class="bar"><a class="brand" href="{up + base or './'}"><span>{l['app']}</span></a><a class="lang" href="{other or './'}">{l['other']}</a></header>
<main id="main">
<h1>{l[key]}</h1>
{body}
</main>
<footer class="foot"><ul>{nav}</ul><p class="meta">{l['by']}</p></footer>
</div>
</body>
</html>
""")

ja_pp = privacy.split("### 日本語")[1].split("### English")[0]
en_pp = privacy.split("### English")[1]
drop_title = lambda s: re.sub(r"^\s*\*\*[^\n]*\*\*\s*\n", "", s)
date = {"ja": '<p class="meta">制定日：2026年12月17日</p>', "en": '<p class="meta">Effective: 17 December 2026</p>'}
page("ja", "pp", date["ja"] + md(drop_title(ja_pp))); page("en", "pp", date["en"] + md(drop_title(en_pp)))
mail = f'<a href="mailto:{MAIL}">{MAIL}</a>'
for lang, src, ph in (("ja", support[1], "[連絡先]"), ("en", support[2], "[contact]")):
    body = md(re.sub(r"^\s*## [^\n]*\n", "", src).replace("\n### ", "\n## "))
    assert ph in body
    page(lang, "sup", body.replace(ph, mail))

def facts(rows): return '<dl class="facts">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in rows) + "</dl>"
page("ja", "law", date["ja"] + facts([
 ("販売事業者", NAME), ("運営責任者", NAME),
 ("所在地・電話番号", "個人事業者のため省略しています。ご請求があれば、これらを含む表示事項を記載した書面または電子メールを遅滞なく提供します。"),
 ("連絡先", mail),
 ("商品", "iPhoneアプリ「パチンコ収支帳」のアプリ内課金「Pro」（買い切り。内訳の分析、期間の比較と自由指定、PDFレポートが使えるようになります）"),
 ("販売価格", "購入の画面に表示される価格（App Storeの価格）です。日本のApp Storeでは980円（税込）です。アプリ本体は価格0円です。"),
 ("商品代金以外の必要料金", "アプリのダウンロードと利用に伴う通信料はお客様のご負担です。"),
 ("支払方法", "Apple IDに登録の支払い方法（App Store）"), ("支払時期", "購入を確定した時に、Appleが請求します。"),
 ("提供時期", "購入の手続きが終わると、すぐに使えます。"),
 ("申込みの撤回・返品", "デジタルコンテンツの性質上、購入を確定した後の取り消しや返品はできません。返金は、Appleの手続き（購入の履歴からの問題の報告）で申し込めます。返金の可否はAppleが判断します。"),
 ("購入の復元", "同じApple IDであれば、設定の「購入を復元」で、追加の支払いなしに再び使えます。"),
 ("動作環境", "iOS 18.0 以降のiPhone")]))
page("en", "law", date["en"] + facts([
 ("Seller and person responsible", NAME),
 ("Address and phone", "Omitted as the seller is an individual. They are provided without delay on request."),
 ("Contact", mail), ("Product", "“Pro”, a one-time in-app purchase of the iPhone app Pachinko Ledger (breakdown analysis, period comparison and custom ranges, PDF report)"),
 ("Price", "The price shown on the purchase screen. ¥980 including tax on the Japanese App Store. The app itself is free."),
 ("Other charges", "Data charges for downloading and using the app."), ("Payment", "The method on your Apple Account, charged by Apple when you confirm."),
 ("Delivery", "Immediately after the purchase."), ("Cancellation and refunds", "Digital content cannot be cancelled or returned after purchase. Refunds are requested from Apple, which decides."),
 ("Restoring", "With the same Apple Account, use Restore Purchase in Settings."), ("Requires", "iPhone with iOS 18.0 or later")]))
