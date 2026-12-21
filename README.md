# Object Record Protocol (ORP)

**An open protocol for the records of homes, cars, boats and machines.**

Every object has a permanent identity, a **record** written by everyone who works on it, and a **state** that tells any system what can be done with it now. Systems do not own the object's data: they write to its record and read from it with the owner's consent. When a property manager, a service company or an owner changes, the record stays with the object.

Draft v0.1, published for public review. Website: **[objectrecordprotocol.org](https://objectrecordprotocol.org)**

## Specification

| Module | What it covers | Read |
| --- | --- | --- |
| **Core and Records** | Object identity, relations, states and actions, consent, the no-oracle rule, provenance, discovery, linking, the object's record | [spec/core.md](spec/core.md) |
| **Listings** | Listing sources, manifest, feeds, listing profiles, actions (`ask`, `book`, `quote_request`, …), the index profile, security rules for feeds | [spec/listings.md](spec/listings.md) |
| **Businesses** | Business profiles, credentials, and how far each claim was checked | [spec/businesses.md](spec/businesses.md) |
| **Bindings** | How ORP listings and actions appear in MCP, [Poppy](https://personalagentprotocol.org/), UCP and ACP | [mcp](spec/bindings/mcp.md), [poppy](spec/bindings/poppy.md), [ucp](spec/bindings/ucp.md), [acp](spec/bindings/acp.md) |

Why ORP exists, and the ideas behind it: [docs/manifesto.md](docs/manifesto.md).

Read Core first. Each section is marked **[v0.1]** (being tested in implementations), **[v0.2]** or later (written down so that v0.1 does not close it off) or **[open]** (not settled; each document ends with its open questions).

## Schemas and examples

[`schemas/0.1/`](schemas/0.1/) has a JSON Schema (draft 2020-12) for every shape that passes between services: manifest, feed, listing, search request and response, lead, quote request, record read, events, resolve, link status, public skeleton, business profile, and the Poppy extension entry. They are served at `https://objectrecordprotocol.org/schemas/0.1/<name>.schema.json`, which is also each schema's `$id`.

The schemas check what a machine can check: required fields, value lists, the actions allowed in each state, the privacy rules for silent listings, and that object identifiers never appear where they must not. Where a schema and the specification differ, the specification is normative and the schema is a bug.

[`examples/<schema>/`](examples/) has valid examples for each schema, and [`tests/invalid/<schema>/`](tests/invalid/) has examples that must be rejected, each with the rule it breaks in `_expect`.

To check your own file against a schema:

```sh
pip install -r requirements.txt
python scripts/validate.py listing my-item.json
```

## Website

The specification, schemas and examples are published from this repository at [objectrecordprotocol.org](https://objectrecordprotocol.org) on every push to `main`. How to build and preview the site locally is in [CONTRIBUTING.md](CONTRIBUTING.md).

## Contributing

ORP is meant to be implemented by many, and it improves when implementers say where it does not fit. Open an issue with a question or a problem, or a pull request with a concrete change. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Governance

The version stays at 0.x until each module has at least two independent implementations. The aim is several maintainers and, as adoption grows, a neutral body that confirms conformance but does not control the protocol. See [Core section 8](spec/core.md#8-versioning-and-governance-proposed).

## Licence

- Specification (`spec/`, website text): [Creative Commons Attribution 4.0](LICENSE) (CC BY 4.0)
- Code, schemas and examples (`scripts/`, `schemas/`, `examples/`, `tests/`, `site/` markup): [Apache License 2.0](LICENSE-CODE)

All names, business IDs and values in the specification and examples are fictional.
