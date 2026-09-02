#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""swell_validator.py — 記事本文HTMLの納品前機械検証（汎用版 v9.0／v9.1 三モード共通）
使い方: python3 swell_validator.py <記事本文.html> [fact_manifest.json]
終了コード: FAILが1件でもあれば1（納品禁止）、0ならPASS。"""
import sys, re, json
from urllib.parse import urlparse

def main():
    if len(sys.argv) < 2:
        print("usage: python3 swell_validator.py <article.html> [fact_manifest.json]"); sys.exit(2)
    s = open(sys.argv[1], encoding="utf-8").read()
    fails, warns, info = [], [], []
    def ln(pos): return s.count("\n", 0, pos) + 1

    site_domain, excl = "", []
    man = None
    if len(sys.argv) >= 3:
        man = json.loads(open(sys.argv[2], encoding="utf-8").read())
        site_domain = man.get("site", {}).get("domain", "")
        excl = man.get("site", {}).get("exclude_domains", [])

    bad = "<!" + "-- /wp:parameter --" + ">"
    if bad in s: fails.append("F0: 禁止コード（wp:parameterの閉じ）が混入")

    types = ["paragraph", "heading", "list-item", "list", "table",
             "loos/balloon", "loos/faq-item", "loos/faq"]
    for t in types:
        o = len(re.findall(r"<!-- wp:" + re.escape(t) + r"(?: \{[^\n]*?\})? -->", s))
        c = s.count("<!-- /wp:" + t + " -->")
        if o != c: fails.append(f"F1: 開閉数不一致 wp:{t} 開始{o}/終了{c}")
        else: info.append(f"blocks wp:{t}: {o}")

    for tag, want in [("</ul>", "/wp:list"), ("</figure>", "/wp:table"), ("</dl>", "/wp:loos/faq")]:
        for m in re.finditer(re.escape(tag), s):
            nm = re.search(r"<!--\s*(/wp:[^>\s]+)\s*-->", s[m.end():m.end()+200])
            got = nm.group(1) if nm else "（無し）"
            if got != want:
                fails.append(f"F2: {tag} 直後の閉じが {got}（正: {want}）行{ln(m.start())}")

    for m in re.finditer(r"-->\n(<!-- wp:([\w/\-]+))", s):
        t = m.group(2)
        if t in ("list-item", "loos/faq-item"): continue
        fails.append(f"F3: ブロック間の空行欠落（行{ln(m.start())}: 閉じ直後に wp:{t}）")

    for i, line in enumerate(s.split("\n"), 1):
        if re.match(r"^#{1,6} ", line): fails.append(f"F4: Markdown見出し混入 行{i}")
        elif re.match(r"^[-*] ", line): warns.append(f"W4: 行頭ハイフン/アスタリスク 行{i}")

    ads = len(re.findall(r"<p>\[ad\]</p>", s))
    fails.append(f"F5: [ad] {ads}箇所（最低5）") if ads < 5 else info.append(f"[ad]: {ads}")
    bo = len(re.findall(r"<!-- wp:loos/balloon \{[^\n]*?\} -->", s))
    ids = re.findall(r'"balloonID":"(\d+)"', s)
    if any(i not in ("1", "2") for i in ids): fails.append("F5: balloonIDに1/2以外が存在")
    if s.count('"balloonBorder":"on"') < bo: fails.append("F5: balloonBorder:\"on\" 欠落あり")
    if not (5 <= bo <= 8): warns.append(f"W5: 吹き出し{bo}個（基準5〜8・量的逸脱はログ必須）")
    else: info.append(f"balloon: {bo}個 (ID1:{ids.count('1')}/ID2:{ids.count('2')})")
    faq = s.count("<!-- wp:loos/faq-item -->")
    if faq and '"outputJsonLd":true' not in s: fails.append("F5: FAQに outputJsonLd:true が無い")
    warns.append(f"W5: FAQ {faq}問（基準7・量的逸脱はログ必須）") if faq < 7 else info.append(f"FAQ: {faq}問")

    il = re.findall(r"<a [^>]*>記事番号【[^】]*】[^<]*</a>", s)
    if len(il) < 3: fails.append(f"F5: 内部リンク {len(il)}本（最低3・『記事番号【番号】タイトル』アンカー）")
    else: info.append(f"内部リンク: {len(il)}本")
    plain_il = s.count("記事番号【") - len(il)
    if plain_il > 0: fails.append(f"F5: 『記事番号【』黒字テキスト残存 {plain_il}件（<a>未付与）")
    il_domains = set()
    for a in re.findall(r'<a href="(https?://[^"]+)"[^>]*>記事番号【', s):
        il_domains.add(urlparse(a).netloc.replace("www.", ""))
    if site_domain:
        ng_il = [d for d in il_domains if site_domain not in d]
        if ng_il: fails.append("F5: 内部リンクに自サイト外ドメイン: " + " / ".join(ng_il))
    internal_domains = il_domains | ({site_domain} if site_domain else set())

    h3 = len(re.findall(r"<h3 class=", s)); mk = s.count("swl-marker mark_yellow")
    info.append(f"H2:{len(re.findall(r'<h2 class=', s))} / H3:{h3} / 黄マーカー:{mk}")
    if mk < h3: warns.append(f"W5: 黄マーカー{mk} < H3数{h3}（H3毎1以上の基準）")

    def is_internal(u):
        host = urlparse(u).netloc.replace("www.", "")
        return any(d and d in host for d in internal_domains) or any(x in host for x in excl)
    urls = re.findall(r'href="(https?://[^"]+)"', s)
    ext = sorted({u for u in urls if not is_internal(u)})
    fails.append(f"F6: 外部出典URL {len(ext)}本（最低5）") if len(ext) < 5 else info.append(f"外部出典URL: {len(ext)}本")
    if not site_domain: warns.append("W6: site.domain未指定（内部/外部判定は内部リンクアンカーからの推定のみ）")

    if not re.search(r"<em>公開日：\d{4}年\d{1,2}月\d{1,2}日(?:（推定）)? / 最終更新日：\d{4}年\d{1,2}月\d{1,2}日</em>", s):
        fails.append("F7: 日付表示が無い/形式不正（全角コロン・em）")
    if '"className":"has-text-align-right has-small-font-size"' not in s:
        fails.append("F7: 日付表示の右寄せ・小フォントclassが無い")

    mref = re.search(r"参考URL一覧</h4>.*?</ul>", s, re.S)
    if not mref:
        fails.append("F8: 参考URL一覧ブロックが無い")
    else:
        ref = set(re.findall(r'href="(https?://[^"]+)"', mref.group(0)))
        body = {u for u in ext if s.find('href="' + u) < mref.start()}
        miss = body - ref
        if miss: fails.append("F8: 一覧に未掲載の本文出典: " + " / ".join(sorted(miss)))
        extra = ref - body
        if extra: warns.append("W8: 一覧のみに存在（本文未使用）: " + " / ".join(sorted(extra)))
        ng = [u for u in ref if is_internal(u)]
        if ng: fails.append("F8: 一覧に内部/除外ドメイン混入: " + " / ".join(ng))

    if "タイトル案" not in s or "メタディスクリプション" not in s: fails.append("F9: タイトル/メタ案ブロック欠落")
    if "＜KW維持・推奨＞" not in s: fails.append("F9: ＜KW維持・推奨＞ 表記が無い")

    prev = ""
    for t in re.findall(r"<p[^>]*>(.*?)</p>", s, re.S):
        for x in re.split(r"(?<=。)", re.sub(r"<[^>]+>", "", t)):
            m2 = re.search(r"(です|ます|でした|ました|ません|でしょう|ください)。\s*$", x)
            cur = m2.group(1) if m2 else ""
            if cur and cur == prev: warns.append(f"W10: 文末『{cur}』2連続: …{x.strip()[-20:]}")
            prev = cur

    CLICHES = ["いかがでしたか", "いかがだったでしょうか", "ぜひ参考にして", "ぜひチェックして",
               "お役に立てれば幸い", "徹底解説", "知りたい方も多いのではないでしょうか",
               "について解説していきます", "以上、", "知らないと損", "衝撃の事実"]
    body_text = re.sub(r"<[^>]+>", "", s)
    for c in CLICHES:
        n = body_text.count(c)
        if n: fails.append(f"F11: 禁止表現『{c}』{n}件")

    NUM = r"\d{4}年\d{1,2}月\d{1,2}日|\d{4}年\d{1,2}月|\d+〜\d+ヶ月|約?\d+ヶ月|\d+(?:\.\d+)?万円|\d+台|\d+km|\d+(?:\.\d+)?%"
    def zone(name, seg):
        v = re.findall(NUM, re.sub(r"<[^>]+>", "", seg or ""))
        if v: info.append(f"〔数値:{name}〕" + " / ".join(v[:14]))
    h2pos = s.find("<h2 class=")
    zone("AIO先頭", s[:h2pos] if h2pos > 0 else s[:800])
    msum = re.search(r"<h2 class=[^>]*>まとめ.*?(?=参考URL一覧|\Z)", s, re.S)
    zone("まとめ", msum.group(0) if msum else "")
    zone("FAQ", "".join(re.findall(r'<dd class="faq_a">.*?</dd>', s, re.S))[:5000])
    if mref: zone("タイトル/メタ", s[mref.end():])

    if man:
        for f in man.get("facts", []):
            for ng in f.get("forbidden", []):
                if ng and ng in s: fails.append(f"F12: 不採用値『{ng}』が本文に残存（{f.get('name')}）")
            c = f.get("canonical", [])
            if c and not any(x in s for x in c): warns.append(f"W12: 確定値が本文に無い（{f.get('name')}: {c}）")
    else:
        warns.append("W12: fact_manifest.json 未指定（不採用値の残存検査を未実施）")

    print("=" * 50); print(f"FAIL: {len(fails)} / WARN: {len(warns)}"); print("=" * 50)
    for x in fails: print("❌", x)
    for x in warns: print("⚠ ", x)
    print("-" * 50, "INFO/ダイジェスト")
    for x in info: print("ℹ ", x)
    print("=" * 50)
    print("判定:", "PASS（納品可）" if not fails else "FAIL（納品禁止：修正→再実行）")
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()
