# Object Record Protocol: Manifesto

**Status:** first written 25 November 2026 and extended 27 November 2026; translated from Finnish and published with the v0.1 draft on 21 December 2026. This document explains why ORP exists and the ideas it rests on. The specification itself is normative: [Core and Records](../spec/core.md), [Listings](../spec/listings.md), [Businesses](../spec/businesses.md) and the [bindings](../spec/listings.md#11-bindings-v01-non-normative). Where this document and the specification differ, the specification applies.

**Licence:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

> **Object Record Protocol.** Every object has a record and a state. The record is its memory: what happened, attested by whom. The state is what is happening now: not for sale, quietly considered, for sale, sold. Listings are states. Records outlive them.

## The idea

**Information belongs to the object.** A home, a car or a machine has a long life, and its information comes from many places: registers, service shops, property managers, contractors and the owner. Each keeps its own piece of the history, and when one of them changes, its piece leaves with it.

**The problem is not only at sale. It runs through the whole time of ownership:**

- When the property manager, the service company or the repair shop changes, the history stays with the previous one or is lost.
- Renovation documents sit in someone's email, and the next contractor starts by guessing.
- In an insurance claim, a warranty case or a loan application, the evidence is collected by hand.
- A sale is one handover among others. Yet every sale starts from scratch, and re-listing an object resets its history.
- Every system is wired to every other system separately.

**The model turns around:** systems do not own the object's information; they write to it. Property management, maintenance and contracting systems, the owner's app and professionals' tools are writers and readers of the record, with the owner's consent. When a system changes, the record stays with the object, and the next one continues where the last one stopped.

The Object Record Protocol is a common language for the information and states of objects. It defines how services talk to each other. Each service builds its own user interface, apps and agent connections.

## The model: object, record and state

1. **Object:** a permanent identity, for example a housing company share, a property, a vehicle or a serial-numbered device.
2. **Record:** the object's memory, that is, events and evidence. The record grows over the object's whole life, while the people and systems that fill it change.
3. **State:** what is happening to the object now. A state always belongs to the object.

| State | Meaning | Set by |
| --- | --- | --- |
| `not_for_sale` | The default | Owner |
| `silent` | The owner is considering a sale. Visible in search only with the owner's explicit permission, and without the owner's identity | Owner, through the record keeper |
| `for_sale` | For sale, with the terms in the listing | Seller or broker |
| `reserved` | A deal is agreed but not completed | Seller |
| `sold` | Sold; the record moves to the new owner | Seller, confirmed by the record keeper |

Other states fit the same model later, for example `for_rent`.

**A listing is the content of the `for_sale` state:** price, terms, seller and source. When the state ends, the listing ends, but the object and its record remain.

**What follows from this:**

- **Re-listing resets nothing.** Time on the market, price history and earlier sales belong to the object.
- **Duplicates disappear naturally.** The same object in different channels is one object whose state changed.
- **A state change is an event in the record.** Sales (their dates, not the parties) stay in the object's history.
- **The silent state is protected like the record:** it is not visible without permission.
- **A catalogue product (SKU) has only a state, no record.** For example "available, on offer".
- **Not every object has a state.** An apartment building is never sold, but it has a record. It is the mirror image of the catalogue product.

## For developers: object, state and methods

| Object-oriented programming | ORP |
| --- | --- |
| Object (identity) | The object: for example `VIN`, `FI:HC-SHARES`, SGTIN |
| Attributes | The object's properties: size, model year, equipment |
| Composition and references | Relations between objects (`relations`): part, whole, entitlement |
| History and log | The record: events and evidence |
| State | `not_for_sale`, `silent`, `for_sale`, `reserved`, `sold` |
| Methods | Actions: `ask`, `book`, `quote_request`, `make_offer`, `wanted`, `transfer` |

**The state pattern: the actions available depend on the state.**

| State | Allowed actions | Note |
| --- | --- | --- |
| `not_for_sale` | `wanted`, only through the record keeper to owners who allow it | The object does not appear in search |
| `silent` | `contact_seller` through the record keeper; the owner decides whether to answer. Later (v0.2) `wanted` | The owner stays anonymous; the seller is not revealed and there is no direct contact. No `object_ref` |
| `for_sale` | `open` (always) and what the source declares: `contact_seller`, `ask`, `book`, `quote_request`, `make_offer`, `checkout` | The listing is the content of this state |
| `reserved` | `open`, `ask` | No new bookings or offers |
| `sold` | `transfer` | The record moves to the new owner; the object returns to `not_for_sale` |

For a catalogue product the actions are typically `ask` and `quote_request`, or checkout when the price is public.

**The object itself says what can be done with it.**

- The object's `actions` field lists the actions allowed right now.
- The manifest says which endpoints they are called at.
- An agent does not guess; it asks the object.
- An action that is not allowed returns the error `action_not_allowed_in_state`.
- `actions` says what can be done to the object. An index's own tools (search, listing lookup, saved searches) are not actions of the object.
- When an index converts a feed on a source's behalf, the conversion sets the actions according to what the source actually supports. That is the source's declaration, made in the conversion.

## The v0.1 minimum: what a developer has to build

Only the minimum for one's own role is required. Everything else is optional, and the `actions` field tells what each implementation can do. Extensions do not break older implementations; an older implementation simply does less.

| Role | Required | Optional |
| --- | --- | --- |
| Listing source | A manifest at `/.well-known/orp.json`. A feed in which every object has an identifier, a `state`, the core listing fields, provenance and **`actions`, at least `open`** (a link to the source's page). `contact_seller` is recommended | `book`, `quote_request`, `make_offer`. Sale events in the record |
| Record keeper | `resolve` (identifier → `object_ref`), reading the record by reference, consent and its revocation, no oracle | Receiving events from other roles, transfer of the record, full export (required from v0.2, see Portability) |
| Linker or index | Calling `resolve`, storing the `link_id`, reading the record through the reference. The object's `actions` are passed on unchanged: an index may carry out an action on the source's behalf but never adds one. An action that does not fit the state is dropped and reported as an error | Search, `guide`, lead delivery, `wanted` |

**Why `actions` is required:**

- ORP's promise is acting, not only reading.
- A missing field would be ambiguous: an agent could not tell whether it means "nothing" or "not stated". An empty list is a clear answer: the object can only be read.

**Why the threshold stays low:**

- `open` and `contact_seller` are possible for almost every source. Contact can go to email (`fallback_email`) or to the source's own lead interface.
- A source does not need to build endpoints itself: when its feed is in an index, the index can carry out the actions on the source's behalf.
- In v0.1 the states are `for_sale` and `silent`, and the silent state has only one action, so there are few rules.

For a source, the minimum is in practice one JSON file and one feed. If an export to a portal already exists, the work is mostly naming fields and adding the state.

## Structure: a core and modules

| Part | Contents |
| --- | --- |
| **Core** | Object identifiers (`FI:HC-SHARES`, `FI:KIINTEISTOTUNNUS`, `FI:PRT`, `FI:PHT`, `VIN`, `HIN`, SGTIN), relations between objects (`relations`), business identifiers, provenance and reliability (`documented`, `owner_stated`, `derived`, `unknown`), states and their actions, consent and its revocation, service-to-service authentication, the manifest (`/.well-known/orp.json`), linking (`object_ref`, resolve, no oracle) |
| **Records** | The object's record: events (renovation, maintenance, inspection, damage, ownership change, detaching and attaching a part, document metadata), planned events (`status: planned`, `fulfils`), references between events, also across record keepers (`refs`), evidence (`attested_by`), transfer of the record to a new owner, export and transfer to another record keeper, correspondence with registers |
| **Listings** | The content of the for-sale state: listing fields and profiles (vehicle, boat, real estate, product), feeds and synchronisation, the source's interface, leads, the search envelope (`guide`, `display`), quote requests, wanted requests (`wanted`) |
| **Businesses** | Who stands behind an entry or a listing: business profiles, credentials, and how far each claim was checked |

Vocabulary specific to a trade (for example renovation types and register codes for real estate, or an energy class with its scheme) is defined once, and every module uses the same.

**Outside the protocol** is everything that is each implementer's own business: ranking and price estimates, pricing and terms, hosting, and every consumer interface.

## Roles

| Role | Examples | Implements |
| --- | --- | --- |
| Record keeper | An owner's service, a property management or maintenance system | Core + Records (server side): resolve, reading the record, consent |
| Listing source | A broker system, a car dealer's inventory system, a web shop | Core + Listings (source side): feed and manifest, receiving leads, optionally quote requests |
| Linker | A broker system, an index, a portal | Core linking + Records (reader side) |
| Index | Any aggregating search service | Core + Listings (index side): search, `guide`, lead delivery, `wanted`; also a linker |
| Agent or app | General AI assistants, an owner's app, one's own agent | Uses the interfaces (for example through MCP); does not implement the protocol itself |

One organisation may hold several roles. The same object may also have several record keepers, for example the owner's service and a service that keeps professionals' entries.

**The protocol forces no one through a middleman.** A listing source can enrich its listings directly from a record keeper. An aggregating index adds value in another way: an agent finds objects from every source in one place, with common fields, and can act on them. An open protocol brings everyone in; a forced middleman would make participants hesitate.

## Principles

1. **Information belongs to the object.** Who fills it in changes; the record stays with the object.
   - This applies to the record keeper too. The record does not belong to the keeper: the owner can move it, in full, to another keeper (see Portability).
2. **The reference travels, the copy doesn't.** The record is read by a linker that holds a valid link, and it may show the fields the link allows only with the listing the link belongs to, with the record keeper named. No copy is kept beyond the link or passed on for other use. An agent gets the data to show, not to keep; anyone who wants the record for another use becomes a linker in their own right. That is why revocation works at once, use can be counted and data does not leak.
3. **One source of truth per kind of data.**
   - The state and the listing's terms come from the source.
   - History and evidence come from the record keeper.
   - Derived data comes from whoever computed it, and it is marked as derived.
   - **A seller can always describe the object in the listing in their own name,** for example "pipes renovated in 2019". That is listing data, not a record read, and it needs no permission from the record keeper. The reliability and the attester say what it rests on (for example the housing company manager's certificate). Events from a linked record are shown beside the listing's own data, never over it.
4. **Provenance is not laundered in transit.** Information from a register is `documented`, and its `attested_by` stays with it however many services it passes through.
   - Reliability comes from the attester, not from the tool the entry was made with. A supervisor's sign-off is `documented` whether it was made with the record keeper's own app or in the supervisor's own system.
5. **Consent is given at the source.**
   - The owner decides about sharing the record in the record keeper's service, and chooses the fields and the readers.
   - **Consent is given by the owner of the level the information concerns.** In an apartment building, the housing company decides about the building's record and the shareholder about the apartment's and the shares' record. In a detached house, the same owner decides both.
   - **Permission is given for a phase of the object's life, not for the whole record at once.** The owner decides who reads, which fields and in which phase: planning and construction, use and maintenance, renovation, sale, demolition. Permission is time-limited and ends when the phase ends. For example, a renovation passport's author reads the baseline data for the duration of the work, and a broker reads the sale-related data for the duration of the sale.
   - A buyer decides about sharing their contact details in their own agent.
   - Revocation takes effect at once.
6. **No oracle.** The interface does not reveal, without permission, that an object or an owner exists. Every negative case gets the same answer.
   - **The rule covers the record, not public base data.** If a record keeper holds a base record built from public sources for every building, its existence says nothing about anyone. What is never revealed without permission is whether the object has entries by its owner or by professionals.
7. **The object says what can be done with it.** The actions depend on the state, and they are published with the object.
8. **Services speak the protocol; people use their own apps. The protocol describes the interface, not the product.**
   - The protocol defines only what passes between services.
   - Tools, guided flows, user interfaces and other product ideas belong to each implementer and are not described in the protocol.
   - The test: does another, different implementer need this for the services to understand each other? If not, it belongs to the product.
   - **No privileged write path.** A record keeper may build its own entry tools, but they must use the same interface as outside systems. If something can only be done with the keeper's own tool, it is lock-in.
9. **Open.** Anyone can implement the protocol without asking anyone's permission.
10. **About objects, not people. A person is not an object.**
    - The protocol carries information about the object: what has been done to it and what state it is in.
    - Ownership is a relation between a person and an object, and it belongs to official registers, as do pledges and the other parties.
    - The protocol has no personal identifiers and no profiles of people. Owners and buyers are not tracked from one object to another.
    - A person's data moves only when the person gives it for a single purpose, for example a buyer's contact details for a contact request.
    - **People write to the record, but the protocol carries the writer's role, not their identity.** An owner's entry travels as `attested_by: { role: "owner" }` with the reliability `owner_stated`. The entry stays with the object when the owner changes, and becomes "stated by a previous owner". Who the owner was is known only to the record keeper, which manages that relationship in its own service.
    - A professional's entry carries the company's name and business identifier, not the employee's name. A housing company is a legal person, and its entries travel by role and business ID.
    - Personal data is removed from free text, images and document metadata before sharing. The record keeper is responsible for this.

## Information flows across: many routes, one result

1. **The source enriches.** The source links the object to its record and publishes the listing with the reference. The index reads the record through the reference.
2. **The index enriches.** The source publishes only the listing, and the index links it to the record.
3. **The owner brings the object.** The silent state comes through the record keeper. When the owner moves to a public sale and confirms the link (`owner_confirmed`), the object's state changes. It is one object, not two.

**Contacts and the logging of use follow the role, not the route:**

- A contact in the `for_sale` state goes to the seller.
- A contact in the `silent` state goes to the record keeper, which asks the owner.
- Every record read is logged with its `link_id`, so the record keeper sees all use, whoever reads.

**The same path can run through several record keepers.** An event can refer to another keeper's event (`refs`), and event identifiers are in the keeper's namespace (for example `owner-keeper.example:ev-1`, `building-keeper.example:ev-5`). For example, a shareholder's notice of a bathroom renovation is recorded at the apartment's keeper, and the housing company's conditions, supervision and sign-off at the building's keeper. The reader sees one path in which every step has its own keeper and attester. Nothing is copied.

Any compensation is a matter between the parties, not for the protocol.

## Portability: the keeper can change, the record stays

A record keeper is a service, not the owner of the record. The owner can change keepers the way one changes a telephone operator or a domain name registrar.

**Full export.** On request, the keeper hands over everything in ORP form: the record and its events with their references, attachments, the attesters' signatures, valid permissions, the read log and the relations between objects.

**Transfer within the protocol, without anyone having to trust anyone:**

1. The owner signs the transfer decision. In a housing company, the company signs. This is the only decision, and no one else can block it.
2. The old keeper hands over everything within a set period. Handing over is a condition of conformance, not a favour.
3. The new keeper checks integrity. Events are in a hash chain, so a missing entry shows. The attesters' signatures are the attesters' own, so they stay valid in the new place.
4. A resolver service updates which keeper now holds the object's record. Old references are redirected to the new place, so readers and writers continue without a new integration.
5. The transfer is recorded as an event in the record: from whom, to whom, when and on whose decision.
6. The old keeper keeps no copy, except for statutory obligations. The deletion is recorded.

The resolver does not break the no-oracle rule: every object that has a public base record has a keeper, so seeing the keeper does not reveal whether any history exists.

## Openness and governance

- **The specification is public and openly licensed:** the specification under CC BY 4.0, reference code under Apache-2.0.
- **There are several maintainers from the start,** and modules can have different leads. The core is decided together.
- **The version stays at 0.x** until each module has at least two independent implementations.
- **As the protocol spreads, governance moves to a neutral body,** for example a foundation or an association.
- **Governance confirms; it does not control.** Governance holds:
  - the specification and its versions
  - conformance tests, including the export and transfer test
  - a register of tested implementations, for example of record keepers
  - the resolver service that tells an object's current record keeper

  Governance does not see the contents of records, does not decide on transfers and does not store data. Its only power is to state whether an implementation meets the protocol. A keeper that does not hand over a record on the owner's decision loses its conformance. This way an authority or the EU can act as the confirming party without having to build or own a single log.

## Questions this document raised

The open questions first written down here are now part of the specification, each with a proposal: search and "the reference travels", identifying objects without a reliable identifier, conflicting states, the scope of v0.1, privacy and official registers, neutrality in practice, extensions and vocabulary growth, the mapping language, relations between objects, and the details of changing record keeper. See the open questions in [Core](../spec/core.md#9-open-questions), [Listings](../spec/listings.md#13-open-questions) and [Businesses](../spec/businesses.md#12-open-questions).
