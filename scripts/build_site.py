"""Build objectrecordprotocol.org into _site/.

    python scripts/build_site.py

The landing page is site/index.html. Each module in spec/ becomes /spec/<name>/ and each binding in spec/bindings/
becomes /bindings/<name>/. The schemas are served at /schemas/0.1/ (their $id URLs) and the examples at /examples/.
"""
import html
import json
import posixpath
import re
import shutil
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
DOMAIN = "objectrecordprotocol.org"
REPO = "objectrecordprotocol/orp"
REPO_URL = f"https://github.com/{REPO}"
VERSION = "v0.1 draft"

SPECS = [
    ("core", "Core and Records", "Identity, relations, states and actions, consent, provenance, linking, and the object's record."),
    ("listings", "Listings", "Listing sources, feeds, listing profiles, actions such as ask, book and quote_request, and the index profile."),
    ("businesses", "Businesses", "Business profiles, credentials and how far each claim was checked."),
]
BINDINGS = [
    ("mcp", "MCP binding", "The tools an ORP MCP server offers (search, get_listing, ask_listing, contact_seller, book), consent, and action links."),
    ("poppy", "Poppy binding", "A seller's door on its own domain: poppy.json, an MCP endpoint, and the buyer's approval through Poppy operations."),
    ("ucp", "UCP binding", "Products with public prices as a UCP catalog (search and lookup). Checkout stays with the seller."),
    ("acp", "ACP binding", "Products with public prices as an ACP product feed for search. What ACP cannot carry is listed."),
]
MODULE_NAMES = {"Core": "core", "Listings": "listings", "Businesses": "businesses"}

# Background documents: key, source, published folder, label, description.
BACKGROUND = [
    ("manifesto", "docs/manifesto.md", "about/manifesto/", "Manifesto", "Why ORP exists: the object, its record and its state, and the principles the protocol will not break."),
]

# Every rendered document: key -> (source file, published folder, label, description).
DOCS = {key: (f"spec/{key}.md", f"spec/{key}/", label, desc) for key, label, desc in SPECS}
DOCS.update({key: (f"spec/bindings/{key}.md", f"bindings/{key}/", label, desc) for key, label, desc in BINDINGS})
DOCS.update({key: (src, folder, label, desc) for key, src, folder, label, desc in BACKGROUND})
DOC_BY_SOURCE = {src: key for key, (src, *_rest) in DOCS.items()}

SECTION = re.compile(r"^((?:\d+[a-z]?)(?:\.\d+)*)\.?\s")


def section_id(text):
    """'3.6 States and actions [v0.1]' -> 's3.6'; 'Appendix A. Example' -> 'appendix-a'."""
    m = SECTION.match(text)
    if m:
        return "s" + m.group(1)
    m = re.match(r"Appendix ([A-Z])\b", text)
    if m:
        return "appendix-" + m.group(1).lower()
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def github_slug(text):
    """The anchor GitHub gives a Markdown heading, so that links written for GitHub also work on the site."""
    return re.sub(r"\s", "-", re.sub(r"[^\w\s-]", "", text.strip().lower()))


def heading_anchors(src):
    """GitHub anchor -> this site's section id, for every heading in a document."""
    plain = lambda h: re.sub(r"[`*_]|\[([^\]]*)\]\([^)]*\)", lambda m: m.group(1) or "", h)
    return {github_slug(plain(h)): section_id(plain(h)) for h in re.findall(r"^#{1,4} (.+)$", src, flags=re.M)}


ANCHORS = {}


def render_markdown(name, src):
    """Links to other documents' .md files become links to their pages. Every page sits two folders deep."""
    here = posixpath.dirname(DOCS[name][0])

    def doc_link(m):
        key = DOC_BY_SOURCE.get(posixpath.normpath(posixpath.join(here, m.group(1))))
        if not key:
            return m.group(0)
        frag = m.group(2) or ""
        if frag:
            frag = "#" + ANCHORS.get(key, {}).get(frag[1:], frag[1:])
        return f"(../../{DOCS[key][1]}{frag})"
    src = re.sub(r"\(((?:\.\./)*[\w/-]+\.md)(#[^)]*)?\)", doc_link, src)
    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists"])
    body = md.convert(src)

    toc, ids = [], set()

    def head(m):
        level, inner = m.group(1), m.group(2)
        text = html.unescape(re.sub(r"<[^>]+>", "", inner))
        hid = section_id(text)
        ids.add(hid)
        if level in ("2", "3"):
            toc.append((int(level), hid, re.sub(r"\s*\[(v0\.\d|open)[^\]]*\]", "", text)))
        return f'<h{level} id="{hid}"><a class="anchor" href="#{hid}" aria-hidden="true">#</a>{inner}</h{level}>'

    body = re.sub(r"<h([1-4])>(.*?)</h\1>", head, body)
    return body, toc, ids


def link_refs(body, name, ids_by_spec):
    """Turn 'Core 3.6', 'Listings 10', 'section 11' and '(4.4)' into links, outside code and existing links."""
    own = ids_by_spec[name]

    def target(spec, num):
        hid = "s" + num
        if hid in ids_by_spec[spec]:
            return hid if spec == name else f"../../{DOCS[spec][1]}#{hid}"
        return None

    def text_part(t):
        def module(m):
            spec = MODULE_NAMES[m.group(1)]
            href = target(spec, m.group(2))
            return f'<a href="{href if "/" in href else "#" + href}">{m.group(0)}</a>' if href else m.group(0)
        t = re.sub(r"\b(Core|Listings|Businesses) (\d+(?:\.\d+)*)\b", module, t)

        def sect(m):
            href = target(name, m.group(2))
            return f'{m.group(1)}<a href="#{href}">{m.group(2)}</a>' if href else m.group(0)
        t = re.sub(r"\b([Ss]ections? )(\d+(?:\.\d+)*)\b", sect, t)

        def paren(m):
            href = target(name, m.group(2))
            return f'{m.group(1)}<a href="#{href}">{m.group(2)}</a>' if href else m.group(0)
        t = re.sub(r"(\()(\d+\.\d+)(?=[ ,)])", paren, t)
        return t

    parts = re.split(r"(<pre.*?</pre>|<code>.*?</code>|<a\b.*?</a>|<h[1-4][^>]*>.*?</h[1-4]>|<[^>]+>)", body, flags=re.S)
    return "".join(p if p.startswith("<") else text_part(p) for p in parts)


def badges(body):
    def sub(t):
        t = re.sub(r"\[(v0\.\d)( optional)?\]", lambda m: f'<span class="badge b-{m.group(1).replace(".", "")}">{m.group(1)}{m.group(2) or ""}</span>', t)
        return t.replace("[open]", '<span class="badge b-open">open</span>')
    parts = re.split(r"(<pre.*?</pre>|<code>.*?</code>|<[^>]+>)", body, flags=re.S)
    return "".join(p if p.startswith("<") else sub(p) for p in parts)


def page(title, description, content, active, up):
    nav_links = "".join(
        f'<a href="{up}spec/{key}/"{" aria-current=page" if key == active else ""}>{label}</a>' for key, label, _ in SPECS)
    tmpl = (ROOT / "site" / "page.html").read_text(encoding="utf-8")
    return (tmpl.replace("{{title}}", html.escape(title))
                .replace("{{description}}", html.escape(description))
                .replace("{{up}}", up)
                .replace("{{nav}}", nav_links)
                .replace("{{repo}}", REPO_URL)
                .replace("{{version}}", VERSION)
                .replace("{{content}}", content))


def build():
    # Empty the folder rather than removing it, so a local preview server can keep serving from it.
    OUT.mkdir(exist_ok=True)
    for child in OUT.iterdir():
        shutil.rmtree(child) if child.is_dir() else child.unlink()

    for key, (source, *_rest) in DOCS.items():
        ANCHORS[key] = heading_anchors((ROOT / source).read_text(encoding="utf-8"))

    rendered, ids_by_spec = {}, {}
    for key, (source, *_rest) in DOCS.items():
        src = (ROOT / source).read_text(encoding="utf-8")
        body, toc, ids = render_markdown(key, src)
        rendered[key] = (src, body, toc)
        ids_by_spec[key] = ids

    for key, (source, folder, label, desc) in DOCS.items():
        src, body, toc = rendered[key]
        body = badges(link_refs(body, key, ids_by_spec))
        toc_html = "".join(f'<li class="l{lvl}"><a href="#{hid}">{html.escape(text)}</a></li>' for lvl, hid, text in toc)
        content = f"""
<div class="doc">
  <aside class="toc"><nav aria-label="Contents"><div class="toc-h">Contents</div><ol>{toc_html}</ol></nav></aside>
  <article class="spec">
    <div class="doc-tools"><a href="{REPO_URL}/blob/main/{source}">Source</a><a href="{REPO_URL}/edit/main/{source}">Propose a change</a><a href="{REPO_URL}/issues/new?title={html.escape(label)}%3A%20">Open an issue</a></div>
    {body}
  </article>
</div>"""
        out = OUT / folder / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page(f"ORP {label} v0.1", desc, content, key, "../../"), encoding="utf-8")
        shutil.copy(ROOT / source, OUT / (folder.rstrip("/") + ".md"))

    background_rows = "".join(
        f'<li><a href="../{folder}">{label}</a> <span>{desc}</span></li>' for key, src, folder, label, desc in BACKGROUND)
    binding_rows = "".join(
        f'<li><a href="../bindings/{key}/">{label}</a> <span>{desc}</span></li>' for key, label, desc in BINDINGS)
    cards = "".join(
        f'<a class="mod" href="{key}/"><span class="k">{key}</span><h2>{label}</h2><p>{desc}</p></a>' for key, label, desc in SPECS)
    schema_rows = "".join(
        f'<li><a href="../schemas/0.1/{p.name}"><code>{p.name}</code></a> <span>{html.escape(json.loads(p.read_text(encoding="utf-8")).get("title", ""))}</span></li>'
        for p in sorted((ROOT / "schemas" / "0.1").glob("*.schema.json")))
    content = f"""
<div class="overview">
  <div class="label">Specification · {VERSION}</div>
  <h1>Object Record Protocol</h1>
  <p class="sub">ORP is specified as a small Core and modules built on it. Read Core first. Each module states what is required for {VERSION}, what is planned for later versions, and what is still open.</p>
  <div class="mods">{cards}</div>
  <h2 id="background">Background</h2>
  <ul class="schemas">{background_rows}</ul>
  <h2 id="bindings">Bindings</h2>
  <p>Bindings describe how ORP data and actions appear in other protocols (<a href="listings/#s11">Listings 11</a>). They map; they do not add meaning.</p>
  <ul class="schemas">{binding_rows}</ul>
  <h2 id="json-schemas">JSON Schemas</h2>
  <p>JSON Schema (draft 2020-12) for the shapes that pass between services. The schemas check the rules a machine can check; the specification is normative where they differ. Validate your own files with <code>python scripts/validate.py &lt;schema&gt; &lt;file&gt;</code> from the <a href="{REPO_URL}">repository</a>.</p>
  <ul class="schemas">{schema_rows}</ul>
  <h2>Status</h2>
  <p>This is a draft published for public review. Sections marked <span class="badge b-v01">v0.1</span> are being tested in implementations, <span class="badge b-v02">v0.2</span> and later are written down so that v0.1 does not close them off, and <span class="badge b-open">open</span> marks questions that are not settled. The version stays at 0.x until each module has at least two independent implementations.</p>
</div>"""
    (OUT / "spec" / "index.html").write_text(
        page("ORP specification", "The Object Record Protocol specification: Core and Records, Listings and Businesses.", content, "", "../"),
        encoding="utf-8")

    landing = (ROOT / "site" / "index.html").read_text(encoding="utf-8").replace("{{repo}}", REPO_URL)
    (OUT / "index.html").write_text(landing, encoding="utf-8")
    for name in ("llms.txt", "robots.txt", "favicon.svg"):
        shutil.copy(ROOT / "site" / name, OUT / name)
    (OUT / "CNAME").write_text(DOMAIN + "\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")

    content404 = f'<div class="overview"><h1>Not found</h1><p class="sub">This page does not exist. Start from the <a href="/">home page</a> or the <a href="/spec/">specification</a>.</p></div>'
    (OUT / "404.html").write_text(page("Not found", "Page not found.", content404, "", "/"), encoding="utf-8")

    # The ORP extension name objectrecordprotocol.org/orp (Poppy binding 3.1, UCP metadata) resolves to the bindings list.
    ns = OUT / "orp" / "index.html"
    ns.parent.mkdir()
    ns.write_text('<!doctype html><meta charset="utf-8"><title>ORP extension</title>'
                  '<meta http-equiv="refresh" content="0; url=../spec/#bindings">'
                  '<link rel="canonical" href="../spec/#bindings"><a href="../spec/#bindings">ORP bindings</a>\n', encoding="utf-8")

    shutil.copytree(ROOT / "schemas", OUT / "schemas")
    shutil.copytree(ROOT / "examples", OUT / "examples")
    print(f"built {OUT.relative_to(ROOT)}: " + ", ".join(DOCS))


if __name__ == "__main__":
    build()
