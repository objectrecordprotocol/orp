"""Build objectrecordprotocol.org into _site/.

    python scripts/build_site.py

The landing page is site/index.html. Each spec/*.md becomes /spec/<name>/, the schemas are served at
/schemas/0.1/ (their $id URLs) and the examples at /examples/.
"""
import html
import json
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
MODULE_NAMES = {"Core": "core", "Listings": "listings", "Businesses": "businesses"}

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


def render_markdown(name, src):
    src = re.sub(r"\(((?:core|listings|businesses)\.md)(#[^)]*)?\)",
                 lambda m: f"(../{m.group(1)[:-3]}/{m.group(2) or ''})", src)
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
            return hid if spec == name else f"../{spec}/#{hid}"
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

    rendered, ids_by_spec = {}, {}
    for key, label, _ in SPECS:
        src = (ROOT / "spec" / f"{key}.md").read_text(encoding="utf-8")
        body, toc, ids = render_markdown(key, src)
        rendered[key] = (src, body, toc)
        ids_by_spec[key] = ids

    for key, label, desc in SPECS:
        src, body, toc = rendered[key]
        body = badges(link_refs(body, key, ids_by_spec))
        toc_html = "".join(f'<li class="l{lvl}"><a href="#{hid}">{html.escape(text)}</a></li>' for lvl, hid, text in toc)
        content = f"""
<div class="doc">
  <aside class="toc"><nav aria-label="Contents"><div class="toc-h">Contents</div><ol>{toc_html}</ol></nav></aside>
  <article class="spec">
    <div class="doc-tools"><a href="{REPO_URL}/blob/main/spec/{key}.md">Source</a><a href="{REPO_URL}/edit/main/spec/{key}.md">Propose a change</a><a href="{REPO_URL}/issues/new?title={html.escape(label)}%3A%20">Open an issue</a></div>
    {body}
  </article>
</div>"""
        out = OUT / "spec" / key / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page(f"ORP {label} v0.1", desc, content, key, "../../"), encoding="utf-8")
        shutil.copy(ROOT / "spec" / f"{key}.md", OUT / "spec" / f"{key}.md")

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

    # The ORP extension namespace used by bindings (Listings 11) resolves to the bindings section.
    ns = OUT / "orp" / "index.html"
    ns.parent.mkdir()
    ns.write_text('<!doctype html><meta charset="utf-8"><title>ORP namespace</title>'
                  '<meta http-equiv="refresh" content="0; url=/spec/listings/#s11">'
                  '<link rel="canonical" href="/spec/listings/#s11"><a href="/spec/listings/#s11">ORP bindings</a>\n', encoding="utf-8")

    shutil.copytree(ROOT / "schemas", OUT / "schemas")
    shutil.copytree(ROOT / "examples", OUT / "examples")
    print(f"built {OUT.relative_to(ROOT)}: " + ", ".join(k for k, _, _ in SPECS))


if __name__ == "__main__":
    build()
