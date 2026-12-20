# Object Record Protocol: Core and Records v0.1

**Status:** draft v0.1, published for public review on 20 December 2026 (last content change 2 December 2026). Sections marked [v0.1] are being tested in implementations. Nothing is final before 1.0. Comments and proposals: [GitHub issues](https://github.com/objectrecordprotocol/orp/issues).

**Licence:** specification [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), reference code [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0).

> Every object has a record and a state. The record is its memory: what happened, and who attested it. The state is what is happening now: not for sale, quietly considered, for sale, sold. Listings are states, and records outlive them.

This document specifies the **Core** and the **Records** module. Two modules build on the same Core and are specified separately: [**Listings**](listings.md) (listing profiles, feeds, leads, `quote_request`, `wanted`) and [**Businesses**](businesses.md) (business profiles and credentials).

Each section is marked with its status:

- **[v0.1]**: proposed for v0.1. Implementations are being tested against it.
- **[v0.2]**: proposed for v0.2. It is written down so that v0.1 implementations do not close it off. It is not yet required.
- **[open]**: not settled. Options are listed in section 9.

The key words MUST, MUST NOT, SHOULD and MAY are used as in RFC 2119.

---

## 1. Why

A home, a car, a boat or a machine has a long life. Its history comes from many places: registers, property managers, service companies, contractors and the owner. Each of them keeps its own piece. When one of them changes, its piece of the history leaves with it.

This happens throughout ownership, not only at sale:

- A new property manager or service company starts without the history.
- Renovation documents sit in someone's inbox, so the next contractor starts by guessing.
- An insurance claim, a warranty case or a loan means collecting proof by hand.
- Each sale starts from scratch, and re-listing an object resets its history.
- Every system is wired to every other system separately (N × M integrations).

**ORP reverses the model.** Systems do not own an object's data. They write to the object's record and read from it with the owner's consent. When a system changes, the record stays with the object, and the next system continues where the last one stopped. With ORP each system implements the protocol once (N + M).

ORP specifies only what passes between services. User interfaces, tools, workflows and agent integrations belong to each implementer.

## 2. Model [v0.1]

### 2.1 Object, record, state

| Concept | Meaning |
| --- | --- |
| **Object** | A permanent identity: a housing company share, a property, a building, a vehicle, a boat, a serial-numbered device. |
| **Record** | The object's memory: events and their evidence. It grows over the object's whole life while the writers change. |
| **State** | What is happening to the object now. A state always belongs to the object, never to a listing. |

| State | Meaning | Set by |
| --- | --- | --- |
| `not_for_sale` | The default | Owner |
| `silent` | The owner is considering a sale. Visible in search only with the owner's explicit permission, and only pseudonymously | Owner, through the record keeper |
| `for_sale` | On offer, with terms in the listing | Seller or broker |
| `reserved` | A deal is agreed but not completed | Seller |
| `sold` | Sold. The record moves to the new owner | Seller, confirmed by the record keeper |

Further states (for example `for_rent`) fit the same model and are left to later modules.

**A listing is the content of the `for_sale` state:** price, terms, seller and source. When the state ends, the listing ends. The object and its record remain.

This has four consequences:

- **Re-listing resets nothing.** Time on market, price history and earlier sales belong to the object.
- **Duplicates disappear.** The same object in several channels is one object with several listings.
- **A state change is a record event.** Sale dates stay in the history. The parties to a sale do not.
- **Not every object has both.** A catalogue product has a state but no record. An apartment building that is never sold has a record but may have no state.

**Two kinds of object.** An object is either an individual or a catalogue product:

| Kind | Example | Identifier | State | Record |
| --- | --- | --- | --- | --- |
| **Individual** | This apartment, this car, this serial-numbered heat pump | `FI:PHT`, `VIN`, `HIN`, `SGTIN`, `serial`, … (3.2) | Yes | Yes |
| **Catalogue product** | A product model sold in many identical units, such as a negative air machine with 40 in stock | `GTIN`, or the seller's `sku` | Yes: on offer, its terms and availability (Listings) | No. A product type has no history of its own; its units do |

When a unit of a catalogue product gets its own identity, for example a serial number at sale or installation, it is an individual with its own record. It MAY name its product with the relation `instance_of` [v0.2] (3.5), so that a reader can find the product's documentation from the unit.

**Businesses are parties, not objects.** A business writes to records, attests events and sells objects. It is identified by its business ID (3.4) and described by its business profile ([Businesses](businesses.md)), not by an object record. Businesses reuses the mechanics of Records (events, append only, hash chain, keepers, portability), but the rules that protect objects and their owners (no oracle, consent by the owner of each level) do not apply to the public facts about a business. What a business owns or uses, such as premises, vehicles and machines, are objects.

### 2.2 Objects, state and methods

| Object-oriented term | ORP |
| --- | --- |
| Object identity | Object identifier (`VIN`, `FI:HC-SHARES`, SGTIN, …) |
| Class and instance | Catalogue product (`GTIN`) and its individual units, linked by `instance_of` [v0.2] |
| Attributes | Object properties (size, model year, equipment) |
| Composition and references | Relations (`part_of`, `contains`, `entitles`) |
| History and log | Record: events and evidence |
| State | `not_for_sale`, `silent`, `for_sale`, `reserved`, `sold` |
| Methods | Actions (`open`, `contact_seller`, `ask`, `book`, `quote_request`, `make_offer`, `checkout`, `transfer`) |

ORP follows the state pattern. The actions available depend on the state, and the object publishes them itself (3.6).

## 3. Core

### 3.1 Roles [v0.1]

| Role | Examples | Implements |
| --- | --- | --- |
| **Record keeper** | An owner's service, a property management system, a service shop system | Core + Records (server side): resolve, record read, consent, link status |
| **Writer** | Property manager, contractor, service company, register, owner | Records (writes events through a record keeper) [v0.2] |
| **Reader** | Insurer, bank, valuer, next contractor, buyer's agent | Reads through a link, with consent |
| **Listing source** | Broker system, dealer inventory, web shop | Core + Listings (source side) |
| **Linker** | Broker system, index, portal | Core linking + Records (reader side) |
| **Index** | Any aggregating search service | Core + Listings (index side); usually also a linker |
| **Agent or app** | AI assistants, owner apps | Uses the APIs. Does not implement the protocol itself |

A single organisation may hold several roles. One object may have several record keepers, for example an owner's service and a service that keeps professional entries for the building.

**No one has to go through a middleman.** A listing source can enrich its listings directly from a record keeper. An index adds value in a different way: an agent finds objects from every source in one place, with common fields, ready to act on.

### 3.2 Object identifiers [v0.1]

```json
"object_id": { "scheme": "VIN", "value": "YV1ZWA8U1M1234567" }
```

| Scheme | Object | Value |
| --- | --- | --- |
| `FI:HC-SHARES` | Housing company share | Housing company business ID + share number range |
| `FI:KIINTEISTOTUNNUS` | Real property | Property ID, e.g. `091-001-0001-0001` |
| `FI:PRT` | Building | Permanent building identifier |
| `FI:PHT` | Apartment | Permanent apartment identifier |
| `VIN` | Vehicle | Vehicle identification number |
| `HIN` | Boat | Hull identification number |
| `SGTIN` | Serialised product | GS1 serialised GTIN |
| `serial` | Device or component | Manufacturer + serial number |
| `<CC>:<SCHEME>` | Other national identifiers | Country code + register name |

An object MAY have several identifiers (`object_ids: [...]`).

A catalogue product is identified by its `GTIN`, or within one seller by its `sku` (Listings 5.3). A GTIN names a product type, not an individual, so it reveals nothing about any owner and is published freely. The rule below applies to the identifiers of individuals.

**Object identifiers are never published.** They MUST NOT appear in listings, search results or record reads. They are exchanged only between a linker and a record keeper, during `resolve` (4.4). Everything else carries an `object_ref`.

The one exception is the public skeleton (4.3). Its `anchors` MAY carry the identifiers of buildings and real property (`FI:PRT`, `FI:KIINTEISTOTUNNUS` and their equivalents in other countries), because these are public in the registers the skeleton is built from and do not point to any one owner's possession. Identifiers of shares, apartments, vehicles, boats and serial-numbered items (`FI:HC-SHARES`, `FI:PHT`, `VIN`, `HIN`, `SGTIN`, `serial`) never appear in a skeleton.

### 3.3 Object references and namespaced IDs [v0.1]

```json
"object_ref": { "record_keeper": "keeper.example", "ref": "K-1005" }
```

- `record_keeper` identifies the record keeper by the domain that serves its manifest (3.10).
- `ref` is the record keeper's own reference. It is pseudonymous and MUST NOT encode an owner's identity or an object identifier.
- Event IDs are namespaced by the record keeper: `keeper.example:ev-42`. A reference to another keeper's event therefore names that keeper.

How references survive a change of record keeper is [open] (9, question 8).

### 3.4 Business identifiers [v0.1]

```json
"business_id": { "scheme": "FI:YTUNNUS", "value": "1234567-8" }
```

| Scheme | Meaning |
| --- | --- |
| `<CC>:<REGISTER>` | National register, e.g. `FI:YTUNNUS`, `SE:ORGNR`, `DK:CVR` |
| `EU:VAT` | EU VAT number, checkable through VIES |
| `LEI` | Legal Entity Identifier |

Every organisation that attests an event is identified by its business ID. Individuals are not identified (section 6).

### 3.5 Relations [v0.1]

Objects can be part of other objects. **One relation model covers both cases:**

- **Components:** a heat pump in a building, an engine in a car. A component has its own identifier and its own service history, and it moves with its parent.
- **Hierarchy:** a property has buildings, a building has apartments, and shares entitle their holder to an apartment. Each level has its own owner, its own consent and often its own record keeper.

| Relation | Inverse | Meaning | Default `transfer` | Example |
| --- | --- | --- | --- | --- |
| `part_of` | `contains` | Physical whole | `independent` | Apartment → building → property |
| `part_of` | `contains` | Physical whole | `with_parent` | Heat pump → building, engine → car |
| `entitles` | `entitled_by` | Right of possession | `independent` | Shares → apartment |
| `instance_of` [v0.2] | — | The product an individual is a unit of | — | Serial-numbered heat pump → its product model |

```json
"relations": [
  { "type": "part_of", "object_ref": { "record_keeper": "buildings.example", "ref": "B-0001" }, "transfer": "independent" }
]
```

`instance_of` points to a catalogue product, not to a record, so it carries the product's identifier instead of an `object_ref`:

```json
{ "type": "instance_of", "product": { "scheme": "GTIN", "value": "06414100000017" } }
```

Rules:

1. When `transfer` is absent, it is `independent`.
2. `with_parent`: when the parent is sold, the part moves with it. A part can be detached and attached to another object, for example when a device is replaced. Both steps are record events on both objects (`detached`, `attached`).
3. `independent`: the level has its own owner and its own consent (3.7). A sale does not move the levels above or below it.
4. **An event is recorded on the object it concerns.** A pipe renovation belongs to the building, a kitchen renovation to the apartment, a compressor replacement to the heat pump.
5. A reader sees events on related objects by following references. **Nothing is copied.** Each object answers for its own record.
6. Related objects MAY be held by different record keepers.

Before relations existed, events used `scope` (`building`, `apartment`, `property`, `vehicle`, `component`). `scope` is kept in v0.1 as a hint for older readers. Relations take precedence over it.

### 3.6 States and actions [v0.1]

**The object says what can be done with it.** Every object or listing that has a state MUST carry `actions`: the list of actions allowed right now.

| State | Allowed actions |
| --- | --- |
| `for_sale` | `open` (required), plus any of `contact_seller`, `ask`, `book`, `make_offer`, `quote_request`, `checkout` that the source declares |
| `silent` | `contact_seller` only, delivered through the record keeper. The owner decides whether to answer |
| `reserved` | `open`, `ask` |
| `sold` | `transfer` (4.11) |
| `not_for_sale` | None in search. Not shown in search |

Rules:

1. **Missing and empty are different.** A missing `actions` field is a validation error. An empty list means read only.
2. **The source declares the actions.** When an index converts a feed on the source's behalf, the conversion sets the actions the source actually supports. That is the source's declaration, made at conversion and versioned with the mapping.
3. **Intermediaries pass actions on unchanged.** An index or linker MAY fulfil an action for the source (for example, by delivering a lead by email). It MUST NOT add actions. An action not allowed in the state is dropped and reported as a validation issue.
4. Calling an action not allowed in the current state returns `409 action_not_allowed_in_state`.
5. `actions` lists what can be done to the object. An index's own tools (search, saved searches) are not object actions.

**Why `actions` is required:** ORP's promise is acting, not only reading. If the field were optional, an agent could not tell "nothing" from "not stated". An empty list is a clear answer.

**Silent objects** are pseudonymous. They carry no seller identity and no `object_ref`. Their location is given to municipality level at most, and their price is a wish (`price_status: wish`). Because a silent object has no `object_ref`, no one can merge it with a public listing. That is the privacy guarantee.

### 3.7 Consent [v0.1]

1. **Consent is given at the source.** The owner decides at the record keeper what is shared, which fields, and with whom.
2. **Consent is given by the owner of the level the data concerns.** In an apartment building, the housing company decides about the building's record and the shareholder about the apartment and the shares. In a detached house, one owner decides both.
3. **Consent covers a phase of the object's life, not the whole record.** The phases are planning and construction, use and maintenance, renovation, sale and demolition. Consent is time-limited and ends when the phase ends. For example, a renovation planner reads the baseline data while the work lasts, and a broker reads the sale-relevant data while the sale lasts.
4. **Revocation takes effect immediately.** The next read through a revoked link fails (4.6).
5. A buyer decides in their own agent whether to share their contact details.

The way an owner gives consent (screens, flows, defaults) is the record keeper's product and is not specified.

**Sale-related building data.** Data that the law already requires at the sale of a housing company share (for example completed renovations and the maintenance needs survey) MAY be linked to the share's `for_sale` listing with the seller's consent alone. Wider building data (inspection reports, photos), or reading for purposes other than the sale, needs the housing company's consent. A building record shows only events concerning the building and the apartment being sold. Other apartments' alterations are never shown.

### 3.8 No oracle [v0.1]

**An API MUST NOT reveal, without permission, that an object or an owner exists.**

- In every negative case (no object, no consent, silent sale, ambiguous match, conflicting hints), the response is the same. It has the same shape and the same timing class, and it is rate limited per caller.
- **The rule protects records, not public base data.** A record keeper MAY serve a public skeleton built from public registers for every object it covers (4.3). Its existence reveals nothing about anyone. What is never revealed without permission is whether owner or professional entries exist.
- After revocation, a record read returns the same answer as for an unknown object.

### 3.9 Provenance and reliability [v0.1]

Every fact carries where it came from.

| `reliability` | Meaning |
| --- | --- |
| `documented` | Attested by a register, or by a professional with a document (invoice, service report, inspection report) |
| `owner_stated` | Stated by the owner (or a previous owner) |
| `derived` | Computed or extracted by software. The computing party is named |
| `unknown` | Not known |

```json
"attested_by": { "role": "professional", "business_id": { "scheme": "FI:YTUNNUS", "value": "1234567-8" }, "qualification": "waterproofer" }
```

| `attested_by.role` | Reliability | Notes |
| --- | --- | --- |
| `register` (+ `scheme`) | `documented` | e.g. a building register or a vehicle register |
| `professional` (+ `business_id`, optional `qualification`) | `documented` when backed by a document (invoice, service or inspection report) | `qualification`: e.g. `energy_expert`, `supervisor`, `waterproofer` |
| `housing_company` (+ `business_id`) | `documented` | A legal person, recorded by role and business ID |
| `property_manager` (+ `business_id`) | `documented` | |
| `utility` (+ `business_id`) | `documented` | e.g. metered energy consumption |
| `owner` | `owner_stated` | Becomes "stated by a previous owner" after a sale |
| `keeper_ai` | `derived` | Only for what the software itself computed or read from free text or images |

Rules:

1. **Provenance is not laundered in transit.** A `documented` fact stays `documented`, with its `attested_by`, however many services it passes through.
2. **Reliability comes from the attester, not the tool.** A supervisor's sign-off is `documented` whether it was entered with the record keeper's own app or through the supervisor's own system. When a record keeper's AI answers from a recorded fact, the answer keeps that fact's reliability.
3. **`unknown` is never "no".** A reader MUST NOT present `unknown` as a negative answer.
4. **A seller may always speak in their own name.** "Pipes renovated 2019" in a listing is listing data, not a record read, and needs no record keeper's permission. Its reliability and attester say what it rests on. Events from a linked record are shown beside the listing's own data, never over it.

### 3.10 Discovery [v0.1]

Every ORP service publishes a manifest at `/.well-known/orp.json`. Paths are under `/orp/`.

```json
{
  "orp": "0.1",
  "publisher": { "name": "Example Keeper Ltd", "business_id": { "scheme": "FI:YTUNNUS", "value": "1234567-8" }, "country": "FI" },
  "roles": ["record_keeper"],
  "record_keeper": {
    "resolve": "https://keeper.example/orp/objects/resolve",
    "record": "https://keeper.example/orp/objects/{ref}/record",
    "links": "https://keeper.example/orp/links/{link_id}",
    "public": "https://keeper.example/orp/objects/{ref}/public",
    "object_schemes": ["FI:HC-SHARES", "FI:PRT", "VIN"],
    "event_types": ["renovation", "maintenance", "inspection", "damage", "ownership_change", "document"],
    "use_terms": "https://keeper.example/orp/terms"
  },
  "contact": "orp@keeper.example",
  "updated_at": "2026-12-02T09:00:00+02:00"
}
```

The `roles` list and the `record_keeper` block are proposed here. The listing source block of the manifest is specified in [Listings](listings.md) 3.1, and the business keeper block in [Businesses](businesses.md) 9.1.

### 3.11 Service authentication [v0.1]

ORP is service to service. Linkers, writers and readers authenticate to record keepers.

- v0.1: API keys (`Authorization: Bearer …`), issued per linker by the record keeper.
- Later: OAuth 2.0 client credentials. Whether links should be signed tokens is [open] (9, question 3).

Public skeleton reads (4.3) MAY require a key for rate limiting only. The response MUST be the same for every caller.

### 3.12 Extensions [v0.1]

- The core vocabulary is kept small.
- An implementer MAY use its own types and fields immediately under a reverse-domain namespace, for example `com.example.energy_survey`.
- **A reader that does not know a type shows it as a generic event. It does not reject it.**
- A type joins the core vocabulary when at least two independent implementers use it.
- **Generality test:** every Records concept must also work for something other than a home, for example a car's service book or a machine's maintenance history.
- Code values from authorities and standards travel with their scheme: `source_code: { "scheme", "code" }`. ORP carries code lists. It does not define them.

### 3.13 Errors [v0.1]

| Status | Code | When |
| --- | --- | --- |
| `400` | `invalid_request` | Malformed request |
| `401` | `unauthorized` | Missing or invalid credentials |
| `404` | `not_found` | Unknown object, or a revoked link (same answer, 3.8) |
| `409` | `action_not_allowed_in_state` | Action not allowed in the current state |
| `410` | `link_ended` | Link revoked or expired. Returned to the linker that held it |
| `429` | `rate_limited` | With `retry_after` |

## 4. Records

### 4.1 Event [v0.1]

```json
{
  "id": "keeper.example:ev-42",
  "type": "renovation",
  "subtype": "pipes",
  "date": "2019-06-30",
  "year": 2019,
  "status": "done",
  "attested_by": { "role": "property_manager", "business_id": { "scheme": "FI:YTUNNUS", "value": "1234567-8" } },
  "reliability": "documented",
  "source_code": { "scheme": "FI:HTJ", "code": "…" },
  "refs": ["buildings.example:ev-7"],
  "fulfils": null,
  "step": null,
  "documents": [ { "kind": "invoice", "year": 2019, "sha256": "9f2c…", "shareable": true } ],
  "description": "Pipe renovation"
}
```

| Field | Required | Notes |
| --- | --- | --- |
| `id` | yes | Namespaced by the record keeper (3.3). Stable |
| `type` | yes | 4.2 |
| `subtype` | no | e.g. `pipes`, `kitchen`, `bathroom`, `roof`, `chimney_sweep` |
| `date` or `year` | one of them | ISO 8601 date, or year when only the year is known |
| `status` | for work | `done`, `in_progress`, `planned` |
| `attested_by` | yes | 3.9 |
| `reliability` | yes | 3.9 |
| `source_code` | no | Register or standard code with its scheme |
| `refs` | no | IDs of earlier events this one builds on, also at other record keepers |
| `fulfils` | no | ID of the planned event this one completes |
| `step` | no | Step number in a plan (for example a renovation passport) |
| `stage` | no | Named stage in a chain (for example `notified`, `decided`, `accepted`) |
| `documents` | no | Metadata only: kind, year, hash, whether shareable. Content is fetched separately, if the link allows it |
| `description` | no | Short free text, with personal data removed (section 6) |

### 4.2 Event types [v0.1]

| Type | Meaning |
| --- | --- |
| `renovation` | Renovation work, done or planned |
| `maintenance` | Service or maintenance by a professional |
| `inspection` | Inspection, survey or supervision visit. Subtypes include `renovation_passport` |
| `damage` | Damage and its repair |
| `ownership_change` | **Date only. Never the parties** |
| `document` | Document metadata (type, year, shareable). Subtypes include `energy_certificate` |
| `alteration_notice` | A notice of planned alterations, e.g. a shareholder to the housing company |
| `decision` | A decision on a notice, e.g. the housing company's conditions |
| `detached`, `attached` | A component removed from or added to an object (3.5) |
| `state_change` | The object's state changed (2.1) |
| `transferred` | The record moved to another record keeper (4.11) [v0.2] |

**Plans are events too.** A renovation passport is not a new structure. It is an `inspection` with subtype `renovation_passport`, followed by `renovation` events with `status: planned` and a `step` number. A completed step is a `renovation` with `status: done` and `fulfils` pointing to the planned step. Progress is derived: how many planned steps have been fulfilled.

**Chains cross record keepers.** Each step may be held by a different record keeper and reference the previous step with `refs`. For example, a shareholder's bathroom renovation:

1. An `alteration_notice` at the apartment's record keeper.
2. A `decision` with conditions at the building's record keeper.
3. An `inspection` by the supervisor before tiling.
4. A `renovation` with `status: done` at the apartment's record keeper, which `fulfils` the decision.
5. A final `decision` closing the chain.

The reader sees one path, and each step has its own record keeper and attester. Nothing is copied, and an open chain ("notified, not signed off") is itself information.

### 4.3 Public skeleton (optional) [v0.1]

A record keeper MAY serve base data from public registers for every object it covers.

`GET /orp/objects?scheme=FI:PRT&value=…` and `GET /orp/objects/{ref}/public`

```json
{
  "object_ref": { "record_keeper": "buildings.example", "ref": "B-0001" },
  "type": "building",
  "anchors": [ { "scheme": "FI:PRT", "value": "…" } ],
  "properties": { "building_year": 1962, "floor_area_m2": 4120 },
  "relations": [ { "type": "part_of", "object_ref": { "record_keeper": "buildings.example", "ref": "P-0001" } } ]
}
```

The skeleton MUST NOT reveal whether the object has owner or professional entries (3.8).

`anchors` carry only public identifiers of buildings and real property (3.2). A record keeper serves a skeleton only for object types whose identifiers are public, so an apartment, a vehicle or a device has no skeleton.

### 4.4 Linking: resolve [v0.1]

Linking connects a listing (the sale moment, from a listing source) to an object record (the object's memory, at a record keeper), with the owner's consent.

**Three methods, strongest first:**

| Method | How | Confidence |
| --- | --- | --- |
| `owner_confirmed` | The owner tells the record keeper which listing is theirs (by listing URL, or by source and ID). The record keeper creates the link | Highest. No matching needed |
| `id_match` | The linker sends object identifiers (3.2), and the record keeper finds the object | High |
| `hint_match` | The linker sends hints, and the record keeper finds the object only if every shared hint agrees and the result is unique | Medium. Never linked automatically when ambiguous |

`POST /orp/objects/resolve` (authenticated linker)

```json
{
  "listing": { "source": "broker.example", "id": "a82c110b", "source_url": "https://broker.example/listings/a82c110b", "state": "for_sale" },
  "object_ids": [ { "scheme": "FI:HC-SHARES", "value": "1234567-8:120-299" } ],
  "hints": { "housing_company_name": "Example Housing Ltd", "share_numbers": "120-299", "stairway": "A", "apartment": "20", "municipality": "Helsinki", "postal_code": "00900" },
  "via": null
}
```

When the object exists **and** the owner has allowed linking for this purpose:

```json
{
  "result": "linked",
  "link": {
    "link_id": "lnk_51b0",
    "object_ref": { "record_keeper": "keeper.example", "ref": "K-1005" },
    "method": "hint_match",
    "matched_on": ["housing_company_name", "share_numbers", "stairway", "apartment"],
    "fields": ["renovations", "maintenance", "documents_meta"],
    "purpose": "sale",
    "use_terms": "https://keeper.example/orp/terms",
    "expires_at": "2027-05-24T00:00:00+03:00"
  }
}
```

Every other case returns `{ "result": "no_link" }` (3.8). When the record keeper asks the owner to confirm a `hint_match` first, the result is `"pending_owner"`.

**Matching rules for `hint_match`:**

1. Every hint present on both sides must agree. Any conflict gives `no_link`.
2. For a housing company share, the housing company (name or ID) is required, plus two of share numbers, stairway and apartment number.
3. Exactly one candidate. Several candidates give `no_link`, because ambiguity is never resolved by guessing.
4. Names are normalised (case, legal form, punctuation) before comparison. Identifiers are not.

**`via`: linking through another record keeper.** A linker that already holds a link to the apartment MAY pass it as `via` when resolving the building at another record keeper. The building's record keeper checks the link with the apartment's record keeper (4.7) and does not simply trust it. A link made through `via` ends when the `via` link ends.

### 4.5 In the listing [v0.1]

```json
"object_ref": { "record_keeper": "keeper.example", "ref": "K-1005" },
"enrichment": [
  { "source": "keeper.example", "link_id": "lnk_51b0", "method": "owner_confirmed", "fields": ["renovations"] }
]
```

A record keeper's own `for_sale` listings carry `object_ref` too. Silent listings never do (3.6). An index uses `object_ref` as the key for merging duplicates.

### 4.6 Reading the record [v0.1]

`GET /orp/objects/{ref}/record?link_id=lnk_51b0` (authenticated linker)

The response holds only the fields the link allows:

```json
{
  "object_ref": { "record_keeper": "keeper.example", "ref": "K-1005" },
  "consent": { "purpose": "sale", "fields": ["renovations", "maintenance"], "expires_at": "2027-05-24T00:00:00+03:00" },
  "relations": [ { "type": "part_of", "object_ref": { "record_keeper": "buildings.example", "ref": "B-0001" } } ],
  "events": [
    { "id": "keeper.example:ev-12", "type": "renovation", "subtype": "kitchen", "year": 2023, "status": "done",
      "attested_by": { "role": "owner" }, "reliability": "owner_stated" },
    { "id": "keeper.example:ev-19", "type": "maintenance", "subtype": "chimney_sweep", "date": "2026-10-12",
      "attested_by": { "role": "professional", "business_id": { "scheme": "FI:YTUNNUS", "value": "1234567-8" } }, "reliability": "documented" }
  ],
  "updated_at": "2026-12-02T06:00:00+02:00"
}
```

Building-level events (for example the pipe renovation) are read from the building's record keeper by following the `part_of` reference.

After revocation or expiry, the record keeper returns `410 link_ended` to the linker that held the link.

### 4.7 Link status [v0.1]

`GET /orp/links/{link_id}` (authenticated: the linker that holds the link, or a registered record keeper)

```json
{ "link_id": "lnk_51b0", "status": "active", "listing": { "source": "broker.example", "id": "a82c110b" }, "object_ref": { "record_keeper": "keeper.example", "ref": "K-1005" } }
```

`status` is `active`, `revoked` or `expired`. An unknown or foreign `link_id` gets the same answer as a revoked link.

### 4.8 Rules for linkers [v0.1]

**The reference travels, the copy doesn't.** The linker is the reader. It reads through a valid link and may show the allowed fields only with the listing the link belongs to, naming the record keeper.

1. **Seller data is never overwritten.** Record events are added beside the listing's own fields, each with its provenance.
2. **Cache per link, not forever.** Cached record data is dropped when the link ends. A linker MAY cache the searchable fields the link allows (for example renovation type, status and year), so that search does not read every record at query time. The cache has an expiry and is cleared on revocation [open: 9, question 1].
3. **Revocation propagates.** When a record read returns `410`, the linker removes the enrichment within 15 minutes.
4. **No redistribution beyond the listing.** Agents and other recipients get the data to show with that listing, not a copy to keep or pass on. Anyone who wants the record for another use becomes a linker in their own right. Passing data to other systems needs the record keeper's `use_terms` to allow it.
5. **Usage is countable.** Every record read carries `link_id`.
6. **One fact, every keeper.** When several record keepers report the same fact, it is shown once with every keeper named.
7. **The keeper is named per event** in every output, not only in a user interface.

### 4.9 Read log [v0.1]

The record keeper logs every record read with `link_id`, linker and time, and every `via` check with the record keeper that asked. The owner can see where their data was read. How it is shown is the record keeper's product.

### 4.10 Writing events [v0.2]

Writers post events through the object's record keeper.

`POST /orp/objects/{ref}/events` (authenticated writer, with the owner's write consent for this purpose)

```json
{
  "type": "renovation",
  "subtype": "waterproofing",
  "date": "2021-05-12",
  "status": "done",
  "attested_by": { "role": "professional", "business_id": { "scheme": "FI:YTUNNUS", "value": "1234567-8" }, "qualification": "waterproofer" },
  "refs": ["buildings.example:ev-31"],
  "documents": [ { "kind": "inspection_report", "sha256": "9f2c…" } ]
}
```

```json
201 Created
{ "id": "keeper.example:ev-43", "prev": "keeper.example:ev-42", "hash": "…", "sig": "…" }
```

Rules:

1. **Append only.** Nothing is edited afterwards. A correction is a new event with `refs` to the one it corrects.
2. **A hash chain.** Each event carries the hash of the previous one (`prev`), so a missing entry is visible, including after a transfer to another record keeper.
3. **The record keeper sets `reliability` from the attester** (3.9), not from what the writer claims.
4. **No privileged write path.** A record keeper MAY build its own entry tools, but they MUST use the same API as outside systems. If something can only be done with the record keeper's own tool, it is lock-in.
5. **Writers appear by role and business ID, never as a person** (section 6).

`POST /orp/events/{id}/attestations` adds an attestation to an existing event, for example a supervisor signing off a contractor's work.

### 4.11 Transfer to the next owner [v0.2]

When the object is sold, the record moves to the new owner.

`POST /orp/objects/{ref}/transfer` (the record keeper, after confirming the ownership change)

```json
{ "effective": "2027-08-01", "basis": "registry_verified" }
```

```json
200 OK
{
  "event": { "type": "ownership_change", "date": "2027-08-01" },
  "components_transferred": [ { "record_keeper": "keeper.example", "ref": "K-1005-HP" } ],
  "previous_links": "revoked"
}
```

1. The record keeper confirms the ownership change from the official register, or from a confirmation by both parties, before it moves the record. `sold` is final only after this.
2. The history stays. The `ownership_change` event carries the date and never the parties.
3. The previous owner's entries remain as `owner_stated` and read as "stated by a previous owner".
4. Components related `with_parent` move along. `independent` levels do not.
5. Links and consents given by the previous owner end. The new owner gives their own.
6. After the transfer, the object returns to `not_for_sale`.

What the new owner inherits by default, for example consents that stay in force for the building, is [open] (9, question 5).

### 4.12 Export and change of record keeper [v0.2]

A record keeper is a service, not the owner of the record. The owner can move the record to another record keeper, as one moves a phone number or a domain name.

**Full export.** `GET /orp/objects/{ref}/export` returns everything in ORP form: the record and its events with references, attachments, attesters' signatures, active consents, the read log and relations.

**Transfer between keepers, without trusting anyone:**

1. The owner signs the transfer decision. For a housing company, the company signs. No one else can block it.
2. The old record keeper hands everything over within a set period. Handing over is a conformance requirement, not goodwill.
3. The new record keeper checks integrity against the hash chain (4.10). Attesters' signatures are their own, so they stay valid.
4. A resolver service updates which record keeper holds the object's record. Old references are redirected, so readers and writers continue without a new integration.
5. The move is recorded as a `transferred` event: from whom, to whom, when and on whose decision.
6. The old record keeper keeps no copy, apart from statutory obligations. The deletion is recorded.

The resolver does not break the no-oracle rule (3.8): every object with a public skeleton has a record keeper, so knowing the keeper says nothing about whether history exists.

## 5. Conformance minimum [v0.1]

Only the minimum for one's own role is required. Everything else is optional, and `actions` tells what each implementation can do. Extensions do not break older implementations. An older implementation simply does less.

| Role | Required | Optional |
| --- | --- | --- |
| Record keeper | Manifest. `resolve` (identifier or hints → `object_ref`). Record read by reference. Consent and its revocation. Link status. No oracle | Public skeleton. Receiving events from other roles [v0.2]. Transfer [v0.2]. Full export (required from v0.2) |
| Linker or index | Calling `resolve`, storing `link_id`, reading the record through the reference, the rules in 4.8. Passing `actions` on unchanged | Search, guidance, lead delivery (Listings) |
| Listing source | See [Listings](listings.md) 12: manifest, feed with `state` and `actions` (at least `open`) | `object_ref` on listings, enrichment |
| Writer [v0.2] | Writing through the record keeper's API, attesting by role and business ID | Attestations on others' events |

## 6. About objects, not people [v0.1]

A person is not an object.

1. ORP carries information about objects: what was done to them and what state they are in.
2. **Ownership is a relation between a person and an object, and it belongs to official registers**, as do pledges, restrictions and the parties to a sale. They do not travel in ORP, even if a record keeper holds them.
3. ORP is not a register and does not compete with one. At most it says that a fact was attested by a register.
4. There are no personal identifiers and no profiles of people in ORP. Owners and buyers are not tracked from one object to another.
5. **People write to records, but ORP carries the writer's role, not their identity.** An owner's entry travels as `attested_by: { "role": "owner" }`. A professional's entry carries the company's name and business ID, not the employee's name.
6. Personal data in free text, images and document metadata is removed before sharing. The record keeper is responsible for this.
7. A person's data moves only when the person gives it for one purpose, for example a buyer's contact details for a contact request (Listings).
8. The record keeper is the controller for the data it shares. A linker processes it only on the link's terms.

## 7. Principles

1. **Data belongs to the object.** Who fills it in changes. The record stays. This applies to the record keeper too: the owner can move the record (4.12).
2. **The reference travels, the copy doesn't.** Readers fetch from the record keeper, so revocation works immediately, use is countable and data doesn't leak.
3. **One source of truth per kind of data.** State and listing terms come from the source, history and evidence from the record keeper, and derived values from whoever computed them, marked `derived`.
4. **Provenance isn't laundered in transit.**
5. **Consent is given at the source.** Revocation takes effect immediately.
6. **No oracle.**
7. **The object says what can be done.** Actions depend on state and travel with it.
8. **The protocol is the interface, not the product.** Only what passes between services is specified. Test: does a different implementer need this for services to understand each other? If not, it belongs to a product.
9. **Open.** Anyone can implement it without asking anyone.
10. **About objects, not people.**

## 8. Versioning and governance (proposed)

- The specification is public and openly licensed (proposed CC BY 4.0 for the spec, Apache-2.0 for reference code).
- The aim is several maintainers from the start, with different leads per module. The Core is decided jointly.
- **The version stays at 0.x until each module has at least two independent implementations.** Reference implementations by the protocol's authors do not count as independent.
- **As adoption grows, governance moves to a neutral body**, for example a foundation or an association.
- **Governance confirms. It does not control.** It holds the specification and its versions, conformance tests (export and transfer included), a register of tested implementations, and the resolver service (4.12). It does not see record contents, decide on transfers or store data. Its only power is to state whether an implementation meets the protocol. A record keeper that does not hand over a record on the owner's decision loses its conformance.
- Changes to the Core go through a public proposal process.

## 9. Open questions

1. **Search and "the reference travels".** Can a linker cache the searchable fields a link allows (renovation type, status, year), with an expiry and deletion on revocation, while the full record is always read through the reference? Proposed: yes (4.8 rule 2).
2. **Identifying objects without a reliable identifier.** Share numbers can be renumbered, and used goods often lack a serial number. Is `FI:PHT` stable enough to replace `FI:HC-SHARES` where available? Without an identifier, an object can be for sale but has no record until the owner confirms it.
3. **Signed links.** Should a link (and `via`) be a signed token, so that a linker can prove consent to a third party without a call to the record keeper? This saves calls, but revocation would then depend on the token's lifetime.
4. **Conflicting states.** If two sellers list the same object, or the owner says "not for sale" while a listing is open: proposed that an owner-confirmed state wins. Without one, each source answers only for its own listing, the conflict is shown as `conflict`, and no index picks a winner.
5. **Inheritance on transfer.** What does a new owner inherit by default (4.11)?
6. **The `no_link` timing requirement.** How is "same timing class" implemented and tested in practice?
7. **Scope of v0.1.** Proposed: Core, record read, `for_sale` listings and `silent` listings with the owner's permission (`contact_seller` only), with `actions` required. Writing, transfer, full export, keeper change, `quote_request` and `wanted` in v0.2.
8. **References across a keeper change.** A keeper-independent permanent ID, or redirection through the resolver? Who runs the resolver before a neutral body exists, how long is the handover period, and how long does the old keeper redirect?
9. **Mapping language.** A source's own structure converted to ORP by declarative rules (path, constant, join, lookup table, type conversion, date, regular expression and filtering with `where`; no loops or conditionals), versioned and testable, so that a source is not locked to one converter. Personal data removal and extraction from free text stay outside the rules, and their output is always `derived`. Proposed for v0.2.
10. **Privacy in small areas.** Re-identification risk of silent listings in small municipalities (make, model, year and mileage, or building, floor and size). How coarse must location and properties be?

---

## Appendix A. Example: one apartment, two record keepers

The building record keeper holds the building and its professional entries. The apartment record keeper holds the owner's entries. The listing source publishes the sale.

```
Property      FI:KIINTEISTOTUNNUS   buildings.example  P-0001
 └─ Building  FI:PRT                buildings.example  B-0001
     └─ Apartment  FI:PHT           keeper.example     K-1005
          ▲ entitles
         Shares    FI:HC-SHARES     keeper.example     K-1005-S  ← for_sale at broker.example
```

1. The owner tells `keeper.example` that the listing `broker.example/a82c110b` is theirs, and allows the sale fields. The link is `owner_confirmed`.
2. The broker system (as linker) reads the apartment record through `lnk_51b0`: kitchen 2023 (`owner_stated`) and chimney sweep 2026 (`documented`, professional).
3. It resolves the building at `buildings.example` with `via: lnk_51b0`. The building keeper checks the link at `keeper.example` and links the sale-relevant fields.
4. It reads the building record: pipe renovation 2019 (`documented`, property manager) and roof planned 2028 (`planned`).
5. The listing shows both records beside the seller's own text, with each keeper named and each fact's reliability.
6. The owner withdraws the listing. Both reads return `410`, and the enrichment disappears within 15 minutes.
7. After the sale, `keeper.example` confirms the ownership change and transfers the apartment record to the new owner. The building record stays with the housing company.

All names and values in this document are fictional.
