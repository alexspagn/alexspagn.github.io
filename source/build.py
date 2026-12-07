"""Rebuild the four static pages from this directory. Uses Python's standard library."""
from hashlib import sha256
from html import escape as h
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STYLE_VERSION = sha256((ROOT / "assets/site.css").read_bytes()).hexdigest()[:12]
SCRIPT_VERSION = sha256((ROOT / "assets/compare.js").read_bytes()).hexdigest()[:12]
PAPERS = json.loads((ROOT / "source/papers.json").read_text())
HOST = "https://alexspagn.github.io/"
EMAIL = "alessio.spagnoletti@etu.u-paris.fr"
LINKEDIN = "https://www.linkedin.com/in/alessio-spagnoletti/"
SCHOLAR = "https://scholar.google.com/citations?user=Xmr-06oAAAAJ"
CV = "Alessio-Spagnoletti-CV.pdf"
NAME = "Alessio Spagnoletti"

def arrow(external=False):
    return '<span class="arrow" aria-hidden="true">' + ('↗' if external else '→') + '</span>'

def header(base):
    home = base + "index.html" if base else ""
    return f'''<a href="#main" class="skip">Skip to content</a>
<header><div class="wrap bar">
<a class="brand" href="{home or './'}" aria-label="Alessio Spagnoletti home"><span class="monogram" aria-hidden="true">as<span>.</span></span><span class="brand-name">{NAME}</span></a>
<nav aria-label="Main navigation"><a href="{home}#research">Research</a><a href="{home}#about">About</a><a class="nav-cv" href="{base}{CV}" aria-label="Curriculum vitae (PDF)">CV {arrow(True)}</a></nav>
</div></header>'''

def profile_icons(base):
    profiles = [("LinkedIn", LINKEDIN, "linkedin"), ("Google Scholar", SCHOLAR, "google-scholar")]
    return '<span class="profile-icons">' + "".join(
        f'<a href="{url}" aria-label="{name}" title="{name}"><img src="{base}assets/profiles/{icon}.svg" width="21" height="21" alt=""></a>'
        for name, url, icon in profiles
    ) + "</span>"


def footer(base):
    return f'''<footer><div class="wrap footer-inner"><span>{NAME}</span><div><a href="mailto:{EMAIL}">Email</a><a href="https://github.com/alexspagn">GitHub {arrow(True)}</a>{profile_icons(base)}</div></div></footer>'''

def document(title, desc, base, path, body):
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{h(title)}</title><meta name="description" content="{h(desc)}">
<link rel="canonical" href="{HOST}{path}"><link rel="icon" href="{base}assets/icon.png" type="image/png">
<meta name="theme-color" content="#f8f6f0"><meta property="og:type" content="website"><meta property="og:title" content="{h(title)}"><meta property="og:description" content="{h(desc)}"><meta property="og:url" content="{HOST}{path}">
<meta property="og:image" content="{HOST}og.png"><meta property="og:image:alt" content="Alessio Spagnoletti — Computational imaging"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{base}assets/site.css?v={STYLE_VERSION}"><script src="{base}assets/compare.js?v={SCRIPT_VERSION}" defer></script></head>
<body>{header(base)}{body}{footer(base)}</body></html>
'''

def authors(p):
    return ", ".join("<strong>" + h(a) + "</strong>" if a == NAME else h(a) for a in p["authors"])

def project_url(p):
    return p.get("url") or "projects/" + p["slug"] + ".html"

def row(p):
    url = project_url(p)
    return f'''<article class="paper-row">
<a class="thumb {p['thumb']}" href="{url}" aria-label="{h(p['short'])} project page"><img src="assets/{p['thumb']}.webp" alt="" loading="lazy" decoding="async" width="160" height="120"></a>
<div class="paper-info"><div class="metadata"><span>{p['year']}</span><span class="dot">·</span><span>{h(p['venue'])}</span></div>
<h3><a href="{url}" title="{h(p['title'])}">{h(p['display'])}</a></h3><p class="subtitle">{h(p['subtitle'])}</p><p class="authors">{authors(p)}</p></div>
<div class="row-links"><a href="{url}" aria-label="{h(p['short'])} project page">Project page {arrow(bool(p.get('url')))}</a>
<a class="quiet" href="https://arxiv.org/abs/{p['arxiv']}" aria-label="{h(p['short'])} paper on arXiv">arXiv {arrow(True)}</a></div></article>'''

def comparison_gallery():
    examples = [
        ("LATINO-PRO", "measurement", "reconstruction",
         "Blurred observation of a tabby cat.", "Restored tabby cat with fine detail around its eyes and whiskers."),
        ("BAM!", "comparisons/bam-observation", "comparisons/bam-restoration",
         "Low-resolution observation of palm trees on a beach.", "BAM posterior sample for fourfold super-resolution of the beach scene."),
        ("LVTINO", "comparisons/lvtino-observation", "comparisons/lvtino-restoration",
         "Low-resolution observation of a street with moving traffic.", "Restored frame of the same street at the same instant."),
    ]
    project_urls = {p["short"]: p["url"] for p in PAPERS if "url" in p}
    slides = []
    for index, (method, before, after, before_alt, after_alt) in enumerate(examples):
        is_video = method == "LVTINO"
        def layer(asset, alt, half):
            canvas = f'<canvas class="movie-layer" data-half="{half}" width="640" height="384" aria-hidden="true"></canvas>' if is_video else ""
            return f'<img src="assets/{asset}.webp" alt="{h(alt)}">{canvas}'
        clip = '''<video class="pair-source" aria-hidden="true" muted playsinline loop preload="none" src="assets/comparisons/lvtino-pair.mp4"></video>
<button type="button" class="clip-toggle" hidden>Play video</button>''' if is_video else ""
        slides.append(f'''<figure class="demo-slide" data-method="{method}"{' hidden' if index else ''}>
<div class="image-compare" data-compare>
{layer(after, after_alt, 0)}
<div class="degraded">{layer(before, before_alt, 1)}</div>
<span class="image-tag left">Observation</span><span class="image-tag right">Restoration</span>
<div class="divider" aria-hidden="true"><span>‹&nbsp;›</span></div>
<input class="slider" type="range" min="0" max="100" value="47" hidden aria-label="Compare the observation and the {method} restoration" aria-valuetext="47 percent observation">
{clip}</div><figcaption><a href="{project_urls[method]}" aria-label="{method} project page">{method} {arrow(True)}</a></figcaption></figure>''')
    return f'''<section class="demo" data-gallery aria-roledescription="carousel" aria-label="Restoration comparisons for LATINO-PRO, BAM! and LVTINO">
{''.join(slides)}
<div class="gallery-controls" hidden>
<button type="button" class="rotation" aria-label="Pause slideshow" title="Pause slideshow"><span aria-hidden="true"></span></button>
<button type="button" class="previous" aria-label="Previous comparison" title="Previous comparison">‹</button>
<span class="position" aria-hidden="true">1 / {len(slides)}</span>
<button type="button" class="next" aria-label="Next comparison" title="Next comparison">›</button></div>
<span class="sr-only" aria-live="polite" aria-atomic="true"></span></section>'''


def homepage():
    body = f'''<main id="main" class="wrap">
<section class="hero" aria-labelledby="name">
<div class="intro">
<h1 id="name">Alessio <em>Spagnoletti</em></h1>
<p class="intro-copy">I’m a PhD candidate at Université Paris Cité. I study how generative models can recover images and video from incomplete or noisy measurements.</p>
<div class="hero-links"><a class="button" href="#research">Explore my research <span aria-hidden="true">↓</span></a><a class="text-link" href="{CV}">View CV <span class="file-type">PDF</span></a>
{profile_icons('')}</div></div>
{comparison_gallery()}
</section>
<section class="research" id="research" aria-labelledby="research-title"><div class="section-top"><h2 id="research-title">Research papers</h2><span class="period">2024–2026</span></div>
<div class="papers">{''.join(row(p) for p in PAPERS)}</div></section>
<section class="about" id="about" aria-labelledby="about-title"><div><p class="eyebrow"><span class="rule"></span>Background</p><h2 id="about-title">About me</h2></div>
<div><p>I’m a doctoral researcher in applied mathematics at MAP5, Université Paris Cité, supervised by <a href="https://scholar.google.com/citations?user=e1pFlV0AAAAJ" aria-label="Andrés Almansa on Google Scholar">Andrés Almansa</a> and <a href="https://scholar.google.com/citations?user=ep85sxQAAAAJ" aria-label="Marcelo Pereyra on Google Scholar">Marcelo Pereyra</a>. I work on Bayesian inverse problems, diffusion and consistency models, and computational imaging.</p>
<p>Before my PhD, I studied mathematics at the Università di Pisa and Scuola Normale Superiore and spent a year in the MVA program at ENS Paris-Saclay. During my research internship at the AstroParticule &amp; Cosmologie (APC) laboratory and the Instituto de Astrofísica de Canarias (IAC), I worked on reconstructing galaxy images from telescope observations.</p>
<div class="about-links"><a class="text-link" href="mailto:{EMAIL}">{EMAIL}</a><a class="text-link" href="{CV}">Full CV <span class="file-type">PDF</span></a></div></div></section>
</main>'''
    return document(NAME + " · Computational Imaging", "Research papers, project pages and CV of Alessio Spagnoletti, PhD candidate in applied mathematics at Université Paris Cité.", "", "", body)

def project(p):
    title, desc = p["title"], p["summary"]
    canonical_path = "projects/" + p["slug"] + ".html"
    code_link = f'<a class="text-link" href="{p["code"]}">Code on GitHub {arrow(True)}</a>' if "code" in p else ""
    sections = "".join(f'<section><h2>{h(head)}</h2><p>{h(text)}</p></section>' for head,text in p["sections"])
    body = f'''<main id="main" class="wrap detail"><a class="back" href="../index.html#research"><span aria-hidden="true">←</span> All research papers</a>
<div class="detail-title"><p class="eyebrow"><span class="rule"></span>{h(p['venue'])} · {p['year']}</p><h1>{h(title)}</h1>
<p class="byline">{authors(p)}</p><p class="deck">{h(desc)}</p>
<div class="resources"><a class="button" href="https://arxiv.org/abs/{p['arxiv']}">Read the paper {arrow(True)}</a><a class="text-link" href="https://arxiv.org/pdf/{p['arxiv']}">Paper PDF {arrow(True)}</a>{code_link}</div></div>
<figure class="project-figure"><div><img src="../assets/{p['thumb']}-figure.webp" alt="{h(p['figureAlt'])}"></div><figcaption>{h(p['caption'])}</figcaption></figure>
<div class="paper-body">{sections}</div><a class="back bottom-back" href="../index.html#research">← All research papers</a></main>'''
    return document(title + " | " + NAME, desc, "../", canonical_path, body)

if __name__ == "__main__":
    (ROOT / "index.html").write_text(homepage())
    (ROOT / "projects").mkdir(exist_ok=True)
    for paper in PAPERS:
        if "slug" in paper:
            (ROOT / "projects" / (paper["slug"] + ".html")).write_text(project(paper))
