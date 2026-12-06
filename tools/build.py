# -*- coding: utf-8 -*-
"""tools/content.py から index.html と works/*.html を作る（標準ライブラリのみ）。

  python3 tools/build.py
"""
import json
import pathlib
from html import escape as e

from content import PROFILE, SKILLS, WORKS

ROOT = pathlib.Path(__file__).resolve().parent.parent
MANIFEST = json.loads((ROOT / "assets/img/manifest.json").read_text(encoding="utf-8"))
SITE_TITLE = f"{PROFILE['name']} | Portfolio"


def page(title, body, depth=0, desc="", current=""):
    up = "../" * depth
    nav = [("works", "Works"), ("about", "About"), ("skills", "Skills"), ("contact", "Contact")]
    nav_html = "".join(f'<a href="{up}index.html#{k}">{v}</a>' for k, v in nav)
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
<link rel="stylesheet" href="{up}assets/css/style.css">
</head>
<body>
<a class="skip" href="#main">本文へ移動</a>
<header class="site-header"><div class="wrap">
<a class="brand" href="{up}index.html">{e(PROFILE['name_en'])}</a>
<nav class="site-nav" aria-label="サイト内">{nav_html}</nav>
</div></header>
<main id="main">
{body}
</main>
<footer><div class="wrap">
<p>掲載しているスクリーンショットは、各アプリを手元で起動し、架空のダミーデータで撮影したものです。実在の人物・団体の個人情報は含みません。</p>
<p>© {e(PROFILE['name_en'])}</p>
</div></footer>
<script src="{up}assets/js/lightbox.js" defer></script>
</body>
</html>
"""


def img_tag(slug, name, alt, up, cls=""):
    m = MANIFEST[f"{slug}/{name}"]
    src = f"{up}assets/img/{slug}/{name}.webp"
    return f'<img src="{src}" alt="{e(alt)}" width="{m["w"]}" height="{m["h"]}" loading="lazy" decoding="async"{cls}>'


def device_of(slug, name):
    return MANIFEST[f"{slug}/{name}"]["device"]


# ------------------------------------------------------------------ index
def build_index():
    cards = []
    for w in WORKS:
        cards.append(f"""<a class="card work-card" href="works/{w['slug']}.html">
<div class="thumb">{img_tag(w['slug'], w['thumb'], w['title'] + 'の画面', '')}</div>
<div class="body">
<p class="eyebrow">{e(w['subtitle'])}</p>
<h3>{e(w['title'])}</h3>
<p>{e(w['one_liner'])}</p>
<ul class="tags">{''.join(f'<li>{e(t)}</li>' for t in w['tags'])}</ul>
<p class="more" style="margin:14px 0 0">画面構成と詳細を見る →</p>
</div></a>""")
    skills = "".join(f"<li><b>{e(k)}</b><span>{e(v)}</span></li>" for k, v in SKILLS)
    contact = [f'<a class="btn" href="{e(PROFILE["github"])}">GitHub</a>']
    if PROFILE.get("email"):
        contact.append(f'<a class="btn ghost" href="mailto:{e(PROFILE["email"])}">メール</a>')
    body = f"""<section class="hero"><div class="wrap">
<p class="eyebrow">Portfolio</p>
<h1>現場の運営を、<br><span>迷わず使える Web アプリに。</span></h1>
<p class="lead">{e(PROFILE['summary'])}</p>
<div class="hero-links"><a class="btn" href="#works">作品を見る</a><a class="btn ghost" href="{e(PROFILE['github'])}">GitHub</a></div>
</div></section>

<section id="works"><div class="wrap">
<p class="eyebrow">Works</p>
<h2>作品</h2>
<p class="muted">どの作品もログインが必要な業務アプリです。各ページで、ログイン後を含む全画面の構成をスクリーンショットで説明しています。</p>
<div class="grid g2" style="margin-top:24px">{''.join(cards)}</div>
</div></section>

<section id="about"><div class="wrap grid g2">
<div>
<p class="eyebrow">About</p>
<h2>{e(PROFILE['name'])}</h2>
<p class="muted">{e(PROFILE['affiliation'])}</p>
<div class="prose">
<p>大学では音楽サークルを創設して代表を2年間務め、オープンキャンパスの学生スタッフ組織にも参加しています。どちらの現場でも、運営の困りごとをアプリで解決してきました。</p>
<p>大切にしているのは、<b>作る前に業務を棚卸しすること</b>と、<b>当日現場で使う人が説明なしで使えること</b>です。議事録やマニュアルを読み込んで課題を絞り、設計書を書いてから段階的に作り、テストと負荷シナリオで「本番で困らない」ことを確かめてから届けています。</p>
</div>
</div>
<div id="skills">
<p class="eyebrow">Skills</p>
<h2>技術</h2>
<ul class="skill-list">{skills}</ul>
</div>
</div></section>

<section id="contact"><div class="wrap">
<p class="eyebrow">Contact</p>
<h2>連絡先</h2>
<p class="muted">コードはいずれも団体の運用システムのため非公開です（整理券システムを除く）。面接などの場で、画面共有しながら設計や実装を説明できます。</p>
<div class="hero-links">{''.join(contact)}</div>
</div></section>"""
    (ROOT / "index.html").write_text(page(SITE_TITLE, body, 0, PROFILE["summary"]), encoding="utf-8")


# ------------------------------------------------------------------ work page
def build_work(i, w):
    slug, up = w["slug"], "../"
    meta = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in w["meta"])
    toc_items = [("background", "背景と課題"), ("role", "担当"), ("tech", "技術と構成"), ("screens", "画面構成"), ("challenges", "工夫した点"), ("outcome", "成果")]
    toc = "".join(f'<li><a href="#{a}">{t}</a></li>' for a, t in toc_items)
    background = "".join(f"<p>{e(p)}</p>" for p in w["background"])
    role = "".join(f"<li>{e(r)}</li>" for r in w["role"])
    stack = "".join(f"<tr><th>{e(k)}</th><td>{e(v)}</td></tr>" for k, v in w["stack"])
    arch_nodes = []
    for j, (t, d) in enumerate(w["arch"]):
        if j:
            arch_nodes.append('<span class="arrow" aria-hidden="true">→</span>')
        arch_nodes.append(f'<div class="node"><b>{e(t)}</b><span>{e(d)}</span></div>')

    # サイトマップ（全画面の構成）
    sm = []
    count = 0
    for gi, g in enumerate(w["groups"]):
        items = []
        for name, title, desc in g["screens"]:
            if name:
                count += 1
                badge = '<span class="badge">PC</span>' if device_of(slug, name) == "pc" else ""
                items.append(f'<li><a href="#s-{e(name)}">{e(title)}</a>{badge}</li>')
            else:
                items.append(f'<li>{e(title)}<span class="badge">画面写真なし</span></li>')
        sm.append(f'<li><a class="group" href="#g{gi}">{e(g["name"])}</a><span class="path">{e(g["path"])}</span><ul>{"".join(items)}</ul></li>')
    sitemap = f'<nav class="card sitemap" aria-label="画面構成"><ul>{"".join(sm)}</ul></nav>'

    groups = []
    for gi, g in enumerate(w["groups"]):
        shots_sp, shots_pc, text_only = [], [], []
        for name, title, desc in g["screens"]:
            if not name:
                text_only.append(f"<li><b>{e(title)}</b> — {e(desc)}</li>")
                continue
            dev = device_of(slug, name)
            caption = f"{title}：{desc}" if desc else title
            fig = f"""<figure class="shot" id="s-{e(name)}">
<button type="button" data-full="{up}assets/img/{slug}/{e(name)}.webp" data-device="{dev}" data-caption="{e(caption)}" aria-label="{e(title)}を拡大">{img_tag(slug, name, title, up)}</button>
<figcaption><b>{e(title)}</b><span>{e(desc)}</span></figcaption></figure>"""
            (shots_pc if dev == "pc" else shots_sp).append(fig)
        block = f'<div class="screen-group" id="g{gi}"><h3>{e(g["name"])}</h3>'
        if g["desc"]:
            block += f"<p>{e(g['desc'])}</p>"
        if shots_sp:
            block += f'<div class="shots">{"".join(shots_sp)}</div>'
        if shots_pc:
            block += f'<div class="shots pc">{"".join(shots_pc)}</div>'
        if text_only:
            block += ('<p class="small muted" style="margin-top:16px">次の画面もあります（撮影用の見本データでは中身が空のため、写真は省いています）。</p>'
                      f'<ul class="small">{"".join(text_only)}</ul>')
        groups.append(block + "</div>")

    challenges = "".join(
        f'<article class="card challenge"><h3>{e(t)}</h3><dl><dt>課題</dt><dd>{e(p)}</dd><dt>解決</dt><dd>{e(s)}</dd></dl></article>'
        for t, p, s in w["challenges"])
    outcome = "".join(f"<li>{e(o)}</li>" for o in w["outcome"])
    links = "".join(f'<a class="btn ghost" href="{e(u)}">{e(t)} ↗</a>' for t, u in w["links"])

    prev_w, next_w = WORKS[i - 1], WORKS[(i + 1) % len(WORKS)]
    body = f"""<section class="work-hero"><div class="wrap">
<p class="eyebrow">{e(w['subtitle'])}</p>
<h1>{e(w['title'])}</h1>
<p class="lead">{e(w['one_liner'])}</p>
<ul class="tags">{''.join(f'<li>{e(t)}</li>' for t in w['tags'])}</ul>
<dl class="meta">{meta}</dl>
<ul class="toc">{toc}</ul>
</div></section>

<section id="background" style="padding-top:24px"><div class="wrap grid g2">
<div class="prose"><p class="eyebrow">Background</p><h2>背景と課題</h2>{background}</div>
<div id="role" class="prose"><p class="eyebrow">My role</p><h2>担当したこと</h2><ul>{role}</ul></div>
</div></section>

<section id="tech"><div class="wrap">
<p class="eyebrow">Tech</p>
<h2>技術スタックと構成</h2>
<div class="card arch" role="img" aria-label="システム構成図">{''.join(arch_nodes)}</div>
<div class="card" style="margin-top:20px;padding:8px 16px;overflow-x:auto"><table class="stack">{stack}</table></div>
</div></section>

<section id="screens"><div class="wrap">
<p class="eyebrow">Screens</p>
<h2>画面構成（全 {count} 画面）</h2>
<p class="note">ログインが必要なアプリのため、手元で起動して<b>架空のダミーデータ</b>で撮影しました。画像を押すと拡大し、← → キーで前後の画面に移れます。</p>
<div style="margin-top:20px">{sitemap}</div>
{''.join(groups)}
</div></section>

<section id="challenges"><div class="wrap">
<p class="eyebrow">Challenges</p>
<h2>難しかった点と工夫</h2>
<div class="grid">{challenges}</div>
</div></section>

<section id="outcome"><div class="wrap prose">
<p class="eyebrow">Outcome</p>
<h2>成果・リンク</h2>
<ul>{outcome}</ul>
<div class="hero-links">{links}</div>
</div></section>

<section style="padding-top:0"><div class="wrap pager">
<a href="{prev_w['slug']}.html">← {e(prev_w['title'])}</a>
<a href="../index.html#works">作品一覧</a>
<a href="{next_w['slug']}.html">{e(next_w['title'])} →</a>
</div></section>"""
    (ROOT / "works" / f"{slug}.html").write_text(
        page(f"{w['title']} | {PROFILE['name']}", body, 1, w["one_liner"]), encoding="utf-8")


if __name__ == "__main__":
    build_index()
    for i, w in enumerate(WORKS):
        build_work(i, w)
    print("built", 1 + len(WORKS), "pages")
