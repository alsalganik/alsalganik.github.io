import json
from collections import Counter, defaultdict
from html import escape
from pathlib import Path

from site_data import (
    AWARDS,
    COAUTHORED_PUBLICATIONS,
    TELEGRAMS,
    TEACHING,
    SKILLS,
    EDUCATION,
    EXPERIENCE,
    GRANTS,
    OBSERVING_PROGRAMS,
    OBSERVING_TARGETS,
    PRESS,
    PUBLICATIONS,
    SERVICE,
    SITE,
    TALKS,
)


ROOT = Path(__file__).resolve().parents[1]
BUILD_DATE = SITE["updated"]
PUBLICATION_BY_SLUG = {publication["slug"]: publication for publication in PUBLICATIONS}
NAV_ITEMS = [
    ("/", "Home"),
    ("/publications/", "Publications"),
    ("/cv/", "CV"),
    ("/contact/", "Contact"),
]


def page_url(path):
    if path.startswith("http"):
        return path
    if path == "/":
        return SITE["domain"] + "/"
    return SITE["domain"] + path


def write_page(path, content):
    destination = ROOT / path.lstrip("/")
    if path.endswith("/"):
        destination = destination / "index.html"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(content, encoding="utf-8")


def attrs(**kwargs):
    bits = []
    for key, value in kwargs.items():
        if value is None:
            continue
        bits.append(f'{key}="{escape(str(value), quote=True)}"')
    return " ".join(bits)


def external_link(url, label):
    return (
        f'<a href="{escape(url, quote=True)}" target="_blank" '
        f'rel="noopener noreferrer">{escape(label)}</a>'
    )


def paragraph(text):
    return f"<p>{escape(text)}</p>"


def format_authors(authors):
    return ", ".join(authors)


def breadcrumb_html(items):
    crumbs = []
    for label, path in items[:-1]:
        crumbs.append(f'<a href="{escape(path, quote=True)}">{escape(label)}</a>')
    crumbs.append(escape(items[-1][0]))
    return " / ".join(crumbs)


def person_json_ld():
    return {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": SITE["name"],
        "givenName": "Alexander",
        "familyName": "Salganik",
        "jobTitle": SITE["job_title"],
        "description": SITE["description"],
        "url": page_url("/"),
        "image": page_url("/photo.jpg"),
        "email": [f"mailto:{entry['address']}" for entry in SITE["emails"]],
        "affiliation": {
            "@type": "CollegeOrUniversity",
            "name": SITE["institution"],
            "url": SITE["institution_url"],
        },
        "alumniOf": {"@type": "CollegeOrUniversity", "name": SITE["alumni_of"]},
        "sameAs": [SITE["orcid"], SITE["university_profile"], SITE["ads"]],
        "knowsAbout": SITE["keywords"][1:],
    }


def breadcrumb_json_ld(items):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": index + 1,
                "name": label,
                "item": page_url(path),
            }
            for index, (label, path) in enumerate(items)
        ],
    }


def website_json_ld():
    return {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": SITE["name"],
        "url": page_url("/"),
        "description": SITE["description"],
    }


def collection_json_ld(name, path, urls):
    return {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": name,
        "url": page_url(path),
        "isPartOf": website_json_ld(),
        "mainEntity": {
            "@type": "ItemList",
            "itemListElement": [
                {"@type": "ListItem", "position": index + 1, "url": page_url(url)}
                for index, url in enumerate(urls)
            ],
        },
    }




def sorted_publications():
    # Preserve the editorial order in site_data within each publication year.
    return sorted(PUBLICATIONS, key=lambda item: item["year"], reverse=True)


def sorted_talks():
    return sorted(TALKS, key=lambda item: item["sort_date"], reverse=True)


def programs_by_facility():
    grouped = defaultdict(list)
    for program in sorted(OBSERVING_PROGRAMS, key=lambda item: (item["year"], item["title"]), reverse=True):
        grouped[program["facility"]].append(program)
    return grouped










def pub_ref(publication):
    if publication.get("volume"):
        return f"{publication['volume']}, {publication['page']}"
    return publication.get("status", "in press")


def pub_cite(publication, key="journal"):
    if publication.get("volume"):
        return f"<i>{escape(publication[key])}</i> {escape(pub_ref(publication))}"
    return escape(publication.get("status", "in press"))


def pub_link_label(publication):
    if publication.get("doi"):
        return "doi:" + publication["doi"]
    return "arXiv:" + publication["url"].rsplit("/", 1)[-1]


def publication_path(publication):
    return publication["url"]


def render_head(title, description, path, *, keywords=None, json_ld=None, og_type="website"):
    metadata_keywords = list(SITE["keywords"])
    if keywords:
        metadata_keywords.extend(keywords)
    metadata_keywords = sorted(dict.fromkeys(metadata_keywords))
    structured_data = "\n".join(
        f'<script type="application/ld+json">{json.dumps(item, ensure_ascii=False)}</script>'
        for item in (json_ld or [])
    )
    canonical = page_url(path)
    return f"""<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{escape(title)}</title>
<meta name="description" content="{escape(description, quote=True)}" />
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1" />
<meta name="author" content="{escape(SITE['name'], quote=True)}" />
<meta name="keywords" content="{escape(', '.join(metadata_keywords), quote=True)}" />
<link rel="canonical" href="{escape(canonical, quote=True)}" />
<link rel="alternate" hreflang="en" href="{escape(canonical, quote=True)}" />
<link rel="preload" as="image" href="/photo.jpg" />
<link rel="sitemap" type="application/xml" href="{escape(page_url('/sitemap.xml'), quote=True)}" />
<meta name="theme-color" content="#f8fafc" />
<meta property="og:locale" content="en_US" />
<meta property="og:title" content="{escape(title, quote=True)}" />
<meta property="og:description" content="{escape(description, quote=True)}" />
<meta property="og:type" content="{escape(og_type, quote=True)}" />
<meta property="og:url" content="{escape(canonical, quote=True)}" />
<meta property="og:image" content="{escape(page_url('/photo.jpg'), quote=True)}" />
<meta property="og:image:alt" content="Portrait of Alexander Salganik, astrophysicist" />
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="{escape(title, quote=True)}" />
<meta name="twitter:description" content="{escape(description, quote=True)}" />
<meta name="twitter:image" content="{escape(page_url('/photo.jpg'), quote=True)}" />
<meta name="twitter:image:alt" content="Portrait of Alexander Salganik, astrophysicist" />
<link rel="icon" type="image/svg+xml" href="/assets/favicon.svg" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
<link rel="stylesheet" href="/assets/style.css" />
{structured_data}
</head>"""


def render_header(active_path, hero=False):
    nav_items = []
    for path, label in NAV_ITEMS:
        current_attr = " aria-current='page'" if path == active_path else ""
        nav_items.append(
            f'<a href="{escape(path, quote=True)}"{current_attr}>{escape(label)}</a>'
        )
    nav = "".join(nav_items)
    hero_markup = ""
    if hero:
        hero_markup = f"""
<section class="hero">
  <img src="/photo.jpg" alt="Alexander Salganik, PhD student in astrophysics" width="188" height="188" fetchpriority="high" />
  <div>
    <h1>{escape(SITE['name'])}</h1>
    <p class="subtitle">{escape(SITE['job_title'])} — {escape(SITE['institution'])}, {escape(SITE['location'])}</p>
    <address class="actions" style="font-style:normal">
      <a class="btn primary" href="/cv/Alexander_Salganik_CV.pdf" type="application/pdf" download>Download CV (PDF)</a>
      <a class="btn" href="mailto:{escape(SITE['emails'][0]['address'], quote=True)}">{escape(SITE['emails'][0]['address'])}</a>
      <a class="btn" href="{escape(SITE['orcid'], quote=True)}" rel="me noopener noreferrer" target="_blank">ORCID</a>
    </address>
  </div>
</section>"""
    return f"""
<a class="skip-link" href="#content">Skip to content</a>
<header class="site-header">
  <div class="container">
    <div class="topbar">
      <nav class="nav" aria-label="Primary navigation">{nav}</nav>
    </div>
    {hero_markup}
  </div>
</header>"""


def render_footer():
    return f"""
<footer class="site-footer">
  <div class="container">
    <div class="small">© 2026 {escape(SITE['name'])}. All rights reserved.</div>
  </div>
</footer>"""


def render_layout(title, description, path, body, *, keywords=None, json_ld=None, og_type="website", active_path="/", hero=False):
    return f"""<!doctype html>
<html lang="en" prefix="og: https://ogp.me/ns#">
{render_head(title, description, path, keywords=keywords, json_ld=json_ld, og_type=og_type)}
<body>
{render_header(active_path, hero=hero)}
{body}
{render_footer()}
</body>
</html>
"""






def talk_items(talks, show_publication=True):
    rows = []
    for talk in talks:
        meta = ""
        if show_publication and talk.get("publication_slug"):
            publication = PUBLICATION_BY_SLUG[talk["publication_slug"]]
            meta = (
                f'<p class="muted small">Related publication: '
                f'<a href="{escape(publication_path(publication), quote=True)}">{escape(publication["title"])}</a></p>'
            )
        rows.append(
            f"""
<div class="card stacked-card">
  <div class="row">
    <div class="item-main">
      <b>{escape(talk['title'])}</b>
      <div class="muted">{escape(talk['event'])}</div>
      {meta}
    </div>
    <div class="item-meta"><span class="date-badge">{escape(talk['date_label'])}</span></div>
  </div>
</div>"""
        )
    return "".join(rows)


def program_items(programs, *, show_facility=True):
    rows = []
    for program in programs:
        if program["facility"] in {"Swift", "NICER"}:
            targets = ", ".join(program["targets"])
            label = f"<b>{escape(program['facility'])}</b><br />" if show_facility else ""
            rows.append(f'<p>{label}{escape(targets)}</p>')
            continue
        program_meta = " · ".join(
            escape(part)
            for part in [program["role"], program.get("program_type", "Observing program")]
            if part
        )
        rows.append(
            f"""
<div class="card stacked-card">
  <div class="row">
    <div class="item-main">
      <b>{escape(program['facility'])}</b>
      <div>{escape(program['title'])}</div>
      <div class="muted small">{program_meta}</div>
    </div>
    <div class="item-meta"><span class="date-badge">{escape(program['date_label'])}</span></div>
  </div>
</div>"""
        )
    return "".join(rows)


def build_home():
    publications = sorted_publications()
    talks = sorted_talks()
    selected = "".join(
        f'''<li class="paper-row">
          <div class="paper-meta">{escape(publication['date_label'])} · {pub_cite(publication, 'journal_short')}{' · Latest' if index == 0 else ''}</div>
          <h3><a href="{escape(publication_path(publication), quote=True)}">{escape(publication['title'])}</a></h3>
        </li>'''
        for index, publication in enumerate(publications[:3])
    )
    body = f"""
<main id="content" class="container profile-layout">
  <aside class="profile-sidebar" aria-label="Academic profile">
    <img class="profile-photo" src="/photo.jpg" alt="Alexander Salganik" width="112" height="112" fetchpriority="high" />
    <h1>{escape(SITE['name'])}</h1>
    <p class="profile-role">{escape(SITE['job_title'])}</p>
    <p class="muted small">{escape(SITE['institution'])}<br />{escape(SITE['location'])}</p>
    <a class="btn primary" href="/cv/Alexander_Salganik_CV.pdf" type="application/pdf" download>Download CV (PDF)</a>
    <address class="profile-contact">
      <a href="mailto:{escape(SITE['emails'][0]['address'], quote=True)}">{escape(SITE['emails'][0]['address'])}</a>
      <a href="{escape(SITE['orcid'], quote=True)}" rel="me noopener noreferrer" target="_blank">ORCID</a>
    </address>
    <p class="profile-update muted small">Updated <time datetime="{escape(SITE['updated'], quote=True)}">{escape(SITE['updated'])}</time></p>
  </aside>

  <div class="profile-content">
    <section class="research-intro" aria-labelledby="research-heading">
      <div class="eyebrow">High-energy astrophysics</div>
      <h2 id="research-heading">X-ray pulsars &amp; magnetized neutron stars</h2>
      <p>{escape(SITE['hero_summary'])}</p>
      <p>{escape(SITE['research_summary'])}</p>
      <p>{escape(SITE['collaboration_summary'])}</p>
    </section>

    <nav class="profile-metrics" aria-label="Research and activity">
      <a href="/publications/"><strong>{len(publications)}</strong><span>First-author papers</span></a>
      <a href="/observing-programs/"><strong>{len(OBSERVING_PROGRAMS)}</strong><span>PI programs</span></a>
      <a href="/talks/"><strong>{len(talks)}</strong><span>Talks</span></a>
    </nav>

    <section class="selected-papers" aria-labelledby="papers-heading">
      <div class="section-heading">
        <h2 id="papers-heading">Recent publications</h2>
        <a href="/publications/">View all papers</a>
      </div>
      <ul class="paper-list">{selected}</ul>
    </section>
  </div>
</main>"""
    json_ld = [person_json_ld(), website_json_ld()]
    return render_layout(
        f"{SITE['name']} — {SITE['headline']}",
        (
            f"{SITE['name']} is a high-energy astrophysicist at the "
            f"{SITE['institution']} working on X-ray pulsars, accreting neutron "
            "stars, timing, spectroscopy, and X-ray polarimetry."
        ),
        "/",
        body,
        keywords=["research overview", "academic profile", "observing programs", "publications"],
        json_ld=json_ld,
        og_type="profile",
        active_path="/",
        hero=False,
    )






def coauthored_items():
    rows = []
    for paper in COAUTHORED_PUBLICATIONS:
        link = ""
        if paper["url"]:
            label = ("doi:" + paper["url"].removeprefix("https://doi.org/")
                     if "doi.org/" in paper["url"]
                     else "arXiv:" + paper["url"].rsplit("/", 1)[-1])
            link = external_link(paper["url"], label)
        rows.append(f'''<li class="list-row">
  <div class="item-main"><b>{escape(paper['title'])}</b><br />
    <span class="muted">{escape(paper['authors'])}</span><br />
    {escape(paper['citation'])}. {link}</div>
  <div class="item-meta"><span class="date-badge">{paper['year']}</span></div>
</li>''')
    return "".join(rows)


def telegram_items():
    return "".join(
        f'''<li class="list-row">
  <div class="item-main"><b>{escape(item['title'])}</b><br />
    <span class="muted">{escape(item['authors'])}</span><br />
    {external_link(item['url'], 'ATel #' + item['number'])}</div>
  <div class="item-meta"><span class="date-badge">{item['year']}</span></div>
</li>'''
        for item in TELEGRAMS
    )


def build_publications_index():
    path = "/publications/"
    publications = sorted_publications()
    list_items = []
    for publication in publications:
        list_items.append(
            f"""
<li id="{escape(publication['slug'], quote=True)}" class="list-row">
  <div class="item-main">
    <b><a href="{escape(publication_path(publication), quote=True)}">{escape(publication['title'])}</a></b><br />
    <span class="muted">{escape(format_authors(publication['authors']))}</span><br />
    {pub_cite(publication, 'journal_short')}.
    <a href="{escape(publication['url'], quote=True)}" rel="noopener noreferrer" target="_blank">{pub_link_label(publication)}</a>
  </div>
  <div class="item-meta"><span class="date-badge">{escape(publication['date_label'])}</span></div>
</li>"""
        )
    body = f"""
<main id="content" class="container">
  <div class="page-title">
    <div class="breadcrumbs">{breadcrumb_html([('Home', '/'), ('Publications', path)])}</div>
    <h1>Publications</h1>
    <p class="lead">10 first-author papers, 12 co-authored papers and 7 Astronomer’s Telegrams.</p>
  </div>

  <section class="section" id="publications-list">
    <h2 class="section-title">First-author papers</h2>
    <p>10 papers: 7 published, 2 in press and 1 submitted.</p>
    <ol class="pub">
      {''.join(list_items)}
    </ol>
  </section>

  <section class="section" id="coauthored-papers">
    <h2 class="section-title">Co-authored papers</h2>
    <ol class="pub">{coauthored_items()}</ol>
  </section>

  <section class="section" id="astronomers-telegrams">
    <h2 class="section-title">Astronomer’s Telegrams</h2>
    <p>7 telegrams, including 4 as first author.</p>
    <ol class="pub">{telegram_items()}</ol>
    <p>{external_link(SITE['ads'], 'Browse publications on NASA ADS')}</p>
  </section>
</main>"""
    json_ld = [
        person_json_ld(),
        breadcrumb_json_ld([("Home", "/"), ("Publications", path)]),
        collection_json_ld("First-author publications", path, [publication_path(publication) for publication in publications]),
    ]
    return render_layout(
        "Publications | Alexander Salganik",
        "First-author and co-authored publications and Astronomer’s Telegrams by Alexander Salganik, with publication statuses and DOI/arXiv identifiers.",
        path,
        body,
        keywords=["publications", "first-author papers", "DOI"],
        json_ld=json_ld,
        active_path="/publications/",
    )




def build_observing_programs_page():
    path = "/observing-programs/"
    grouped = programs_by_facility()
    facility_counts = Counter(program["facility"] for program in OBSERVING_PROGRAMS)
    facility_slugs = {
        facility: facility.lower().replace(" ", "-")
        for facility in dict.fromkeys([*grouped, *OBSERVING_TARGETS])
    }
    facility_cards = "".join(
        f"""
<div class="card">
  <h2>{escape(facility)}</h2>
  <p class="muted">{count} PI programs</p>
</div>"""
        for facility, count in facility_counts.items()
        if facility not in OBSERVING_TARGETS
    )
    facility_sections = []
    for facility in facility_slugs:
        if facility in OBSERVING_TARGETS:
            content = paragraph(", ".join(OBSERVING_TARGETS[facility]))
        else:
            content = program_items(grouped[facility], show_facility=False)
        facility_sections.append(
            f"""
<section class="section" id="{escape(facility_slugs[facility], quote=True)}">
  <h2 class="section-title">{escape(facility)}</h2>
  <div class="stacked-list">
    {content}
  </div>
</section>"""
        )
    body = f"""
<main id="content" class="container">
  <div class="page-title">
    <div class="breadcrumbs">{breadcrumb_html([('Home', '/'), ('Observing Programs', path)])}</div>
    <h1>Observing Programs</h1>
    <p class="lead">12 accepted observing programs as PI, including four IXPE General Observer programs totaling 1.6 Ms and approximately 600 ks of Director’s Discretionary Time. Additional Swift and NICER target lists are shown below.</p>
  </div>

  <section class="section">
    <div class="grid three">{facility_cards}</div>
  </section>

  {''.join(facility_sections)}
</main>"""
    json_ld = [
        person_json_ld(),
        breadcrumb_json_ld([("Home", "/"), ("Observing Programs", path)]),
        collection_json_ld(
            "Observing programs",
            path,
            [f"/observing-programs/#{slug}" for slug in facility_slugs.values()],
        ),
    ]
    return render_layout(
        "Observing Programs | Alexander Salganik",
        "PI observing programs by Alexander Salganik across NuSTAR, IXPE, Insight-HXMT, Swift, and NICER.",
        path,
        body,
        keywords=["observing programs", "NuSTAR", "IXPE", "Insight-HXMT", "Swift", "NICER"],
        json_ld=json_ld,
        active_path="/observing-programs/",
    )


def build_talks_page():
    path = "/talks/"
    talks = sorted_talks()
    grouped = defaultdict(list)
    for talk in talks:
        grouped[talk["title"]].append(talk)
    sections = []
    for title, items in grouped.items():
        related = None
        if items[0].get("publication_slug"):
            related = PUBLICATION_BY_SLUG[items[0]["publication_slug"]]
        related_markup = ""
        if related:
            related_markup = (
                f'<p class="muted">Related publication: '
                f'<a href="{escape(publication_path(related), quote=True)}">{escape(related["title"])}</a></p>'
            )
        entries = "".join(
            f"""
<li class="list-row">
  <div class="item-main">{escape(item['event'])}</div>
  <div class="item-meta"><span class="date-badge">{escape(item['date_label'])}</span></div>
</li>"""
            for item in items
        )
        sections.append(
            f"""
<section class="section">
  <h2 class="section-title">{escape(title)}</h2>
  {related_markup}
  <ul class="compact-list">{entries}</ul>
</section>"""
        )
    body = f"""
<main id="content" class="container">
  <div class="page-title">
    <div class="breadcrumbs">{breadcrumb_html([('Home', '/'), ('Talks', path)])}</div>
    <h1>Talks</h1>
    <p class="lead">15 talks, including 5 invited talks and seminars, on X-ray pulsars, timing transitions, accretion and polarization methods.</p>
  </div>

  {''.join(sections)}
</main>"""
    json_ld = [
        person_json_ld(),
        breadcrumb_json_ld([("Home", "/"), ("Talks", path)]),
        collection_json_ld("Talks", path, ["/publications/"]),
    ]
    return render_layout(
        "Talks | Alexander Salganik",
        "Conference talks and invited talks by Alexander Salganik on X-ray pulsars, timing transitions, accretion regimes, and X-ray polarimetry.",
        path,
        body,
        keywords=["talks", "conference presentations", "invited talks"],
        json_ld=json_ld,
        active_path="/talks/",
    )


def render_timeline_cards(items, label_key="date_label", title_key="title"):
    cards = []
    for item in items:
        details = [item[key] for key in ("description", "amount") if item.get(key)]
        detail_html = ""
        if details:
            detail_html = f'<div class="muted small">{escape(" · ".join(details))}</div>'
        cards.append(
            f"""
<div class="card">
  <div class="row">
    <div class="item-main">{escape(item[title_key])}{detail_html}</div>
    <div class="item-meta">{f'<span class="date-badge">{escape(item[label_key])}</span>' if item.get(label_key) else ''}</div>
  </div>
</div>"""
        )
    return "".join(cards)


def build_cv_page():
    path = "/cv/"
    awards_markup = []
    for award in AWARDS:
        label = escape(award["title"])
        if award.get("url"):
            label = (
                f'{label} '
                f'(<a href="{escape(award["url"], quote=True)}" target="_blank" rel="noopener noreferrer">{escape(award["link_label"])}</a>)'
            )
        awards_markup.append(
            f"""
<div class="card">
  <div class="row">
    <div class="item-main">{label}</div>
    <div class="item-meta"><span class="date-badge">{escape(award['date_label'])}</span></div>
  </div>
</div>"""
        )
    education_markup = "".join(
        f"""
<div class="card">
  <div class="row">
    <div class="item-main"><b>{escape(item['institution'])}</b><div class="muted">{escape(item['detail'])}</div></div>
    <div class="item-meta"><span class="date-badge">{escape(item['date_label'])}</span></div>
  </div>
</div>"""
        for item in EDUCATION
    )
    experience_markup = "".join(
        f"""
<div class="card">
  <div class="row">
    <div class="item-main"><b>{escape(item['institution'])}</b><div class="muted">{escape(item['detail'])}</div></div>
    <div class="item-meta"><span class="date-badge">{escape(item['date_label'])}</span></div>
  </div>
</div>"""
        for item in EXPERIENCE
    )
    service_markup = "".join(
        f"""
<div class="card">
  <div class="row">
    <div class="item-main">{escape(item['title'])}</div>
    <div class="item-meta">{f'<span class="date-badge">{escape(item["date_label"])}</span>' if item.get('date_label') else ''}</div>
  </div>
</div>"""
        for item in SERVICE
    )
    press_markup = "".join(
        f"""
<div class="card">
  <div class="row">
    <div class="item-main"><a href="{escape(item['url'], quote=True)}" target="_blank" rel="noopener noreferrer">{escape(item['title'])}</a></div>
    <div class="item-meta"><span class="date-badge">{escape(item['date_label'])}</span></div>
  </div>
</div>"""
        for item in PRESS
    )
    body = f"""
<main id="content" class="container">
  <div class="page-title">
    <div class="breadcrumbs">{breadcrumb_html([('Home', '/'), ('CV', path)])}</div>
    <h1>CV</h1>
    <p class="lead">Education, research experience, teaching and mentoring, grants, technical skills, awards and professional service.</p>
  </div>

  <div class="cta-strip">
    <div>
      <b>Download the complete CV</b>
      <div class="muted small">Updated November 2026. PDF version for applications and sharing.</div>
    </div>
    <a class="btn primary" href="/cv/Alexander_Salganik_CV.pdf" type="application/pdf" download>Download CV (PDF)</a>
  </div>

  <section class="section">
    <h2 class="section-title">Grants</h2>
    <div class="stacked-list">{render_timeline_cards(GRANTS)}</div>
  </section>

  <section class="section">
    <h2 class="section-title">Awards and honors</h2>
    <div class="stacked-list">{''.join(awards_markup)}</div>
  </section>

  <section class="section">
    <h2 class="section-title">Education</h2>
    <div class="stacked-list">{education_markup}</div>
  </section>

  <section class="section">
    <h2 class="section-title">Research experience</h2>
    <div class="stacked-list">{experience_markup}</div>
  </section>

  <section class="section">
    <h2 class="section-title">Teaching and mentoring</h2>
    <div class="stacked-list">{render_timeline_cards(TEACHING)}</div>
  </section>

  <section class="section">
    <h2 class="section-title">Technical skills and languages</h2>
    <div class="stacked-list">{render_timeline_cards(SKILLS)}</div>
  </section>

  <section class="section">
    <h2 class="section-title">Professional service and memberships</h2>
    <div class="stacked-list">{service_markup}</div>
  </section>

  <section class="section">
    <h2 class="section-title">Research press releases</h2>
    <div class="stacked-list">{press_markup}</div>
  </section>
</main>"""
    json_ld = [
        person_json_ld(),
        breadcrumb_json_ld([("Home", "/"), ("CV", path)]),
    ]
    return render_layout(
        "CV | Alexander Salganik",
        "Curriculum vitae of Alexander Salganik, including education, grants with amounts, awards, professional service, work experience, and a downloadable PDF.",
        path,
        body,
        keywords=["CV", "curriculum vitae", "grants", "awards"],
        json_ld=json_ld,
        active_path="/cv/",
    )


def build_contact_page():
    path = "/contact/"
    email_cards = "".join(
        f"<p><a href=\"mailto:{escape(entry['address'], quote=True)}\">{escape(entry['address'])}</a></p>"
        for entry in SITE["emails"]
    )
    body = f"""
<main id="content" class="container">
  <div class="page-title">
    <div class="breadcrumbs">{breadcrumb_html([('Home', '/'), ('Contact', path)])}</div>
    <h1>Contact</h1>
    <p class="lead">Contact information and authoritative external profiles for collaboration, talks, and research inquiries.</p>
  </div>

  <section class="section">
    <div class="grid two">
      <div class="card">
        <h2>Email</h2>
        {email_cards}
      </div>
      <div class="card">
        <h2>Profiles</h2>
        <p>{external_link(SITE['orcid'], 'ORCID')}</p>
        <p>{external_link(SITE['ads'], 'NASA ADS publications')}</p>
        <p>{external_link(SITE['university_profile'], 'University of Turku profile')}</p>
        <p><a href="/publications/">Publications</a></p>
      </div>
    </div>
  </section>
</main>"""
    json_ld = [
        person_json_ld(),
        breadcrumb_json_ld([("Home", "/"), ("Contact", path)]),
    ]
    return render_layout(
        "Contact | Alexander Salganik",
        "Contact Alexander Salganik, high-energy astrophysicist at the University of Turku, through email, ORCID, and the university profile.",
        path,
        body,
        keywords=["contact", "ORCID", "University of Turku"],
        json_ld=json_ld,
        active_path="/contact/",
    )


def build_sitemap():
    routes = ["/", "/publications/", "/observing-programs/", "/talks/", "/cv/", "/contact/"]
    routes.append("/cv/Alexander_Salganik_CV.pdf")
    urls = "\n".join(
        f"  <url><loc>{escape(page_url(route))}</loc><lastmod>{BUILD_DATE}</lastmod></url>"
        for route in routes
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{urls}
</urlset>
"""


def build_robots():
    return f"""User-agent: *
Allow: /

Sitemap: {page_url('/sitemap.xml')}
"""


def build_readme():
    return """# salganik.me

Static academic website for Alexander Salganik.

## Rebuild the site

Run:

```bash
python3 scripts/build_site.py
```

This regenerates the HTML pages, `assets/profile-data.js`, and `sitemap.xml` from `scripts/site_data.py`.

## Rebuild the downloadable CV

The November 2026 LaTeX source is `cv/Alexander_Salganik_CV.tex`.
With a TeX installation available, build twice to resolve page references:

```bash
mkdir -p /tmp/salganik-cv-build
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=/tmp/salganik-cv-build cv/Alexander_Salganik_CV.tex
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=/tmp/salganik-cv-build cv/Alexander_Salganik_CV.tex
cp /tmp/salganik-cv-build/Alexander_Salganik_CV.pdf cv/Alexander_Salganik_CV.pdf
```
"""




def build_profile_data():
    data = {
        "updated": SITE["updated"],
        "publications": [
            {"year": p["year"], "date": p["date_label"], "title": p["title"],
             "journal": p.get("status", p["journal"]), "volume": p["volume"],
             "page": p["page"], "doi": p["doi"], "url": p["url"]}
            for p in sorted_publications()
        ],
        "observingPrograms": [
            {key: p[key] for key in ("year", "role", "facility", "title")}
            for p in OBSERVING_PROGRAMS
        ],
        "grants": [
            {"year": int(g["date_label"][-4:]),
             "name": g["title"] + (" travel grant" if g.get("description") == "travel grant" else "")}
            for g in GRANTS
        ],
    }
    return "window.ProfileData = " + json.dumps(data, ensure_ascii=False, indent=2) + ";\n"


def main():
    (ROOT / "assets/profile-data.js").write_text(build_profile_data(), encoding="utf-8")
    write_page("/", build_home())
    write_page("/publications/", build_publications_index())
    write_page("/observing-programs/", build_observing_programs_page())
    write_page("/talks/", build_talks_page())
    write_page("/cv/", build_cv_page())
    write_page("/contact/", build_contact_page())
    (ROOT / "sitemap.xml").write_text(build_sitemap(), encoding="utf-8")
    (ROOT / "robots.txt").write_text(build_robots(), encoding="utf-8")
    (ROOT / "README.md").write_text(build_readme(), encoding="utf-8")


if __name__ == "__main__":
    main()
