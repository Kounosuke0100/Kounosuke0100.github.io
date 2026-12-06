# -*- coding: utf-8 -*-
"""tools/content.py から index.html と works/*.html を作る（標準ライブラリのみ）。

  python3 tools/build.py
"""
import datetime
import json
import pathlib
import random
import re
import zlib
from html import escape as e

from content import PROFILE, SKILLS, SKILLS_LEAD, WORKS

ROOT = pathlib.Path(__file__).resolve().parent.parent


def ver(rel):
    """ファイル内容のハッシュ。CSS/JS を変えたら URL も変わり、古いキャッシュが使われない。"""
    return format(zlib.crc32((ROOT / rel).read_bytes()), "08x")
MANIFEST = json.loads((ROOT / "assets/img/manifest.json").read_text(encoding="utf-8"))
SITE_TITLE = f"{PROFILE['name']} | Portfolio"
GUIDE_SIZES = json.loads((ROOT / "assets/img/guide/sizes.json").read_text(encoding="utf-8"))
# 作品ページの各節に立つ案内役：(イラスト, 吹き出し)
CASE_GUIDES = {
    "background": ("person-worried", "紙とLINEで回すのは<br>大変だったんです…"),
    "role": ("person-fist", "ここを担当しました！"),
    "tech": ("otter-shell", "しくみは<br>こうなってます"),
    "screens": ("penguin-wow", "ログインの先も<br>ぜんぶ見られる！"),
    "challenges": ("person-thinking", "いちばん<br>悩んだところ"),
    "outcome": ("penguin-hooray", "できた！"),
}


def guide(name, say, where, up="", side="left"):
    """ページの案内役（人物・カワウソ・ペンギン）。飾りなので読み上げない。
    side：吹き出しをイラストの左右どちらに置くか。"""
    m = GUIDE_SIZES[name]
    kind = name.split("-")[0]
    bubble = f'<span class="bubble hand">{say}</span>' if say else ""
    img = (f'<img src="{up}assets/img/guide/{name}.webp" alt="" width="{m["w"]}" height="{m["h"]}" '
           f'loading="lazy" decoding="async">')
    inner = bubble + img if side == "left" else img + bubble
    return f'<span class="guide g-{kind} g-{where} say-{side}" aria-hidden="true">{inner}</span>'


FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Kiwi+Maru:wght@400;500'
         '&amp;family=Zen+Kurenaido&amp;family=Klee+One:wght@600&amp;family=Caveat:wght@600;700&amp;display=swap">')
NAV = [("works", "作品", "pink"), ("about", "わたし", "mint"), ("skills", "技術", "blue"), ("contact", "連絡先", "yellow")]
BRAND = "Konosuke's note"
TODAY = datetime.date.today()
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
WEEKDAYS = "月火水木金土日"  # date.weekday() の並び
CARD_COLORS = ["pink", "mint", "blue", "yellow"]   # 作品ごとの色（インデックスタブ・ケースの帯）
NOTE_COLORS = ["yellow", "mint", "blue", "pink"]    # 付箋の色
# 手描きの下線と丸囲み（stroke-dashoffset で描く。pathLength=1 に正規化）
UNDERLINE_SVG = ('<svg class="scribble underline" aria-hidden="true" width="300" height="24" viewBox="0 0 300 24">'
                 '<path class="draw" pathLength="1" d="M4 16 C60 4 120 22 180 10 S260 8 296 14"/></svg>')
CIRCLE_SVG = ('<svg class="scribble circle" aria-hidden="true" viewBox="0 0 74 64">'
              '<path class="draw" pathLength="1" d="M30 59 C48 61 66 52 68 33 C70 16 56 4 38 5 C20 6 6 15 6 30 C6 47 20 58 36 59 C46 59 54 55 58 51"/></svg>')


def jit(html, deg, px):
    """見出しの文字を1文字ずつ <span class="j"> で包み、傾きと上下をずらす。
    タグ（<br>・<span class="mark"> など）はそのまま残す。乱数は文字列ごとに固定（毎ビルド同じ結果）。"""
    rng = random.Random(zlib.crc32(html.encode("utf-8")))

    def one(ch):
        return (f'<span class="j" style="--y:{rng.uniform(-px, px):.1f}px;--r:{rng.uniform(-deg, deg):.1f}deg">'
                f'{ch}</span>')

    out = []
    for tok in re.split(r"(<[^>]+>)", html):
        if tok.startswith("<"):
            out.append(tok)
            continue
        for m in re.finditer(r"([A-Za-z0-9]+)|(&#?\w+;)|(\s)|(.)", tok):
            if m.group(1):   # 英数字の連なりは途中で折り返さない
                out.append('<span class="nw">' + "".join(one(c) for c in m.group(1)) + "</span>")
            elif m.group(3):
                out.append(m.group(3))
            else:
                out.append(one(m.group(0)))
    return "".join(out)


def h1_jit(html):
    return jit(html, 3, 2)


def h2_jit(html):
    return jit(html, 2, 1.2)


def day_card(today):
    return (f'<div class="daycard" data-daycard><div class="dc-mon scrib" data-dc="mon">{MONTHS[today.month - 1]}</div>'
            f'<div class="dc-day scrib num" data-dc="day">{today.day:02d}</div>'
            f'<div class="dc-wd hand" data-dc="wd">{WEEKDAYS[today.weekday()]}曜日</div></div>')


def page(title, body, depth=0, desc="", index=False):
    up = "../" * depth
    if index:
        tabs = "".join(f'<a class="tab-{c}" href="#{k}">{v}</a>' for k, v, c in NAV)
        head_right = f'<nav class="site-nav" aria-label="サイト内">{tabs}{day_card(datetime.date.today())}</nav>'
        brand_href = "#top"
    else:
        head_right = f'<a class="back hand" href="{up}index.html#works">← 作品の一覧にもどる</a>'
        brand_href = f"{up}index.html"
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#fbf7ee">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
{FONTS}
<link rel="stylesheet" href="{up}assets/css/style.css?v={ver('assets/css/style.css')}">
<script>document.documentElement.classList.add('js')</script>
</head>
<body>
<div class="paper">
<a class="skip" href="#main">本文へ移動</a>
<header class="site-header">
<a class="brand" href="{brand_href}"><span class="brand-en scrib">{BRAND}</span><span class="brand-ja hand">{e(PROFILE['site_sub'])}</span></a>
{head_right}
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
{guide("otter-sleep" if index else "penguin-sleep", "", "footer", up)}
<p>掲載しているスクリーンショットは、各アプリを手元で起動し、架空のダミーデータで撮影したものです。実在の人物・団体の個人情報は含みません。</p>
<p>© {e(PROFILE['name_en'])}</p>
</footer>
</div>
<script src="{up}assets/js/site.js?v={ver('assets/js/site.js')}" defer></script>
</body>
</html>
"""


def img_tag(slug, name, alt, up, lazy=True):
    m = MANIFEST[f"{slug}/{name}"]
    src = f"{up}assets/img/{slug}/{name}.webp"
    load = ' loading="lazy"' if lazy else ""
    return f'<img src="{src}" alt="{e(alt)}" width="{m["w"]}" height="{m["h"]}"{load} decoding="async">'


def device_of(slug, name):
    return MANIFEST[f"{slug}/{name}"]["device"]


def work_by_slug(slug):
    return next(w for w in WORKS if w["slug"] == slug)


def screen_titles(w):
    return {name: title for g in w["groups"] for name, title, _ in g["screens"] if name}


def screen_count(w):
    return sum(1 for g in w["groups"] for name, _, _ in g["screens"] if name)


def screen_alt(w, name):
    return f"{w['title']}：{screen_titles(w).get(name, '')}の画面"


# PC は 16:10、スマホは 1:2 に切り抜き、横幅を比率で配分して高さを揃える
RATIO = {"pc": 1.6, "sp": 0.5}


def collage(w, up):
    items = []
    for name in w["showcase"]:
        dev = device_of(w["slug"], name)
        items.append(f'<div class="frame {dev}" style="flex-grow:{RATIO[dev]}">{img_tag(w["slug"], name, screen_alt(w, name), up)}</div>')
    return f'<div class="collage">{"".join(items)}</div>'


def sec_head(no, ja, lead="", tag="h2", aside=""):
    lead_html = f'<p class="sec-lead hand">{lead}</p>' if lead else ""
    return (f'<div class="sec-head"><span class="no scrib" aria-hidden="true">{CIRCLE_SVG}<span>{no}</span></span>'
            f'<{tag}>{h2_jit(ja)}</{tag}>{lead_html}{aside}</div>')


def tags(w):
    return f'<ul class="tags">{"".join(f"<li>{e(t)}</li>" for t in w["tags"])}</ul>'


def lines(text):
    return "<br>".join(e(t) for t in text.split("\n"))


def marked(text):
    """{...} で囲んだ部分にマーカーを引く。"""
    return re.sub(r"\{(.+?)\}", r'<span class="mark">\1</span>', e(text))


# ------------------------------------------------------------------ index
HERO_H1 = '現場の運営を、<br>迷わず使える<br><span class="mark nw">Web アプリ</span>に。'


def build_index():
    cards = []
    for i, w in enumerate(WORKS):
        color = CARD_COLORS[i % 4]
        cards.append(f"""<li class="card c-{color} r{i % 4}">
<a class="card-link" href="works/{w['slug']}.html">
<div class="card-top"><span class="scrib">Case {i + 1:02d}</span><span class="hand">{e(w['card_note'])}</span></div>
<div class="card-shots">{collage(w, '')}</div>
<div class="card-body">
<p class="hand sub">{e(w['subtitle'])}</p>
<h3>{e(w['title'])}</h3>
<p>{e(w['one_liner'])}</p>
{tags(w)}
<p class="more hand">ノートをひらく <span aria-hidden="true">→</span></p>
</div>
</a>
<span class="sticker hand n-{NOTE_COLORS[(i + 1) % 4]}" aria-hidden="true">{e(w['sticker'])}</span>
</li>""")
    def tick(i):
        """手描きの四角と、赤鉛筆のチェック。行ごとに少しずつ形を変える。"""
        rng = random.Random(i * 7 + 3)
        j = lambda: f"{rng.uniform(-1.2, 1.2):.1f}"
        box = f"M3 {4+float(j()):.1f} L{25+float(j()):.1f} 3 L26 {25+float(j()):.1f} L{4+float(j()):.1f} 26 Z"
        chk = f"M7 {14+float(j()):.1f} C9 16 11 19 12 22 C15 14 20 7 {30+float(j()):.1f} 1"
        return ('<svg class="scribble tick" aria-hidden="true" viewBox="0 0 32 30">'
                f'<path class="box" d="{box}"/>'
                f'<path class="draw" pathLength="1" d="{chk}"/>'
                f'<path class="draw grain" pathLength="1" d="{chk}" transform="translate(.8 .6)"/></svg>')

    skills = "".join(
        f'<li><b>{tick(i)}<span>{e(k)}</span>{"<small class=\"ai-tag hand\">AI と</small>" if ai else ""}</b><span>{e(v)}</span></li>'
        for i, (k, v, ai) in enumerate(SKILLS))
    total_screens = sum(screen_count(w) for w in WORKS)
    stats = PROFILE["stats"] + [(f"{total_screens}画面", "スクリーンショットで解説")]

    def stat_num(v):
        """「約14万行」→ 数字だけ大きな走り書き、前後の漢字は小さな手書きにする。"""
        pre, num, post = re.match(r"(\D*)([\d.,]+)(\D*)", v).groups()
        small = lambda t: f'<small class="hand">{e(t)}</small>' if t else ""
        return f'{small(pre)}<span class="scrib">{e(num)}</span>{small(post)}'

    stats_html = "".join(f'<li class="n-{NOTE_COLORS[n % 4]}"><b class="num">{stat_num(v)}</b><span class="hand">{e(t)}</span></li>'
                         for n, (v, t) in enumerate(stats))
    contact = [f'<a class="btn" href="{e(PROFILE["github"])}">GitHub<span aria-hidden="true">↗</span></a>']
    if PROFILE.get("email"):
        contact.append(f'<a class="btn ghost" href="mailto:{e(PROFILE["email"])}">メールで連絡<span aria-hidden="true">→</span></a>')

    # ヒーローのコラージュ（ポラロイド3枚＋付箋）
    photos = []
    for k, (slug, name) in enumerate(PROFILE["hero_photos"]):
        w = work_by_slug(slug)
        cap = f'<figcaption class="hand">{e(w["title"])}の{e(screen_titles(w)[name])}</figcaption>' if k == 0 else ""
        photos.append(f'<figure class="polaroid p{k + 1} {device_of(slug, name)}"><span class="tape" aria-hidden="true"></span>'
                      f'{img_tag(slug, name, screen_alt(w, name), "", lazy=False)}{cap}</figure>')
    about = "".join(f"<p>{e(t)}</p>" for t in PROFILE["about"])
    quote = "<br>".join(marked(t) for t in PROFILE["about_quote"])

    body = f"""<section id="top" class="hero">
<div class="hero-text">
<p class="kicker hand">Portfolio — {e(PROFILE['name_en'])}</p>
<h1>{h1_jit(HERO_H1)}</h1>
{UNDERLINE_SVG}
<p class="hero-lead">{e(PROFILE['summary'])}</p>
<div class="actions"><a class="btn" href="#works">作品を見る<span aria-hidden="true">↓</span></a><a class="btn ghost" href="{e(PROFILE['github'])}">GitHub<span aria-hidden="true">↗</span></a></div>
{guide("person-hello", "はじめまして！<br>このノートを案内します", "hero", side="right")}
</div>
<div class="hero-collage">
<span class="blob b1" aria-hidden="true"></span><span class="blob b2" aria-hidden="true"></span>
{''.join(photos)}
<p class="hero-note hand">{lines(PROFILE['hero_note'])}</p>
</div>
</section>

<div class="stats-wrap"><ul class="stats">{stats_html}</ul>{guide("penguin-hooray", "", "stats")}</div>

<section id="works" class="sec">
{sec_head('01', '作品', e(PROFILE['works_lead']), aside=guide("otter-wave", "気になるノートを<br>ひらいてみてね", "head"))}
<ol class="cards">{''.join(cards)}</ol>
</section>

<section id="about" class="sec about">
<div class="about-side">
<div class="name-card">
<div class="nc-top"><span class="scrib">HELLO</span><br><span>{e(PROFILE['name_card_top'])}</span></div>
<div class="nc-body"><p class="nc-name">{e(PROFILE['name'])}</p><p class="hand">{e(PROFILE['grade'])}</p></div>
</div>
{guide("person-wink", "わたしのこと、<br>少しだけ。", "about", side="right")}
</div>
<div class="about-text">
{sec_head('02', 'わたしのこと')}
<p class="quote">{quote}</p>
<div class="prose">{about}</div>
</div>
</section>

<section id="skills" class="sec">
{sec_head('03', '持ちもの（技術）', e(SKILLS_LEAD), aside=guide("person-smile", "自分で書けるのは一番上。<br>ほかは AI と相談しながら", "head"))}
<ul class="skill-list">{skills}</ul>
</section>

<section id="contact" class="sec contact">
<div class="postcard">
<div class="pstamp-wrap" aria-hidden="true">
<div class="pstamp-shadow"><div class="pstamp"><div class="pstamp-in"><svg class="pstamp-art" viewBox="0 0 90 116" aria-hidden="true">
<defs>
<pattern id="ps-hatch" width="3" height="3" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V3"/></pattern>
<pattern id="ps-sky" width="4" height="2.2" patternUnits="userSpaceOnUse"><path d="M0 1.1H4"/></pattern>
<clipPath id="ps-oval"><ellipse cx="45" cy="50" rx="27" ry="33"/></clipPath>
</defs>
<rect class="ps-bg" x="0" y="0" width="90" height="116"/>
<rect class="ps-hatch" x="4" y="4" width="82" height="108"/>
<rect class="ps-frame" x="2.5" y="2.5" width="85" height="111"/>
<rect class="ps-frame thin" x="5.5" y="5.5" width="79" height="105"/>
<g class="ps-corner"><circle cx="9.5" cy="9.5" r="2.6"/><circle cx="80.5" cy="9.5" r="2.6"/><circle cx="9.5" cy="106.5" r="2.6"/><circle cx="80.5" cy="106.5" r="2.6"/></g>
<ellipse class="ps-oval-bg" cx="45" cy="50" rx="30" ry="36"/>
<g clip-path="url(#ps-oval)"><rect class="ps-sky" x="10" y="10" width="70" height="80"/>
<path class="ps-hill" d="M14 72 C26 64 36 70 46 66 C58 62 66 68 78 64 V90 H14 Z"/></g>
<ellipse class="ps-ring" cx="45" cy="50" rx="30" ry="36"/>
<ellipse class="ps-ring thin" cx="45" cy="50" rx="27" ry="33"/>
<g class="ps-nib" transform="rotate(-18 45 48)">
<path d="M45 22 C53 34 56 44 54 56 L49 64 H41 L36 56 C34 44 37 34 45 22 Z"/>
<path class="ps-line" d="M45 40 V64"/>
<circle class="ps-hole" cx="45" cy="40" r="2.4"/>
<path class="ps-collar" d="M40 64 H50 V72 H40 Z"/>
</g>
<g class="ps-laurel"><ellipse cx="13.1" cy="67.7" rx="4.2" ry="1.7" transform="rotate(290 13.1 67.7)"/><ellipse cx="16.8" cy="76.4" rx="4.2" ry="1.7" transform="rotate(304 16.8 76.4)"/><ellipse cx="22.2" cy="83.7" rx="4.2" ry="1.7" transform="rotate(318 22.2 83.7)"/><ellipse cx="29.0" cy="89.3" rx="4.2" ry="1.7" transform="rotate(332 29.0 89.3)"/><ellipse cx="36.8" cy="92.8" rx="4.2" ry="1.7" transform="rotate(346 36.8 92.8)"/><ellipse cx="45.0" cy="94.0" rx="4.2" ry="1.7" transform="rotate(360 45.0 94.0)"/><ellipse cx="53.2" cy="92.8" rx="4.2" ry="1.7" transform="rotate(374 53.2 92.8)"/><ellipse cx="76.9" cy="67.7" rx="4.2" ry="1.7" transform="rotate(250 76.9 67.7)"/><ellipse cx="73.2" cy="76.4" rx="4.2" ry="1.7" transform="rotate(236 73.2 76.4)"/><ellipse cx="67.8" cy="83.7" rx="4.2" ry="1.7" transform="rotate(222 67.8 83.7)"/><ellipse cx="61.0" cy="89.3" rx="4.2" ry="1.7" transform="rotate(208 61.0 89.3)"/><ellipse cx="53.2" cy="92.8" rx="4.2" ry="1.7" transform="rotate(194 53.2 92.8)"/><ellipse cx="45.0" cy="94.0" rx="4.2" ry="1.7" transform="rotate(180 45.0 94.0)"/><ellipse cx="36.8" cy="92.8" rx="4.2" ry="1.7" transform="rotate(166 36.8 92.8)"/></g>
<path class="ps-ribbon" d="M14 94 H76 L72 100 L76 106 H14 L18 100 Z"/>
<g class="ps-star"><path d="M45 97.2 l.9 1.9 2.1.3 -1.5 1.4 .4 2.1 -1.9 -1 -1.9 1 .4 -2.1 -1.5 -1.4 2.1 -.3Z"/><circle cx="33" cy="100" r="1"/><circle cx="57" cy="100" r="1"/></g>
</svg></div></div></div>
<div class="postmark"><span class="pm-mon scrib" data-dc="mon">{MONTHS[TODAY.month - 1]}</span><span class="pm-day scrib" data-dc="day">{TODAY.day:02d}</span><span class="pm-year scrib" data-dc="year">{TODAY.year}</span></div>
</div>
{sec_head('04', 'お便りはこちら')}
<p class="hand contact-lead">{e(PROFILE['contact_lead'])}</p>
<div class="actions">{''.join(contact)}</div>
{guide("otter-hi", "", "post-a")}{guide("penguin-wave", "お便り、<br>まってます！", "post-b", side="right")}
</div>
</section>"""
    (ROOT / "index.html").write_text(page(SITE_TITLE, body, 0, PROFILE["summary"], index=True), encoding="utf-8")


# ------------------------------------------------------------------ work page
def polaroid(w, name, cls, up):
    return (f'<figure class="polaroid {cls} {device_of(w["slug"], name)}"><span class="tape" aria-hidden="true"></span>'
            f'{img_tag(w["slug"], name, screen_alt(w, name), up, lazy=False)}'
            f'<figcaption class="hand">{e(screen_titles(w)[name])}</figcaption></figure>')


def build_work(i, w):
    slug, up = w["slug"], "../"
    color = CARD_COLORS[i % 4]
    meta = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in w["meta"])
    count = screen_count(w)
    toc_items = [("background", "背景", "pink"), ("role", "担当", "peach"), ("tech", "しくみ", "mint"),
                 ("screens", "画面", "blue"), ("challenges", "工夫", "yellow"), ("outcome", "成果", "cream")]
    toc = "".join(f'<a class="tab-{c}" href="#{a}">{t}</a>' for a, t, c in toc_items)
    background = "".join(f"<p>{e(p)}</p>" for p in w["background"])
    pains = ""
    if w.get("pains"):
        pains = '<ul class="pains">' + "".join(
            f'<li class="hand n-{NOTE_COLORS[n % 4]}"><span aria-hidden="true">{"①②③④⑤"[n]} </span>{e(t)}</li>'
            for n, t in enumerate(w["pains"])) + "</ul>"
    role = "".join(f"<li>{e(r)}</li>" for r in w["role"])
    stack = "".join(f"<tr><th scope=\"row\">{e(k)}</th><td>{e(v)}</td></tr>" for k, v in w["stack"])
    arch = "".join(f'<li class="arch-{n % 4}"><b>{e(t)}</b><span class="hand">{e(d)}</span></li>' for n, (t, d) in enumerate(w["arch"]))

    # サイトマップ（全画面の構成）
    sm = []
    for gi, g in enumerate(w["groups"]):
        items = []
        for name, title, desc in g["screens"]:
            if name:
                badge = '<span class="badge">PC</span>' if device_of(slug, name) == "pc" else ""
                items.append(f'<li><a href="#s-{e(name)}">{e(title)}</a>{badge}</li>')
            else:
                items.append(f'<li>{e(title)}<span class="badge">写真なし</span></li>')
        sm.append(f'<li><a class="group" href="#g{gi}">{e(g["name"])}</a><span class="path">{e(g["path"])}</span><ul>{"".join(items)}</ul></li>')
    sitemap = f'<nav class="sitemap" aria-label="画面構成"><ul>{"".join(sm)}</ul></nav>'

    groups = []
    for gi, g in enumerate(w["groups"]):
        shots_sp, shots_pc, text_only = [], [], []
        for name, title, desc in g["screens"]:
            if not name:
                text_only.append(f"<li><b>{e(title)}</b> — {e(desc)}</li>")
                continue
            dev = device_of(slug, name)
            caption = f"{title}：{desc}" if desc else title
            fig = f"""<figure class="shot polaroid" id="s-{e(name)}"><span class="tape" aria-hidden="true"></span>
<button type="button" data-full="{up}assets/img/{slug}/{e(name)}.webp" data-device="{dev}" data-caption="{e(caption)}" aria-label="{e(title)}を拡大">{img_tag(slug, name, title, up)}</button>
<figcaption><b class="hand">{e(title)}</b><span>{e(desc)}</span></figcaption></figure>"""
            (shots_pc if dev == "pc" else shots_sp).append(fig)
        block = f'<div class="screen-group" id="g{gi}"><h3><span class="gno scrib" aria-hidden="true">{gi + 1:02d}</span>{e(g["name"])}</h3>'
        if g["desc"]:
            block += f"<p>{e(g['desc'])}</p>"
        if shots_sp:
            block += f'<div class="album sp">{"".join(shots_sp)}</div>'
        if shots_pc:
            block += f'<div class="album pc">{"".join(shots_pc)}</div>'
        if text_only:
            block += ('<p class="small muted">次の画面もあります（撮影用の見本データでは中身が空のため、写真は省いています）。</p>'
                      f'<ul class="small">{"".join(text_only)}</ul>')
        groups.append(block + "</div>")

    challenges = "".join(
        f'<li class="challenge"><h3>{e(t)}</h3>'
        f'<div class="ch-grid"><div class="problem"><p class="label scrib">Problem<span class="hand">課題</span></p><p>{e(p)}</p></div>'
        f'<div class="solution"><p class="label scrib">Solution!<span class="hand">解決</span></p><p>{e(s)}</p></div></div></li>'
        for n, (t, p, s) in enumerate(w["challenges"]))
    outcome = "".join(f"<li>{e(o)}</li>" for o in w["outcome"])
    links = "".join(f'<a class="btn ghost" href="{e(u)}">{e(t)}<span aria-hidden="true">↗</span></a>' for t, u in w["links"])
    links_html = f'<div class="actions">{links}</div>' if links else ""

    prev_w, next_w = WORKS[i - 1], WORKS[(i + 1) % len(WORKS)]

    # ヒーローの写真：PC とスマホを1枚ずつ（showcase から）
    devs = [(device_of(slug, n), n) for n in w["showcase"]]
    pc = next((n for d, n in devs if d == "pc"), devs[0][1])
    sp = next((n for d, n in devs if d == "sp" and n != pc), None)
    photos = polaroid(w, pc, "w1", up) + (polaroid(w, sp, "w2", up) if sp else "")

    def case_sec(sid, n, ja, inner, lead=""):
        g = CASE_GUIDES.get(sid)
        aside = guide(g[0], g[1], "head", up) if g else ""
        return f'<section id="{sid}" class="case-sec">{sec_head(f"{n:02d}", ja, lead, aside=aside)}{inner}</section>'

    body = f"""<article class="work-layout">
<div class="notebook">

<header class="case-hero">
<p class="case-label"><span class="scrib pill c-{color}">Case {i + 1:02d} / {len(WORKS):02d}</span><span class="hand">{e(w['subtitle'])}</span></p>
<h1><span class="mark">{h1_jit(e(w['title']))}</span></h1>
<p class="lead">{e(w['one_liner'])}</p>
{tags(w)}
<div class="hero-row">
<div class="datacard"><p class="scrib dc-title">— Data card —</p><dl>{meta}</dl><span class="stamp hand" aria-hidden="true">{e(w['stamp'])}</span></div>
<div class="photos">{photos}</div>
</div>
</header>

{case_sec('background', 1, '背景と課題', f'<div class="prose">{background}</div>{pains}')}
{case_sec('role', 2, '担当したこと', f'<ul class="checklist">{role}</ul>')}
{case_sec('tech', 3, 'しくみ（技術と構成）', f'<ol class="arch" aria-label="システム構成（左から順にデータが流れる）">{arch}</ol><div class="table-scroll"><table class="stack">{stack}</table></div>')}
{case_sec('screens', 4, f'画面のアルバム（全 {count} 画面）', f'<p class="note hand">ログインが必要なアプリのため、手元で起動して<b>架空のダミーデータ</b>で撮影しました。写真を押すと大きく見られて、← → キーで前後の画面に移れます。</p>{sitemap}{"".join(groups)}')}
{case_sec('challenges', 5, 'むずかしかったところ', f'<ol class="challenges">{challenges}</ol>')}
{case_sec('outcome', 6, 'できたこと・リンク', f'<ul class="checklist">{outcome}</ul>{links_html}')}

</div>
<nav class="case-toc" aria-label="このページの目次">{toc}</nav>
</article>

<nav class="pager" aria-label="ほかの作品">
<a class="prev" href="{prev_w['slug']}.html"><small class="hand">← まえのページ</small><b>{e(prev_w['title'])}</b></a>
<a class="next" href="{next_w['slug']}.html"><small class="hand">つぎのページ →</small><b>{e(next_w['title'])}</b></a>
</nav>"""
    (ROOT / "works" / f"{slug}.html").write_text(
        page(f"{w['title']} | {PROFILE['name']}", body, 1, w["one_liner"]), encoding="utf-8")


if __name__ == "__main__":
    build_index()
    for i, w in enumerate(WORKS):
        build_work(i, w)
    print("built", 1 + len(WORKS), "pages")
