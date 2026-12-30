# moramelu-link.jp のトップページを、はてなブログのフィードから作り直すスクリプト
# GitHub Actions（.github/workflows/update.yml）から定期的に呼ばれます。
import html
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime

FEED_URL = "https://blog.moramelu-link.jp/feed"
BLOG_URL = "https://blog.moramelu-link.jp/"
PUB_ID = "ca-pub-1653891036125947"
MAX_ENTRIES = 12
NS = {"a": "http://www.w3.org/2005/Atom"}


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "moramelu-link-root/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def text(el, path):
    x = el.find(path, NS)
    return (x.text or "").strip() if x is not None else ""


def first_image(content_html):
    m = re.search(r'<img[^>]+src="([^"]+)"', content_html)
    return m.group(1) if m else ""


def short(s, n=110):
    s = re.sub(r"\s+", " ", html.unescape(s)).strip()
    return s if len(s) <= n else s[:n].rstrip() + "…"


def parse(feed_bytes):
    root = ET.fromstring(feed_bytes)
    subtitle = text(root, "a:subtitle")
    entries = []
    for e in root.findall("a:entry", NS)[:MAX_ENTRIES]:
        link = ""
        for l in e.findall("a:link", NS):
            if l.get("rel") in (None, "alternate"):
                link = l.get("href", "")
                break
        content = html.unescape(text(e, "a:content"))
        cats = [c.get("term", "") for c in e.findall("a:category", NS) if c.get("term")]
        pub = text(e, "a:published")[:10]
        entries.append({
            "title": text(e, "a:title"),
            "link": link,
            "date": pub.replace("-", "."),
            "summary": short(text(e, "a:summary")),
            "image": first_image(content),
            "cats": cats,
        })
    return subtitle, entries


def esc(s):
    return html.escape(s, quote=True)


def render(subtitle, entries):
    cats = []
    for e in entries:
        for c in e["cats"]:
            if c not in cats:
                cats.append(c)

    cards = []
    for e in entries:
        img = (f'<img src="{esc(e["image"])}" alt="" loading="lazy" width="800" height="600">'
               if e["image"] else '<div class="noimg"></div>')
        tags = "".join(f"<span>{esc(c)}</span>" for c in e["cats"])
        cards.append(f'''
    <article class="card">
      <a href="{esc(e["link"])}">
        {img}
        <div class="body">
          <time>{esc(e["date"])}</time>
          <h3>{esc(e["title"])}</h3>
          <p>{esc(e["summary"])}</p>
          <div class="tags">{tags}</div>
        </div>
      </a>
    </article>''')

    cat_links = "".join(
        f'<a href="{BLOG_URL}archive/category/{urllib.request.quote(c)}">{esc(c)}</a>' for c in cats)
    updated = datetime.now().strftime("%Y.%m.%d")

    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="google-adsense-account" content="{PUB_ID}">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={PUB_ID}" crossorigin="anonymous"></script>
<title>もゆのBRZ若葉ドライブ｜初心者マークのBRZで行く日帰りドライブ記録</title>
<meta name="description" content="{esc(subtitle)}">
<meta property="og:title" content="もゆのBRZ若葉ドライブ">
<meta property="og:description" content="{esc(subtitle)}">
<meta property="og:type" content="website">
<meta property="og:url" content="https://moramelu-link.jp/">
<link rel="alternate" type="application/atom+xml" title="もゆのBRZ若葉ドライブ" href="{FEED_URL}">
<style>
  :root {{ --blue:#1f5fbf; --ink:#24303f; --sub:#667085; --bg:#f5f8fc; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif; color:var(--ink); background:var(--bg); line-height:1.8; }}
  header {{ background:linear-gradient(135deg,#123f86,var(--blue)); color:#fff; padding:56px 20px 48px; text-align:center; }}
  header h1 {{ margin:0 0 12px; font-size:1.9rem; letter-spacing:.04em; }}
  header p {{ margin:0 auto; max-width:640px; opacity:.92; }}
  header .go {{ display:inline-block; margin-top:22px; background:#fff; color:var(--blue); padding:10px 26px; border-radius:999px; text-decoration:none; font-weight:700; }}
  header .go.sub {{ margin-left:8px; background:transparent; color:#fff; border:2px solid #fff; padding:8px 24px; }}
  main {{ max-width:1040px; margin:0 auto; padding:32px 18px 48px; }}
  h2 {{ font-size:1.25rem; border-left:5px solid var(--blue); padding-left:10px; margin:36px 0 16px; }}
  .about {{ background:#fff; border-radius:14px; padding:20px 22px; box-shadow:0 1px 3px rgba(0,0,0,.06); }}
  .about ul {{ margin:8px 0 0; padding-left:1.2em; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(300px,1fr)); gap:18px; }}
  .card {{ background:#fff; border-radius:14px; overflow:hidden; box-shadow:0 1px 3px rgba(0,0,0,.08); }}
  .card a {{ color:inherit; text-decoration:none; display:block; height:100%; }}
  .card img, .card .noimg {{ width:100%; aspect-ratio:4/3; object-fit:cover; display:block; background:#dfe7f3; }}
  .card .body {{ padding:14px 16px 16px; }}
  .card time {{ color:var(--sub); font-size:.85rem; }}
  .card h3 {{ font-size:1.02rem; margin:4px 0 8px; line-height:1.5; }}
  .card p {{ font-size:.9rem; color:#444c58; margin:0 0 10px; }}
  .tags span, .cats a {{ display:inline-block; font-size:.78rem; background:#e8f0fb; color:var(--blue); border-radius:999px; padding:2px 10px; margin:0 6px 6px 0; text-decoration:none; }}
  .cats a {{ font-size:.88rem; padding:4px 14px; }}
  footer {{ text-align:center; font-size:.88rem; color:var(--sub); padding:24px 16px 40px; }}
  footer a {{ color:var(--sub); margin:0 8px; }}
</style>
</head>
<body>
<header>
  <h1>もゆのBRZ若葉ドライブ</h1>
  <p>{esc(subtitle)}</p>
  <a class="go" href="{BLOG_URL}">ブログを読む</a>
  <a class="go sub" href="/ratings/">楽しかった度一覧</a>
</header>
<main>
  <section class="about">
    <h2 style="margin-top:0">このブログについて</h2>
    <p>免許1年目、青のBRZで休みの日にドライブしています。東京から日帰りで行ける山道や湖、絶景の道を走って、その日の記録をまとめています。</p>
    <ul>
      <li>走った道と、そのときの景色・路面のようす</li>
      <li>寄り道したごはんやカフェ</li>
      <li>高速代・ガソリン代など、1日にかかったお金</li>
    </ul>
  </section>

  <h2>新しいドライブ記録</h2>
  <div class="grid">{"".join(cards)}
  </div>

  <h2>カテゴリーから探す</h2>
  <div class="cats">{cat_links}</div>
</main>
<footer>
  <a href="{BLOG_URL}">ブログトップ</a>
  <a href="{BLOG_URL}archive">記事一覧</a>
  <a href="/ratings/">楽しかった度一覧</a>
  <a href="{BLOG_URL}privacy-policy">プライバシーポリシー・免責事項</a>
  <a href="{BLOG_URL}contact">お問い合わせ</a>
  <p>© もゆのBRZ若葉ドライブ ／ 最終更新 {updated}</p>
</footer>
</body>
</html>
'''


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else None
    data = open(src, "rb").read() if src else fetch(FEED_URL)
    subtitle, entries = parse(data)
    if not entries:
        print("記事が取得できなかったので、今のページを残します。")
        return
    new = render(subtitle, entries)
    try:
        old = open("index.html", encoding="utf-8").read()
    except FileNotFoundError:
        old = ""
    # 日付の行だけが違う場合は書き換えない（無駄な更新を避ける）
    strip = lambda s: re.sub(r"最終更新 [0-9.]+", "", s)
    if strip(old) == strip(new):
        print("変更なし")
        return
    open("index.html", "w", encoding="utf-8").write(new)
    print(f"index.html を更新しました（{len(entries)}件）")


if __name__ == "__main__":
    main()
