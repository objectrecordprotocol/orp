# Contributing to ORP

Thank you for taking the time. ORP is a draft, and the most useful contribution is an implementer saying where it does not fit their system.

## Ways to contribute

- **Ask a question or report a problem.** Open an issue. Name the module and section (for example "Listings 6.5"), say what you tried to do and what got in the way.
- **Answer an open question.** Each document ends with its open questions. Issues that answer one, with a concrete proposal and the trade-off, move the draft forward fastest.
- **Propose a change.** Open a pull request that edits the Markdown in `spec/`. Keep a change to one topic. If it changes a shape that passes between services, update the schema in `schemas/0.1/` and add or adjust an example in `examples/` and, where a rule can be broken, a negative test in `tests/invalid/`.
- **Tell us about an implementation.** Open an issue describing which role you implement (record keeper, listing source, index, business keeper, …) and which parts of v0.1 you cover.

## What belongs in the protocol

ORP specifies only what passes between services. Before proposing an addition, apply the test from Core section 7: *does a different implementer need this for services to understand each other?* If not, it belongs to a product, not the protocol.

Also:

- **Generality.** Every Records concept must also work for something other than a home, for example a car's service book or a machine's maintenance history (Core 3.12).
- **Extensions first.** New event types and fields can be used immediately under your own reverse-domain namespace (`com.example.energy_survey`). A type joins the core vocabulary when at least two independent implementers use it.
- **About objects, not people.** No proposal may add personal identifiers or profiles of people (Core section 6).

## Style

- Plain, short sentences. One rule per numbered item.
- RFC 2119 keywords (MUST, SHOULD, MAY) in capitals, only where they are meant.
- Mark every section with its status: `[v0.1]`, `[v0.2]` or `[open]`.
- Examples use fictional names and the `.example` domains.
- Cross-references use the module name and section number: "Core 3.6", "Listings 10".

## Working on the repository

| Folder | What it holds |
| --- | --- |
| `spec/` | The modules (`core.md`, `listings.md`, `businesses.md`) and the bindings (`spec/bindings/`) |
| `docs/` | Background, such as the manifesto. Not normative |
| `schemas/0.1/` | JSON Schemas. Each schema's `$id` is its published URL |
| `examples/<schema>/` | Files that must validate against `schemas/0.1/<schema>.schema.json` |
| `tests/invalid/<schema>/` | Files that must be rejected. Each names the rule it breaks in `_expect` |
| `site/` | The landing page (`index.html`), the template for specification pages (`page.html`), `llms.txt` and other files copied to the site root |
| `scripts/` | `validate.py` and `build_site.py` |

Setup, with Python 3.12:

```sh
pip install -r requirements.txt
```

**Validate** the schemas, every example and every negative test:

```sh
python scripts/validate.py
```

A change to a shape that passes between services updates the schema, adds or adjusts an example, and adds a negative test for a rule that can be broken.

**Build and preview the site:**

```sh
python scripts/build_site.py                      # builds _site/
python -m http.server 8000 --directory _site      # preview at http://localhost:8000
```

Each `spec/*.md` becomes `/spec/<name>/`, each `spec/bindings/*.md` `/bindings/<name>/`, and the background documents in `docs/` get the folders listed in `scripts/build_site.py`. A new module, binding or background document is added to the lists at the top of that script. Links between documents are written as relative `.md` links with GitHub's heading anchors, and work both on GitHub and on the site. References such as "Core 3.6" and "(4.4)" become links when the section exists.

**Before you open a pull request,** both `validate.py` and `build_site.py` must succeed. CI runs the same steps on every pull request, and every push to `main` publishes the site.

## Licence of contributions

By contributing you agree that your contribution to the specification is licensed under CC BY 4.0, and your contribution to code, schemas and examples under Apache-2.0, as described in the README.
