"""Optional renderer for Dark Echo's existing static build."""
import json
from math import ceil


def entries(build):
    return [json.loads(p.read_text(encoding="utf-8"))
            for p in sorted((build.ROOT / "data/web-engine-v1").glob("*.json"))]


def teaser(build):
    if not entries(build):
        return ""
    return (f'<section class="section"><div class="container section-heading"><div>'
            f'<h2>Dark Echo features</h2><p>Horror fiction, mystery analysis, and historical investigations.</p>'
            f'</div><a href="{build.link("features/index.html")}">Browse features</a></div></section>')


def render(build):
    articles = sorted(entries(build), key=lambda a: (a["date"], a["slug"]), reverse=True)
    if not articles:
        return
    labels = {"horror": "Original horror fiction", "mystery": "Mystery analysis",
              "history": "Historical mystery"}
    listing = []
    for a in articles:
        e, link = build.e, build.link
        path = f'features/{a["slug"]}.html'
        title, deck = e(a["title"]), e(a["description"])
        words = sum(len(p.split()) for section in a["sections"] for p in section["paragraphs"])
        label = labels[a["category"]]
        intro = (f'<article class="reading-layout"><nav class="breadcrumbs" aria-label="Breadcrumb">'
                 f'<a href="{link()}">Home</a><span aria-hidden="true">/</span>'
                 f'<a href="{link("features/index.html")}">Features</a></nav>'
                 f'<header><p class="eyebrow">{label}</p><h1 class="article-title">{title}</h1>'
                 f'<p class="article-deck">{deck}</p><p class="article-meta">'
                 f'<span>By Dark Echo Editorial</span><time datetime="{a["date"]}">{e(build.date(a["date"]))}</time>'
                 f'<span>About {max(1,ceil(words/200))} min read</span></p>{build.share_tools(path)}</header>')
        if a["category"] == "horror":
            intro += '<aside class="notice"><p>Original fiction. The characters and events are invented.</p></aside>'
        first = a["images"][0] if a["images"] else None
        for image in a["images"]:
            rights = image["rights"]
            intro += (f'<figure class="story-illustration"><img class="article-image" src="{link(image["path"])}" '
                      f'width="{image["width"]}" height="{image["height"]}" alt="{e(image["alt"])}">'
                      f'<figcaption>{e(image["caption"])} <a href="{e(rights["source"])}">{e(rights["title"])}</a>'
                      f' by {e(rights["creator"])} · <a href="{e(rights["license_url"])}">{e(rights["license"])}</a>'
                      f' · Resized and converted to WebP.</figcaption></figure>')
        if a["audio"]:
            intro += (f'<section class="notice"><h2>Listen to the article</h2><audio controls preload="none" '
                      f'src="{link(a["audio"]["path"])}"></audio><p>Synthetic narration. The article text is available below.</p></section>')
        body = intro + '<div class="prose">'
        for section in a["sections"]:
            body += f'<section><h2>{e(section["title"])}</h2>' + "".join(f'<p>{e(p)}</p>' for p in section["paragraphs"]) + '</section>'
        if a["sources"]:
            body += '<section><h2>Sources</h2><ul>' + "".join(
                f'<li><a href="{e(src["url"])}">{e(src["label"])}</a></li>' for src in a["sources"]) + '</ul></section>'
        if a["internal_links"] or a["video"]:
            body += '<section class="related-box"><h2>Related reading and viewing</h2><ul>'
            body += "".join(f'<li><a href="{link(item["path"])}">{e(item["label"])}</a></li>' for item in a["internal_links"])
            if a["video"]:
                video = a["video"]
                body += f'<li><a href="{e(video["url"])}">{e(video["title"])} on YouTube</a></li>'
            body += '</ul></section>'
        body += '</div></article>'
        social = first["path"] if first else "assets/brand/atmosphere.webp"
        schema = {"@context": "https://schema.org", "@type": "BlogPosting" if a["category"] == "horror" else "Article",
                  "headline": a["title"], "description": a["description"], "datePublished": a["date"],
                  "dateModified": a["date"], "articleSection": label, "inLanguage": "en", "wordCount": words,
                  "mainEntityOfPage": build.canonical(path), "image": build.BASE + social,
                  "author": {"@type":"Organization","name":"Dark Echo Editorial","url":build.canonical("about.html")},
                  "publisher": {"@type":"Organization","name":"Dark Echo","url":build.BASE}}
        build.write_page(path, a["title"] + " | Dark Echo", a["description"], body, active="mysteries",
                         schema=schema, social=social, article=True, modified=a["date"])
        listing.append(f'<article class="story-card"><div class="card-body"><span class="label">{label}</span>'
                       f'<h2><a href="{link(path)}">{title}</a></h2><p>{deck}</p></div></article>')
    build.write_page("features/index.html", "Features | Dark Echo", "Dark Echo horror fiction, mystery analysis, and historical investigations.",
                     '<div class="container"><header class="page-intro"><h1>Dark Echo features</h1></header>'
                     '<div class="story-grid">'+"".join(listing)+'</div></div>', active="mysteries")
