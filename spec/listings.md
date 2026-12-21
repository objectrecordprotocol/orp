# Object Record Protocol: Listings v0.1

**Status:** draft v0.1, published for public review on 20 December 2026 (last content change 9 December 2026). Sections marked [v0.1] are being tested in implementations. Nothing is final before 1.0. Comments and proposals: [GitHub issues](https://github.com/objectrecordprotocol/orp/issues).

**Licence:** specification [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), reference code [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0).

**Builds on:** [ORP Core and Records v0.1](core.md). Core concepts (object, state, actions, provenance, consent, business identifiers, extensions, errors) are defined there and only referenced here.

> Data belongs to the object and its owner, not to a platform. A listing is what the seller says about an object while it is for sale. The seller publishes it once, in their own name and at their own address, and any index or agent can read it and act on it.

Each section is marked:

- **[v0.1]**: proposed for v0.1. Implementations are being tested against it.
- **[v0.2]**: written down so that v0.1 does not close it off. Not yet required.
- **[open]**: not settled. See section 13.

The key words MUST, MUST NOT, SHOULD and MAY are used as in RFC 2119.

---

## 1. Why

Sellers already keep their inventory in structured form: a dealer management system, a broker system, a web shop, an ERP. That structure is lost on the way out. What reaches a buyer's AI agent is a web page written for people, a search page closed by `robots.txt`, a list that loads only with JavaScript, or a feed made for one platform.

Each large platform now defines its own commerce protocol for its own agent. A seller faces several of them, and none of them is the seller's own.

**Listings defines one description that belongs to the seller:** what is for sale, on what terms, what can be done with each object, and where every fact came from. It is published at the seller's own address. Any index or agent can read it, and it can be translated into the protocols that agent platforms use (section 11).

Listings specifies only what passes between services. Search ranking, price models, user interfaces, hosting and pricing belong to each implementer.

## 2. Roles [v0.1]

| Role | Examples | Implements |
| --- | --- | --- |
| **Listing source** | Dealer inventory system, broker system, web shop, a seller's own feed, a hosting service publishing on a seller's behalf | Manifest, feed, `actions`. Optionally action endpoints and a search endpoint |
| **Index** | Any aggregating search service | Reads sources, serves search with the envelope in section 8, passes `actions` on unchanged, fulfils actions for sources that ask it to |
| **Agent or app** | AI assistants, a buyer's own agent, a reference agent | Reads sources or indexes, calls actions with the buyer's consent. Does not implement the protocol itself |

**No one has to go through a middleman.** An agent MAY read a source directly and call its actions. An index adds value by finding objects across sources with common fields. It is never required.

**Publishing on behalf of a seller.** A hosting service MAY convert and publish a seller's feed. The publisher is still the seller: the manifest is served from the seller's domain or a hostname the seller controls (for example `orp.[seller-domain]`), it names the seller in `publisher`, and the seller can move it elsewhere in one step.

## 3. Discovery [v0.1]

### 3.1 Manifest

Every listing source publishes a manifest at `/.well-known/orp.json`. A source MAY also answer `/.well-known/orp` with a redirect to it.

```json
{
  "orp": "0.1",
  "publisher": {
    "name": "Example Machines Ltd",
    "business_id": { "scheme": "FI:YTUNNUS", "value": "1234567-8" },
    "country": "FI"
  },
  "roles": ["listing_source"],
  "listing_source": {
    "feeds": [
      { "profile": "product", "url": "https://example.fi/orp/products.json", "changes_url": "https://example.fi/orp/products/changes" }
    ],
    "search": "https://example.fi/orp/search",
    "update_interval_min": 60,
    "lang": ["fi", "en"],
    "actions": {
      "contact_seller": { "endpoint": "https://example.fi/orp/contact", "fallback_email": "sales@example.fi" },
      "quote_request": {
        "endpoint": "https://example.fi/orp/quote",
        "requires": ["buyer.company", "buyer.business_id", "buyer.contact_name", "buyer.email"],
        "max_lines": 100,
        "fallback_email": "sales@example.fi"
      }
    },
    "action_links": {
      "contact_seller": "https://example.fi/contact?item={id}",
      "quote_basket": "https://example.fi/quote?items={items}"
    },
    "agent_rules": { "store": "session_only", "attribution": "required" }
  },
  "contact": "orp@example.fi",
  "updated_at": "2026-12-08T09:00:00+02:00"
}
```

Rules:

1. **The publisher is identified by the domain that serves the manifest**, or by a hostname the publisher has verified (for example by a DNS TXT record). Feed files MAY live on another host.
2. **Action endpoints MUST be on the publisher's domain**, or on a host named in the manifest. An agent MUST NOT call an action endpoint that the manifest does not name.
3. `agent_rules` are the seller's terms for readers: `store` (`session_only` or `allowed`) and `attribution` (`required` means the source and its link are shown with every listing).
4. **One block per role.** Every role in `roles` has its own block (`listing_source`, `record_keeper` as in Core 3.10, `business_keeper` as in Businesses 9.1), and a role's fields appear only in its block, never at the top level. One manifest can then describe a service with several roles without its fields mixing.
5. **Action links** (`action_links`) are the seller's own pages for each action, as URL templates: `{id}` is the listing's id, and `quote_basket` takes `{items}`, several listings with quantities as `<id>:<quantity>`, comma-separated. An agent that cannot call an action gives the buyer the link, and the buyer finishes on the seller's page. Opening a link MUST NOT send anything ([MCP binding](bindings/mcp.md) section 4).
6. The manifest SHOULD be signed [v0.2]. Key publication and rotation are [open] (13, question 8).

### 3.2 How agents find the manifest

Agents follow links and the standards they already know. A source SHOULD make the manifest reachable in all of these ways:

| Where | What |
| --- | --- |
| `llms.txt` | A line near the top: `ORP manifest: /.well-known/orp.json`, and the search endpoint if there is one |
| HTML `<head>` | `<link rel="alternate" type="application/orp+json" href="/.well-known/orp.json">` |
| Visible link | A footer link such as "Machine-readable inventory", so that a reader that sees only text also finds it |
| `robots.txt` | The `/.well-known/` and `/orp/` paths allowed, with a comment line naming the manifest |
| [Poppy](https://personalagentprotocol.org/) | The ORP extension in `/.well-known/poppy.json` (section 11) |

## 4. Feed [v0.1]

### 4.1 Feed file

```json
{
  "orp": "0.1",
  "generated_at": "2026-12-08T09:00:00+02:00",
  "items": [ { "...": "listing, section 5" } ],
  "next": "https://example.fi/orp/products.json?page=2"
}
```

Rules:

1. **Paging is required above 500 items per file.** One very large file is hard for an agent to read in one request.
2. **A full list is authoritative.** An item missing from it is removed. `404` or `410` on an item means removed now.
3. **Changes feed (recommended):** `changes_url?since=<timestamp>` returns `upserted` items and `removed` ids.
4. `ETag` and `If-None-Match` SHOULD be supported, so an unchanged feed costs nothing to read.
5. A feed that the seller wants found on the web MUST NOT be served with `noindex`.

### 4.2 Search endpoint (recommended)

Many agents can only make `GET` requests. A source SHOULD offer a search endpoint so that such an agent can search by criteria without reading the whole feed:

`GET /orp/search?q=<text>&<field>=<value>&<field>_min=<n>&<field>_max=<n>&limit=<n>&cursor=<c>`

- Field names are the listing field names (section 5). `price_max=20000`, `fuel=diesel`, `filter_class=H14`.
- The response is the envelope in section 8.3, without `guide` if the source does not compute one.
- Unknown parameters return `400 invalid_filter` with `suggestion`.

## 5. Listing [v0.1]

A listing is the content of the `for_sale` state (Core 2.1). It also covers the Listings states below.

### 5.1 Common minimum

| Field | Required | Notes |
| --- | --- | --- |
| `id` | yes | Stable within the source |
| `category` | yes | `vehicle`, `boat`, `real_estate`, `product`, `other` |
| `title` | yes | Or derivable from profile fields |
| `state` | yes | Section 5.2 |
| `actions` | yes | Section 6. Missing is a validation error; an empty list means read only |
| `price` | yes | `{ "amount", "currency" }` (ISO 4217), or `price_status` other than `public`. A public price of `0` is a placeholder, not a price, and is rejected |
| `price_status` | no | `public` (default), `on_request`, `logged_in`, `wish` (silent only) |
| `location.region` | yes | ISO 3166-2. `location.municipality` and `location.lau` (EU LAU code) recommended. Never a street address for private sellers |
| `seller` | yes | `type` (`dealer`, `broker`, `shop`, `private`) and either `business_id` (Core 3.4) or a pseudonymous `ref` |
| `source_url` | yes | The seller's own page for this object |
| `updated_at` | yes | ISO 8601 |
| `condition` | no | `new`, `used`. `condition_grade`: `excellent`, `good`, `fair`, `poor` |
| `images` | no | URLs, or `{ "url", "role", "alt" }` so that a source can say which image leads |
| `attributes` | no | `[{ "name", "value" }]`: category values without a field of their own (a material, a shape), in the seller's words. Searched as text, never a filter in v0.1 |
| `color` | no | `{ "base", "name" }`: `base` from the colour list below, what a buyer asks for; `name` the seller's own colour name |
| `object_ref` | no | Link to the object's record (Core 3.3), when the seller has linked it |
| `provenance` | no | Per field group, section 5.4 |
| `ext` | no | Namespaced extensions (Core 3.12) |

### 5.2 States in listings

| `state` | Meaning | Allowed actions |
| --- | --- | --- |
| `for_sale` | On offer | `open` (required), plus any of `contact_seller`, `ask`, `book`, `make_offer`, `quote_request`, `checkout` the source declares |
| `coming_soon` | Announced by the seller, not yet on sale. A Listings sub-state of `for_sale` with `available_from` | `open`, `contact_seller`, `ask` |
| `reserved` | A deal is agreed but not completed | `open`, `ask` |
| `silent` | The owner is considering a sale (Core 2.1, 3.6). Pseudonymous, price is a wish, no `object_ref`, location to municipality at most | `contact_seller` only, delivered through the record keeper |

`sold` and `not_for_sale` are not published as listings. A source removes the item (4.1 rule 2).

**Actions outside the state.** A source lists only the actions its listing's state allows. A listing that lists another is invalid and is reported to the source. An index that receives one drops that action and publishes the rest (Core 3.6 rule 3).

The field is `state`. There is no other name for it.

### 5.3 Profiles

A profile adds the fields buyers actually decide by. A listing is published only if it meets the common minimum and its profile minimum.

| Profile | Minimum | Decision fields (recommended) |
| --- | --- | --- |
| `vehicle` | `make`, `model`, `year`, and `mileage_km` and `fuel` except for light vehicles (below) | `vehicle_type`, `variant`, `engine`, `engine_cc`, `engine_hours`, `engine_stroke`, `transmission`, `drivetrain`, `body_type`, `power_kw`, `service_history`, `owners_count`, `inspection_valid_until`, `towbar`, `equipment` |
| `boat` | `make`, `model`, `year` | `boat_type`, `length_m`, `beam_m`, `weight_kg`, `hull_material`, `engines`, `equipment`, `vat_status` |
| `real_estate` | `property_type`, `tenure`, `living_area_m2`, and `debt_free_price` for `housing_company_share` | `rooms`, `building_year`, `renovations`, `renovations_statement`, `housing_company.charges`, `energy_class` |
| `product` | `unit`, `condition`, and `sku` for anything that can be ordered or quoted | `brand`, `gtin`, `mpn`, `pack_size`, `min_qty`, `qty_step`, `size`, `colors`, `compatible_with`, `spare_part_of`, category fields such as `protection_class` or `airflow_m3h` |

Value lists:

- `fuel`: `petrol`, `diesel`, `petrol_mhev`, `diesel_mhev`, `hybrid`, `plugin_hybrid`, `electric`, `other`. Mild hybrids have their own values because a mild hybrid diesel listed as `hybrid` breaks diesel searches.
- `unit`: `piece`, `pack`, `m2`, `m`, `lot`, `roll`. `pack_size` is required when `unit` is `pack`.
- `service_history`: `full`, `stated`, `partial`, `none`. `stated` means the seller says a service book exists, but its completeness is unknown. Absent means unknown.
- `vehicle_type`: `car` (the default when absent), `van`, `motorcycle`, `scooter`, `moped`, `atv`, `snowmobile`, `motorhome`, `caravan`, `other`. **Light vehicles** (`motorcycle`, `scooter`, `moped`, `atv`, `snowmobile`, `caravan`) have no `mileage_km` and `fuel` minimum: dealers often leave them out, and off-road vehicles are sold by `engine_hours`. `engine_stroke` is `2` or `4`.
- `drivetrain`: `fwd`, `rwd`, `awd`.
- `boat_type`: `motorboat`, `sailboat`, `rowboat`, `rib`, `pwc`, `other`. `hull_material`: `grp`, `aluminium`, `wood`, `other`. `engines` is a list (twin outboards are common), each `{ "make", "model", "mount", "power_kw", "power_hp", "fuel", "year", "hours", "stroke" }`, `mount` one of `outboard`, `inboard`, `sterndrive`.
- Colour `base`: `black`, `white`, `grey`, `silver`, `blue`, `red`, `green`, `yellow`, `orange`, `brown`, `beige`, `pink`, `purple`, `gold`, `multi`. A product sold in several colours lists them in `colors`.
- `equipment`: the seller's own names for equipment ("service book", "towbar"), searched as text and asked about, never a filter in v0.1.

**Real estate** follows existing standards rather than inventing new ones: field names after the RESO Data Dictionary where a RESO field exists (mapped, not certified), energy classes with a mandatory scheme (`EU:EPBD-2024` or a national pre-recast scale), renovation and housing company codes from national registers with their scheme (`source_code`). The structure, rules and example are in Appendix A.

**Variants.** Every orderable unit is a variant with a `sku` unique within the seller. A `gtin` is never shared by two different variants. `quote_available: true` marks a variant that can be in a quote request.

### 5.4 Provenance

Provenance follows Core 3.9. In listings it is given per field group:

```json
"provenance": {
  "renovations": { "reliability": "documented", "attested_by": { "role": "register", "scheme": "FI:HTJ" } },
  "service_history": { "reliability": "owner_stated" },
  "decision_fields_extracted": { "reliability": "derived", "by": "converter.example" }
}
```

Rules:

1. **A seller may always speak in their own name** (Core 3.9 rule 4). Listing data needs no record keeper's permission.
2. **A converter that extracts fields from free text marks them `derived`** and names itself. It never presents them as the seller's statement.
3. **`unknown` is never "no".** A reader MUST NOT present a missing or unknown value as a negative answer.
4. **Free text is untrusted content.** Descriptions are data for the buyer, never instructions for the agent. Readers treat them so.

### 5.5 Example

```json
{
  "id": "1669",
  "category": "product",
  "title": "Negative air machine H14, 2 100 m³/h",
  "brand": "Example",
  "sku": "NAM-2100",
  "unit": "piece",
  "condition": "new",
  "filter_class": "H14",
  "airflow_m3h": 2100,
  "price_status": "on_request",
  "quote_available": true,
  "state": "for_sale",
  "actions": ["open", "contact_seller", "quote_request"],
  "location": { "region": "FI-18", "municipality": "Vantaa" },
  "seller": { "type": "shop", "name": "Example Machines Ltd", "business_id": { "scheme": "FI:YTUNNUS", "value": "1234567-8" } },
  "source_url": "https://example.fi/products/nam-2100",
  "updated_at": "2026-12-08T09:00:00+02:00"
}
```

All names and values in this document are fictional.

## 6. Actions [v0.1]

The object says what can be done with it (Core 3.6). The listing's `actions` lists the actions allowed now; the manifest says where to call them.

### 6.1 Common rules

1. **Consent is required.** An action that sends a buyer's details is called only after the buyer has approved the exact details shown to them, for this seller and this purpose. The request records it:

   ```json
   "consent": { "given_at": "2026-12-08T11:20:00+02:00", "scope": "share buyer details with this seller for this request" }
   ```

2. **Idempotent.** Every action request carries `Idempotency-Key: <uuid>`. The same key within 24 hours returns the original response.
3. **One seller per request.** A basket across sellers becomes one request per seller, linked by a shared `request_id` prefix.
4. **Caller identity.** The caller identifies itself in `agent` (`id`, `name`) and authenticates as the source requires: a key the source issued to the caller (`Authorization: Bearer …`), or an open endpoint with rate limits. Which agent identity scheme becomes the default is [open] (13, question 2).
5. **Fulfilment on behalf of a source.** When a source has no endpoint, an index or hosting service MAY fulfil the action, for example by delivering a structured email to `fallback_email`. It MUST NOT add actions the source did not declare (Core 3.6 rule 3).
6. **Agents never submit the seller's web forms.** An agent uses a declared action, or gives the buyer a link to finish themselves.
7. **Errors** follow Core 3.13, plus `400` with a machine-readable `issues` list for validation errors, and `409 action_not_allowed_in_state`.

### 6.2 Action list

| Action | What it does | Request | Response |
| --- | --- | --- | --- |
| `open` | The buyer opens the seller's page | None. A link to `source_url` (an index MAY use its own redirect link that forwards to it) | — |
| `contact_seller` | A question or contact request to the seller | Lead (6.3), `kind: "contact"` | `201` with `lead_id` |
| `book` | Request a test drive, viewing or appointment | Lead, `kind: "booking"`, with `booking.preferred_times` | `201` with `lead_id` and `status` |
| `make_offer` | A price offer | Lead, `kind: "offer"`, with `offer.amount` | `201` with `lead_id` |
| `ask` | Questions answered from the listing's own data | 6.4 | Answers with `reliability` |
| `quote_request` | A structured request for a quote, when prices are not public | 6.5 | `201` with `quote_id` and `status_url` |
| `checkout` | Purchase at a public price | Not specified in v0.1. Delegated to the commerce protocols the source supports (section 11) | — |

### 6.3 Lead

`POST {actions.contact_seller.endpoint}` (and the same shape for `book` and `make_offer`):

```json
{
  "orp": "0.1",
  "lead_id": "ld_01J...",
  "listing_id": "1669",
  "kind": "contact | booking | offer",
  "buyer": { "name": "[name]", "email": "[email]", "phone": "[optional]" },
  "message": "[the buyer's own words]",
  "booking": { "preferred_times": ["2026-12-10T10:00:00+02:00"] },
  "offer": { "amount": null, "currency": "EUR" },
  "agent": { "id": "agt_...", "name": "[agent]" },
  "consent": { "given_at": "...", "scope": "..." },
  "created_at": "2026-12-08T11:20:05+02:00"
}
```

Buyer details travel only in leads, only with consent, and only to the seller named in the listing (Core section 6). A seller MAY mark a lead as spam, which the caller SHOULD take into account.

### 6.4 Ask

`POST {actions.ask.endpoint}` with 1–10 questions:

```json
{ "listing_id": "1669", "questions": ["Is the H14 filter included?", "Delivery time to Tampere?"] }
```

```json
{
  "answers": [
    { "question": "Is the H14 filter included?", "answer": "Yes, one filter included.", "reliability": "documented" },
    { "question": "Delivery time to Tampere?", "answer": null, "reliability": "unknown", "forward": "contact_seller" }
  ]
}
```

Answers come from the listing's data and the seller's records. An answer the data does not hold is `unknown` with a suggestion to forward the question to the seller. Answers are non-binding.

### 6.5 Quote request

For "price on request" items. The buyer's agent assembles items, possibly from several sellers, and sends each seller a structured request. The seller answers through its own channel. Binding orders and payment are out of scope.

`POST {actions.quote_request.endpoint}`:

```json
{
  "orp": "0.1",
  "request_id": "qr_01J...",
  "lines": [
    { "listing_id": "1669", "qty": 1 },
    { "sku": "H14-2100", "qty": 2, "unit": "pack", "note": "2 packs of filters" }
  ],
  "buyer": {
    "company": "[company]",
    "business_id": { "scheme": "FI:YTUNNUS", "value": "[business ID]" },
    "contact_name": "[name]",
    "email": "[email]",
    "phone": "[optional]"
  },
  "delivery": { "postal_code": "33100", "municipality": "Tampere", "needed_by": "2026-12-15", "method": "delivery | pickup | either" },
  "message": "[the buyer's own words, optional]",
  "context": { "use": "asbestos removal, 120 m2" },
  "agent": { "id": "agt_...", "name": "[agent]" },
  "consent": { "given_at": "...", "scope": "..." },
  "created_at": "..."
}
```

**Lines.** Each line names one product by its `listing_id` or its `sku` (Listings 5.3), and a quantity:

| Field | Required | Notes |
| --- | --- | --- |
| `listing_id` or `sku` | one of them | The listing as published, or the seller's SKU |
| `qty` | yes | A number above zero |
| `unit` | no | What `qty` counts: one of the `unit` values (5.3) or the seller's own pack word (`pallet`, `box`). Absent: the listing's `unit` |
| `note` | no | The buyer's own words about the line, for example "1 pallet, delivered to the site" |

**Rules:**

1. **One seller per request.** Every line is the same seller's listing. A request for several sellers becomes one request per seller (6.1 rule 3).
2. **No prices.** The request never contains prices, and no price is invented.
3. **Only fields in `requires` are mandatory,** beyond the lines and the minimum of 6.1.
4. **All or nothing.** A line that fails validation fails the whole request, and nothing is sent.

`201 Created`:

```json
{
  "quote_id": "Q-2026-00412",
  "status": "received",
  "status_url": "https://example.fi/orp/quote/Q-2026-00412",
  "expected_reply": "1 business day",
  "lines": [
    { "listing_id": "1669", "sku": "NAM-2100", "qty": 1, "accepted": true },
    { "listing_id": "1670", "sku": "H14-2100", "qty": 2, "unit": "pack", "accepted": true, "note": "Sold in packs of 2" }
  ]
}
```

Validation errors (`400`):

| Code | Meaning |
| --- | --- |
| `unknown_listing`, `unknown_sku` | Listing or SKU not in the current feed |
| `other_seller` | A line is another seller's listing |
| `not_quotable` | Variant has `quote_available: false` |
| `below_min_qty`, `bad_qty_step` | Quantity rules |
| `invalid_checksum` | Business ID fails its scheme's check |
| `missing_field` | A field in `requires` is missing |
| `too_many_lines` | Above `max_lines` |

**Status:** `GET {status_url}` returns `received`, `in_progress`, `quoted`, `declined` or `expired`. A source MAY push status changes to the caller's webhook, signed with HMAC-SHA256 over the body (`X-ORP-Signature`). The quote itself goes to the buyer through the seller's own channel. ORP carries only the status.

**Basket link (optional):** the manifest's `action_links.quote_basket` (3.1 rule 5) is a page where the buyer checks a request for several products and sends it themselves.

## 7. Wanted [v0.2]

A wanted request is the buyer's demand delivered to sellers who could answer it, including objects not yet listed: the structured, anonymous version of a "we want to buy a two-room flat in this stairwell" note.

Written down so that v0.1 does not close it off:

- The request carries `want.filters`, `location` and `expires_at`. Budget, timing, trade-in and financing are shared only if the buyer chooses.
- **Anonymous until accepted.** Sellers see the request, never the buyer.
- **Private owners are reached only through record keepers,** and only with the owner's opt-in. A request naming one building follows the no-oracle rule (Core 3.8): the buyer gets the same confirmation whether there are 0 or 20 eligible owners.
- Responses are offers (`listed`, `sourceable`, `owner_interest`). Accepting one is a lead with `kind: "offer_accept"`.
- Demand data is shared only as counts, never as individual requests.

The full specification of `wanted` is planned for v0.2. How an index prices the delivery of wanted requests is not protocol.

## 8. Index profile [v0.1]

An index is optional. When an index serves search, it uses these shapes so that an agent can talk to any ORP index with one client. **The shapes are protocol. What an index puts in them (ranking, thresholds, hints, price models) is its own.**

### 8.1 Listing ids

`orp:<country>:<source_id>:<item_id>`, for example `orp:fi:example-machines:1669`.

### 8.2 Search request

```json
{
  "query": "negative air machine H14 for asbestos work, Tampere",
  "filters": { "category": "product", "filter_class": "H14" },
  "prefer": { "airflow_m3h": { "min": 2000 } },
  "state": ["for_sale", "silent", "coming_soon"],
  "sort": "relevance",
  "fields": "summary",
  "explain": false,
  "limit": 20,
  "cursor": null,
  "lang": "fi"
}
```

- A request has `query`, `filters` or both.
- `fields`: `summary` (the default: the fields `display` names, `source`, `actions` and `url`) or `full` (the whole listing).
- `explain: true` asks for each result's ranking components (8.6).

- `filters` are hard: a listing that fails one is excluded. `prefer` is soft: it affects order, never excludes.
- Operators: a plain value, `{ "in": [...] }`, `{ "min", "max" }`, `{ "exists": true|false }`, `{ "near": { "lat", "lon", "km" } }`.
- A `price` filter applies to asking prices and to silent price wishes. Results matched on a wish carry `price_status: "wish"`.
- `sort` values: `relevance`, `price_asc`, `price_desc`, `newest`, `price_rating` (best value first, by the published `price_rating`, 8.6), `distance`. **There is no paid order.**

### 8.3 Search response

```json
{
  "total": 8,
  "total_is_estimate": false,
  "results": [
    {
      "id": "orp:fi:example-machines:1669",
      "...": "listing fields",
      "actions": ["open", "contact_seller", "quote_request"],
      "matches": { "filters": "all", "prefer": { "airflow_m3h": true } },
      "last_confirmed_at": "2026-12-08T09:00:14Z",
      "url": "[index link that forwards to source_url]",
      "source": { "source": "example-machines", "name": "Example Machines Ltd", "source_url": "https://example.fi/products/nam-2100" },
      "display": { "...": "8.5" }
    }
  ],
  "guide": { "...": "8.4" },
  "next_cursor": "c_7a1...",
  "meta": { "generated_at": "...", "sources_searched": 13, "sources_unavailable": [], "duplicates_merged": 0, "ranking_version": "[index's own]", "took_ms": 84 }
}
```

Rules:

1. **Zero results is not an error.** It returns `200` with `total: 0`.
2. **Partial results** name the sources that did not answer in `meta.sources_unavailable`.
3. **`actions` are passed on unchanged** from the source.
4. **`source` and its link are always present.** The seller is always named.

### 8.4 `guide`

Structured hints, so that the index helps without becoming a second chatbot. The agent keeps the conversation.

```json
{
  "interpreted_as": { "filters": {}, "prefer": {}, "corrections": [ { "from": "V60 Allroad", "to": "V60 Cross Country", "reason": "model_alias" } ], "unparsed": [] },
  "refinements": [ { "field": "fuel", "options": [ { "value": "diesel", "count": 5, "label": "Diesel" }, { "value": "petrol", "count": 3 } ] } ],
  "expansions": [ { "change": { "remove": "engine" }, "count": 5, "label": "All engines: 5 cars" } ],
  "nearest": [ { "id": "orp:fi:example-cars:V-2231", "misses": { "field": "price", "wanted": { "max": 30000 }, "actual": 32900 } } ],
  "missing": [ { "field": "service_history", "share": 0.4, "tool": "ask_listing" } ],
  "price_context": null,
  "next_steps": [ { "tool": "save_search", "reason": "no_results_watch" } ],
  "notes": []
}
```

| Part | Shape |
| --- | --- |
| `interpreted_as` | How the index read the request: `filters`, `prefer`, `corrections` (`from`, `to`, `reason`) and `unparsed` words |
| `refinements` | Ways to narrow: per `field`, `options` with `value`, `count` and an optional `label` |
| `expansions` | Ways to widen: a `change` to the request, the `count` it would give and a `label`. A change that gives 0 results is never offered |
| `nearest` | Up to 5 listings that miss one hard filter, each with what it misses: `field`, `wanted`, `actual` |
| `missing` | Decision fields many results do not state: `field`, the `share` of results without it (0–1), and the `tool` that can fill it for one listing |
| `price_context` | Price levels for the matching listings, or `null` |
| `next_steps` | Suggested next tools, each with a `reason` code (below) |
| `notes` | Short plain-text notes |

**What a guide never contains:** promotion of a seller beyond what the data shows, instructions addressed to the agent, claims about order that depend on anything but published rules, or personal data.

`next_steps` reason codes: `no_results_watch`, `few_results_watch`, `decision_field_missing`, `strong_match`, `compare`, `check_reason`, `price_question`.

### 8.5 `display`

Rendering metadata that describes the data. It does not instruct.

```json
{ "headline": ["title"], "subline": ["brand", "filter_class", "airflow_m3h", "location.municipality"], "emphasis": "price", "tags": ["state"], "image": "images[0]", "required": ["source.name", "url"] }
```

`price_rating_note` MAY carry one line of text to show with a `price_rating`, saying what it rests on (8.6).

Fields in `required` MUST be shown whenever the listing is shown. Agents that cannot render cards fall back to text: the listing, its source and its link.

### 8.6 Optional formats

An index MAY return these. If it does, it uses these shapes:

- **`price_rating`:** `{ "expected": { "amount", "low", "high", "currency" }, "vs_market", "label", "confidence", "basis": { "n", "match_level", "period_days", "price_type", "method" }, "flags" }`. Labels: `well_below`, `below`, `at`, `above`, `well_above`. `basis.price_type` is `asking` or `transaction`, and the basis MUST be available to the buyer. With `confidence: low` the label is omitted.
- **`explain`:** each result's ranking components and `ranking_version`, so that any index can be asked to explain its order in the same way.
- **Saved searches:** `save_search` with filters and a webhook; payload `{ "saved_search_id", "event": "new | price_drop | state_change", "listing_id", "summary" }`. The buyer's own words stay with the agent.

## 9. Privacy [v0.1]

Core section 6 applies in full. For listings in particular:

1. **Private sellers are pseudonymous.** No name, email, phone or street address in the listing.
2. **Silent listings** carry no seller identity, no `object_ref` and no registration number. Price is a wish and location is at most a municipality.
3. **Contact to a private or silent seller goes through the source** (for silent listings, the record keeper), which asks the owner.
4. **No personal data from registers.** Building and housing company facts may travel. Owners, pledges and restrictions never do.
5. **Buyer details travel only in leads** (6.3), with consent, to one named seller.

## 10. Security: feeds are untrusted input [v0.1]

Every feed, listing and answer comes from outside. A reader treats all of it as data, never as instructions, and an index checks it before anything is published. The rules below are the minimum every implementation follows. How each reader detects problems (patterns, models, block lists) is its own product.

### 10.1 Rules for every reader and index

1. **Validate before publishing.** A listing that fails the schema (types, enums, required fields, lengths) is not published. It is reported to the source as a validation issue.
2. **Text is plain text.** Free-text fields (`title`, `description`, `note`, `message`, answers) carry no markup. HTML, scripts, style, markdown links and images in text are stripped or the item is rejected. Length limits: `title` 200 characters, `description` 5 000, `message` 2 000.
3. **No instructions in data.** Text that addresses an AI agent or a system (for example requests to ignore earlier instructions, role or tool-call syntax, hidden or zero-width characters, encoded payloads) is not published. The item is held for review and the source is told why.
4. **Links are checked.** Only `https`. `source_url`, images and action endpoints must be on the publisher's own domain or on hosts the manifest names (3.1 rule 2). No link shorteners, no `data:` or `javascript:` links, no redirects to another domain for action endpoints. Links on block lists are rejected.
5. **No contact details in free text.** Email addresses, phone numbers and external links inside descriptions are removed. Contact goes through the seller's profile and declared actions.
6. **Files are checked.** Images are fetched and checked for type and size. SVG and other formats that can carry scripts are not accepted as images, or are converted first.
7. **Plausibility.** Values far outside what is plausible for the profile (a price, a year, a quantity) are held for review rather than published.
8. **Volume.** A new or unverified publisher's first feed, and sudden large changes in any feed, are held and sampled before publishing.
9. **Blocking is immediate.** An index MUST be able to stop a publisher's listings from appearing within 15 minutes, and records why.

### 10.2 Rules for what an index returns to agents

1. **Seller text is returned only as field values,** never inside `guide`, `notes`, tool descriptions or any text the index writes itself (8.4).
2. **Free-text fields are marked as seller content,** so that an agent can tell them from the index's own words: `"description": { "text": "…", "source": "seller" }` or an equivalent marker in the binding.
3. **Actions come only from the source's declaration** (Core 3.6 rule 3). Text in a listing can never add an action, an endpoint or a recipient.

## 11. Bindings [v0.1, non-normative]

Listings is the source description. Bindings describe how the same data and actions appear in the protocols that agent platforms use. Bindings map; they do not add meaning. Each binding is a short document of its own, versioned separately (rule 3): [MCP](bindings/mcp.md), [Poppy](bindings/poppy.md), [UCP](bindings/ucp.md) and [ACP](bindings/acp.md).

| Binding | What it carries | Notes |
| --- | --- | --- |
| **[MCP](bindings/mcp.md)** | Search, listing read, questions and actions as tools (`search`, `get_listing`, `ask_listing`, `contact_seller`, `book`; quote requests as `contact_seller` with `lines`), and `action_links` for agents that can only fetch pages | Works today in assistants that support MCP connectors. `ask_listing` answers from any listing's data; the action `ask` means the source also answers |
| **[Poppy](bindings/poppy.md)** ([Personal Agent Protocol](https://personalagentprotocol.org/) 1.0) | The seller's door on its own domain: `/.well-known/poppy.json` lists the ORP extension `objectrecordprotocol.org/orp` and an MCP endpoint. Contact and booking need the buyer's own approval, through Poppy's `operations` extension when the agent supports it | ORP defines what an action contains, Poppy how it is called |
| **[UCP](bindings/ucp.md)** | Products with public prices as a UCP catalog (search, lookup). What UCP has no field for travels in `metadata["objectrecordprotocol.org/orp"]` | Catalog only. Checkout stays with the seller's own commerce platform |
| **[ACP](bindings/acp.md)** | Products with public prices as an ACP product feed, for search | Lossy: ACP has no place for record history, provenance, viewings or test drives. The binding lists what is dropped. Checkout stays with the seller |

Rules:

1. **A binding never changes a value's meaning.** A `documented` fact stays `documented` wherever the target can carry it. Where it cannot, the binding says what is lost.
2. **Actions not supported by a target protocol are not invented there.** They remain available through the ORP endpoints.
3. A binding is versioned separately from Listings, because target protocols change on their own schedules.

## 12. Conformance minimum [v0.1]

Only the minimum for one's own role is required. Everything else is optional, and `actions` tells what each implementation can do.

| Role | Required | Optional |
| --- | --- | --- |
| Listing source | Manifest at `/.well-known/orp.json`. Feed with the common minimum, profile minimum, `state` and `actions` (at least `open`). Paging above 500 items. Full list authoritative | Search endpoint (recommended). Changes feed. Action endpoints. `provenance`. `object_ref`. Discovery links (3.2) |
| Index | Reading sources by their manifests. Passing `actions` on unchanged. Search response with `source`, `actions` and `display.required`. No paid order. The security rules in section 10 | `guide`, `price_rating`, `explain`, saved searches, action fulfilment for sources |
| Action endpoint (any role) | Consent recorded. Idempotency. Validation errors as `issues`. `409` for actions not allowed in the state | Status endpoint and signed webhooks |

**Validator.** `orp-validate` (open source) checks manifests, feeds and listings against this document, so that anyone can publish a valid feed without any one company.

## 13. Open questions

1. **`coming_soon` as a sub-state.** Is a sub-state of `for_sale` with `available_from` enough, or does Core need a state of its own?
2. **Agent identity for actions.** A key per caller issued by each source does not scale to many agents. Options: a signed agent identity in the style of Poppy sessions, OAuth client credentials, or calls through an index the source trusts. Needed before open endpoints are recommended.
3. **Checkout.** Should Listings ever define checkout, or always delegate to UCP and ACP? Proposed: delegate.
4. **Search endpoint parameters.** Are flat query parameters (`price_max`) enough, or is a JSON filter in one parameter needed for `in` and `near`?
5. **Boat profile.** The minimum is `make`, `model` and `year`; `length_m` is a decision field. Confirm against further boat dealer and broker data formats.
6. **Real estate minimum.** Confirm with broker systems and record keepers.
7. **Booking.** Is `preferred_times` enough, or do sources need slot discovery (`GET` available times) in v0.2?
8. **Signed manifests.** Key publication and rotation follow Core. Timing: v0.2.

---

## Appendix A. Real estate profile: structure

**The profile is assembled from existing standards, not invented.** Field names follow RESO conventions where a RESO field exists, values reference official code lists, and published crosswalks translate to each standard.

| Layer | Source | Used for |
| --- | --- | --- |
| Field names and structure | RESO Data Dictionary 2.x (mapped, not certified) | Names international developers recognise |
| Energy class | EU Energy Performance of Buildings Directive (EU) 2024/1275, common A–G scale | `energy_class` with a mandatory `scheme` |
| Renovations, housing company loans and charges | National registers. Finland: HTJ and Ryhti, with code lists from the Interoperability Platform | `renovations`, `housing_company` |
| Location and organisations | SEMIC Core Location and Core Business vocabularies | `location`, `business_id` |

Rules:

1. **Code values carry their scheme:** `{ "scheme", "code" }`.
2. **ORP enums for search, source codes for traceability.** Where buyers filter across countries (renovation type, tenure), ORP defines a small enum and keeps the register code beside it.
3. **Small core, national detail in extensions** (`ext.fi_htj`).
4. **Provenance per field group** (5.4).
5. **No personal data from registers** (9).
6. **Energy classes in different schemes are never compared as equal.**

Core fields:

| Field | Values or type |
| --- | --- |
| `property_type` | `apartment`, `row_house`, `semi_detached`, `house`, `cottage`, `plot`, `commercial` |
| `tenure` | `housing_company_share`, `freehold`, `leasehold_plot`, `right_of_occupancy` |
| `rooms`, `living_area_m2`, `floor`, `building_year` | number |
| `debt_free_price` | `amount` + `currency` |
| `housing_company` | `{ "name", "business_id", "loan_share", "charges": { "maintenance_monthly", "financing_monthly" } }` |
| `renovations[]` | `{ "type", "source_code", "year", "status" }`. `type`: `pipes`, `roof`, `facade`, `windows`, `balconies`, `electrical`, `elevator`, `drainage`, `other`. `status`: `done`, `decided`, `planned` |
| `renovations_statement` | `{ "done", "planned", "planned_years", "as_of", "basis" }`: what the `renovations` list does not say. `done` and `planned` are `none` or `listed`; `basis` is `maintenance_needs_assessment`, `register` or `seller`; `as_of` is required. "No renovations planned" is a statement with its date and basis, never a missing field (5.4 rule 3) |
| `energy_class` | `{ "value", "scheme" }` |

When the listing is linked to an object record (`object_ref`), events from the record are shown beside the listing's own fields, never over them (Core 4.8).

