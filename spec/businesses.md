# Object Record Protocol: Businesses v0.1

**Status:** draft v0.1, published for public review on 20 December 2026 (last content change 9 December 2026). Sections marked [v0.1] are being tested in implementations. Nothing is final before 1.0. Comments and proposals: [GitHub issues](https://github.com/objectrecordprotocol/orp/issues).

**Licence:** specification [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), reference code [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0).

**v0.1 is a verified business listing, nothing more** (section 11): who the business is (business ID, name, status from the register, each with how it was checked), where it is and how to reach it, found by business ID. Credentials, domain verification and registrations are optional in v0.1. Sector requirements, history, point-in-time checks and portability come later (section 13). They are written down so that v0.1 does not close them off.

**Builds on:** [ORP Core and Records v0.1](core.md) and [ORP Listings v0.1](listings.md). Core concepts (business identifiers, provenance, attestation, events, hash chain, export, errors) are defined there and only referenced here.

> A business's claims about itself are listing data. Its permits, registrations and qualifications are facts with an issuer. Businesses gives every business one profile that says which is which, so that anyone who reads its listings, sends it a request or accepts its entries in a record can check what stands behind them.

Each section is marked:

- **[v0.1]**: proposed for v0.1. Implementations are being tested against it.
- **[v0.1 optional]**: part of v0.1, but not required for conformance (section 11).
- **[v0.2]**, **[v0.3]**: written down so that v0.1 does not close it off. Not yet required. Section 13 lists what each version adds.
- **[open]**: not settled. See section 12.

The key words MUST, MUST NOT, SHOULD and MAY are used as in RFC 2119.

---

## 1. Why

Records says that reliability comes from the attester, not from the tool (Core 3.9 rule 2). A waterproofer's entry is `documented` because a professional with a document stands behind it. But Core identifies that professional only by business ID and a free-text `qualification`. Nothing says who confirmed the qualification, whether it was valid on the day of the work, or whether the business still exists.

The same gap appears everywhere a business acts:

- A buyer's agent cannot tell a licensed asbestos removal contractor from one that only says so.
- A quote request or a wanted request goes to any business that answers, with no way to require a permit.
- A record keeper accepting a contractor's entry has to check the contractor by hand, or not at all.
- Every platform verifies the same business again, separately, and keeps the result to itself.

**Businesses defines one profile per business, held by a business keeper.** It states the business's identity, its verified domains and registrations, and its credentials, each with an issuer, a validity period and the level at which it was checked. Its history is a record, so anyone can ask what was valid on a given day.

**A business is a party, not an object** (Core 2.1). It writes and attests records and sells objects; it is not itself the subject of an object record. Businesses therefore reuses the mechanics of Records (events, append only, hash chain, keepers, portability) for the business's own history, while its public facts are not covered by the no-oracle rule (9.2).

Businesses specifies only what passes between services. How a keeper verifies, what it charges and how it shows a profile to people belong to the keeper.

## 2. Roles [v0.1]

| Role | Examples | Implements |
| --- | --- | --- |
| **Business** | A contractor, a dealer, a broker, a web shop, a service company | Nothing by itself. Asks a business keeper to hold its profile and proves control of its domains |
| **Business keeper** | An industry association, a quality register, a trade platform | Holds profiles, verifies claims at the levels in section 5, serves profiles and point-in-time credential checks, keeps the business record |
| **Issuer** | A trade register, a tax register, a licensing authority, an insurer, a training body | Issues the permit or registration. Takes no part in the protocol unless it publishes or signs credentials itself [v0.2] |
| **Reader** | Record keepers, indexes, listing sources, buyers' agents, buyers | Reads profiles and checks credentials |

One organisation may hold several roles. A record keeper may also be a business keeper.

**A business keeper is a service, not the owner of the profile.** The business can move its profile to another keeper in one step (section 9), and readers find the current keeper through the business's own manifest.

## 3. The business profile [v0.1]

### 3.1 Profile

`GET /orp/businesses/{ref}`

```json
{
  "business_ref": { "business_keeper": "keeper.example", "ref": "B-0412" },
  "business_ids": [
    { "scheme": "FI:YTUNNUS", "value": "1234567-8", "verification": { "method": "register_check", "checked_at": "2026-12-09T06:00:00+02:00" } }
  ],
  "name": "Example Demolition Ltd",
  "legal_form": "limited_company",
  "status": "active",
  "verification": {
    "name": { "method": "register_check", "via": "open_data", "checked_at": "2026-12-09T06:00:00+02:00" },
    "status": { "method": "register_check", "via": "open_data", "checked_at": "2026-12-09T06:00:00+02:00" }
  },
  "domicile": { "country": "FI", "municipality": "Tampere", "lau": "837" },
  "industry": [ { "scheme": "EU:NACE-2.1", "code": "43.11" } ],
  "domains": [
    { "domain": "example-demolition.fi", "verification": { "method": "dns_txt", "checked_at": "2026-12-09T06:00:00+02:00" } }
  ],
  "registrations": [ { "...": "3.3" } ],
  "credentials": [ { "...": "section 4" } ],
  "service_area": { "regions": ["FI-11", "FI-06"] },
  "contact": { "email": "office@example-demolition.fi", "phone": "+358 00 000 0000", "url": "https://example-demolition.fi" },
  "orp_manifest": "https://example-demolition.fi/.well-known/orp.json",
  "updated_at": "2026-12-09T06:00:00+02:00"
}
```

| Field | Required | Notes |
| --- | --- | --- |
| `business_ref` | yes | The keeper's reference (as `object_ref` in Core 3.3). Pseudonymous refs are not needed: businesses are public |
| `business_ids` | yes | At least one identifier (Core 3.4), each with its `verification` |
| `name` | yes | As in the register. Trade names in `trade_names` |
| `legal_form` | no | `limited_company`, `sole_trader`, `partnership`, `cooperative`, `association`, `other` |
| `status` | yes | `active`, `in_liquidation`, `bankrupt`, `dissolved`, `unknown`, from the register |
| `verification` | yes | How `name` and `status` were checked: `verification.name` and `verification.status`, each in the form of section 5. Values that carry their own `verification` (business IDs, domains, registrations, credentials) do not repeat it here. When the register check fails, `status` is `unknown` and `verification.status` keeps the last successful `checked_at` |
| `domicile` | no | Country and municipality. Never a home address (section 10) |
| `industry` | no | Code with its scheme, e.g. NACE or a national version of it |
| `domains` | no | Domains the business has proved it controls (3.2) |
| `registrations` | no | Tax and employer registrations (3.3) |
| `credentials` | no | Permits, qualifications and insurance (section 4) |
| `service_area` | no | Regions or municipalities served. Detailed service offers belong to Listings |
| `contact` | no | The business's own contact channels. Never an employee's personal details |
| `orp_manifest` | no | The business's Listings manifest, when it publishes one |

### 3.2 Domain verification [v0.1 optional]

A business proves control of a domain by a DNS TXT record:

```
_orp.example-demolition.fi  TXT  "orp-business=keeper.example:B-0412"
```

Rules:

1. A keeper MUST NOT list a domain as verified without checking the record. It re-checks at least every 30 days and removes the domain when the record is gone.
2. **The link runs both ways.** The business's manifest (`/.well-known/orp.json`, Listings 3.1) names its profile:

   ```json
   "publisher": { "name": "Example Demolition Ltd", "business_id": { "scheme": "FI:YTUNNUS", "value": "1234567-8" }, "business_profile": "https://keeper.example/orp/businesses/B-0412" }
   ```

   A reader trusts the pair only when both point to each other.
3. A verified domain lets a reader trust that a listing, a feed or an action endpoint on that domain belongs to this business.

### 3.3 Registrations [v0.1 optional]

Registrations are register facts about the business itself, such as tax and employer registrations.

```json
"registrations": [
  { "type": "prepayment_register", "status": "registered", "since": "2015-03-01",
    "attested_by": { "role": "register", "scheme": "FI:YTJ" },
    "verification": { "method": "register_check", "checked_at": "2026-12-09T06:00:00+02:00" } },
  { "type": "vat_register", "status": "registered", "since": "2015-03-01",
    "attested_by": { "role": "register", "scheme": "FI:YTJ" },
    "verification": { "method": "register_check", "checked_at": "2026-12-09T06:00:00+02:00" } }
]
```

Core vocabulary: `prepayment_register`, `vat_register`, `employer_register`, `trade_register`. Other types use a namespace (Core 3.12).

## 4. Credentials [v0.1 optional]

A credential is a permit, licence, registration in a professional register, certificate or insurance that the business holds.

```json
{
  "id": "keeper.example:cr-77",
  "type": "asbestos_removal_permit",
  "issuer": { "name": "[issuing authority]", "scheme": "FI:[AUTHORITY]" },
  "number": "[permit number]",
  "scope": "Asbestos removal work",
  "valid_from": "2024-03-01",
  "valid_until": "2029-02-28",
  "status": "active",
  "reliability": "documented",
  "attested_by": { "role": "register", "scheme": "FI:[REGISTER]" },
  "verification": { "method": "register_check", "checked_at": "2026-12-09T06:00:00+02:00", "by": "keeper.example" },
  "documents": [ { "kind": "permit_decision", "sha256": "9f2c…", "shareable": false } ]
}
```

| Field | Required | Notes |
| --- | --- | --- |
| `id` | yes | Namespaced by the keeper. Stable across renewals of the same credential |
| `type` | yes | Section 4.2 |
| `issuer` | yes for `documented` | Who issued it, with a scheme where one exists |
| `number` | no | The issuer's identifier for the credential |
| `scope` | no | What it covers, in the issuer's words |
| `valid_from`, `valid_until` | `valid_until` if the credential expires | ISO 8601 dates |
| `status` | yes | `active`, `expired`, `suspended`, `revoked`, `unknown` |
| `reliability` | yes | Section 5 |
| `attested_by` | yes for register-checked | Core 3.9 |
| `verification` | yes | Section 5 |
| `documents` | no | Metadata and hash only. Content is shared only with the business's consent |

### 4.1 Status follows dates and checks

1. A keeper MUST set `status: expired` when `valid_until` has passed, without waiting for anyone to report it.
2. A keeper SHOULD re-check register-verified credentials at least every 30 days. A credential whose check fails is shown as `unknown` with the last successful `checked_at`, never as `active`.
3. `suspended` and `revoked` come only from the issuer or its register.

### 4.2 Credential types

The core vocabulary is small. A type joins it when two independent keepers use it (Core 3.12).

| Type | Meaning |
| --- | --- |
| `asbestos_removal_permit` | Permit to carry out asbestos removal work |
| `electrical_contractor` | Entry in a register of electrical contractors |
| `liability_insurance` | Business liability insurance, with insurer and sum insured |
| `quality_certificate` | A management system certificate, e.g. ISO 9001 or ISO 14001, with the certification body |
| `industry_membership` | Membership of an industry association, attested by the association |
| `staff_qualification` | Qualifications held by staff, at business level only (4.3) |

National and trade-specific types use a namespace, for example `fi.hot_work_card` or `com.example.drone_survey`.

### 4.3 Qualifications held by people [v0.3]

Some qualifications belong to a person, not to the business: a hot work card, a waterproofing certificate, a specialist's licence. ORP is about objects, not people (Core section 6):

1. **A profile never carries the names or identifiers of employees.**
2. A business MAY state that it employs holders of a qualification: `{ "type": "staff_qualification", "qualification": "fi.hot_work_card", "holders": 4 }`. The business attests this. It is `self_stated` unless the keeper has reviewed the certificates, in which case it is `documented` with `verification.method: "document_review"`.
3. When a specific person's qualification matters for a record entry (for example a supervisor's sign-off), it travels in the entry as a role and a qualification (Core 3.9), never as a name.

## 5. Reliability and verification levels [v0.1]

Every claim in a profile carries how far it was checked. Three levels, strongest last:

| Level | `reliability` | `verification.method` | Meaning |
| --- | --- | --- | --- |
| **Self-stated** | `self_stated` | `none` | The business says it. Nothing was checked |
| **Document** | `documented` | `document_review` | The keeper has seen a document from the issuer (a permit decision, an insurance certificate) and recorded its issuer, number, dates and hash |
| **Register** | `documented` | `register_check` | The keeper checked the issuer's register on `checked_at`, and the register confirmed it |
| **Issuer-signed** [v0.2] | `documented` | `issuer_signed` | The issuer signed the credential itself, so any reader can verify it without the keeper |

`register_check` says which source confirmed the claim, not how it was queried. `verification.via` tells a reader whether the check was automated (`api`, `open_data`) or a person looked it up in the issuer's public service (`manual`). Both count as a register check.

Rules:

1. **`self_stated` is new in Businesses.** It means "stated by the subject about itself". A reader that does not know the value treats it as `owner_stated` (Core 3.9).
2. **The keeper sets the level from what it checked,** not from what the business claims (as Core 4.10 rule 3).
3. **`verification.by` names the keeper that checked.** Whether a reader accepts that keeper's checks is the reader's decision, through trust lists [open] (12, question 8).
4. **Levels are never inflated in transit.** A `self_stated` credential shown by an index stays `self_stated`.
5. **A reader MUST show the level** when it presents a credential to a person or an agent. "Permit stated, not checked" and "permit confirmed in the register on 9 December" are different answers.

## 6. The business record [v0.3]

A business has a history: credentials granted, renewed and ended, registrations changed, domains verified. It is kept as a record, with the same rules as Records (Core 4.1, 4.10): append only, hash-chained, attested.

`GET /orp/businesses/{ref}/events`

```json
{
  "business_ref": { "business_keeper": "keeper.example", "ref": "B-0412" },
  "events": [
    { "id": "keeper.example:bev-12", "type": "credential_granted", "credential": "keeper.example:cr-77", "date": "2024-03-01", "reliability": "documented" },
    { "id": "keeper.example:bev-19", "type": "credential_checked", "credential": "keeper.example:cr-77", "date": "2026-12-09", "result": "active" },
    { "id": "keeper.example:bev-20", "type": "domain_verified", "domain": "example-demolition.fi", "date": "2026-12-09" }
  ]
}
```

Event types: `credential_granted`, `credential_renewed`, `credential_checked`, `credential_expired`, `credential_suspended`, `credential_revoked`, `registration_changed`, `status_changed`, `name_changed`, `domain_verified`, `domain_removed`, `transferred`.

### 6.1 Point-in-time check

The question a record keeper asks is not "is the permit valid now?" but "was it valid on the day of the work?"

`GET /orp/businesses/{ref}/credentials?type=asbestos_removal_permit&at=2025-06-12`

```json
{
  "at": "2025-06-12",
  "credentials": [
    { "id": "keeper.example:cr-77", "type": "asbestos_removal_permit", "status_at": "active", "reliability": "documented",
      "verification": { "method": "register_check", "checked_at": "2025-06-01T06:00:00+03:00", "by": "keeper.example" } }
  ]
}
```

`status_at` is derived from the business record. When no check covers the date, the answer is `unknown`, never `active`.

## 7. Use with Records [v0.1 optional]

This is the reason Businesses comes first.

When a writer posts an event to a record (Core 4.10), its attestation MAY carry a reference to the credential that qualified the work:

```json
"attested_by": {
  "role": "professional",
  "business_id": { "scheme": "FI:YTUNNUS", "value": "1234567-8" },
  "qualification": "asbestos_removal_permit",
  "credential_ref": { "business_keeper": "keeper.example", "ref": "B-0412", "credential": "keeper.example:cr-77" }
}
```

Rules for the record keeper:

1. **Check the credential for the event date** with the point-in-time check (6.1).
2. If the credential was `active` and `documented` on that date, the event's qualification is verified: the record keeper adds `"qualification_verified": { "at": "<event date>", "by": "keeper.example", "checked_at": "…" }`.
3. If the check gives `unknown`, `expired` or `self_stated`, the event can still be `documented` on the strength of its own documents (an invoice, an inspection report), but the qualification is shown as not verified.
4. The record keeper stores the reference, not a copy of the profile. A reader can follow `credential_ref` and see the same check (Core principle 2).

**In v0.1, before the business record and point-in-time checks exist,** the record keeper checks the credential's current status when it accepts the entry, and stores the result in the event: `"qualification_verified": { "at": "<date accepted>", "status": "active", "checked_at": "…", "by": "keeper.example" }`. This is enough for work that is written to the record soon after it is done. Checking an older event against the credential's history needs the business record (section 6).

The result: an entry such as "asbestos removal 2025, documented, by a contractor whose permit was confirmed in the register for the day of the work" carries its proof to every later reader, from the next contractor to an insurer or a buyer.

## 8. Use with Listings [v0.1]

1. **Sellers.** A listing's `seller` MAY carry `business_ref`. A reader can then show the seller as verified, and at which level.
2. **Actions to businesses** [v0.2]**.** A manifest action MAY require credentials from the business that receives it, and a wanted request MAY require them from businesses that respond:

   ```json
   "reach": { "credentials": [ { "type": "asbestos_removal_permit", "min_reliability": "documented" } ] }
   ```

   An index delivers the request only to businesses whose profiles meet the requirement on the day of delivery.
3. **Services** [v0.2]. The service profile (what the business offers, where, at what price model, with which actions) is a Listings profile. It references the business profile for identity and credentials and does not repeat them.

## 9. Discovery, access and portability [v0.1]

### 9.1 Manifest

A business keeper declares its role in its own manifest:

```json
{
  "orp": "0.1",
  "publisher": { "name": "Example Keeper Ltd", "business_id": { "scheme": "FI:YTUNNUS", "value": "7654321-0" } },
  "roles": ["business_keeper"],
  "business_keeper": {
    "profile": "https://keeper.example/orp/businesses/{ref}",
    "lookup": "https://keeper.example/orp/businesses?scheme={scheme}&value={value}",
    "credentials": "https://keeper.example/orp/businesses/{ref}/credentials",
    "events": "https://keeper.example/orp/businesses/{ref}/events",
    "verification_methods": ["register_check", "document_review", "dns_txt"],
    "credential_types": ["asbestos_removal_permit", "electrical_contractor", "liability_insurance"],
    "use_terms": "https://keeper.example/orp/terms"
  }
}
```

`lookup` finds a profile by business ID.

### 9.2 Access

1. **Profiles are public.** They hold facts about businesses that are public in registers, and the business's own claims. No API key is needed to read a profile. A key MAY be required for rate limiting only, and the answer MUST be the same for every caller.
2. **Documents are not public.** Their metadata and hash are. Content is shared only with the business's consent, for a stated purpose (Core 3.7).
3. **No oracle does not apply to businesses as such,** because their existence is public in registers. It applies to anything a business has not made public, for example a pending credential application.

### 9.3 Portability [v0.3]

The business can move its profile to another keeper, as an owner moves a record (Core 4.12):

1. The business decides. No one else can block it.
2. The old keeper exports everything in ORP form: profile, credentials with their verification history, documents and the business record.
3. The new keeper checks integrity against the hash chain. Earlier checks keep their `verification.by`, so it stays visible who checked what and when.
4. The business updates its DNS TXT record and its manifest's `business_profile`. Readers follow these, so no new integration is needed.
5. The move is a `transferred` event.

## 10. Privacy [v0.1]

1. **Businesses are legal persons, but sole traders are people.** For a sole trader, a profile holds only what the trade register makes public and what the trader chooses to add. Never a home address, a personal identity number or a date of birth.
2. **No employees by name** (4.3).
3. **Contact details are the business's own channels.** A named contact person appears only if the business publishes them for that purpose, and never as an identifier that links across profiles.
4. **Documents can contain personal data.** The keeper removes it before sharing, or shares only metadata (Core section 6, rule 6).

## 11. Conformance minimum [v0.1]

v0.1 answers one question: **is this business who it says it is?**

| Role | Required in v0.1 | Optional in v0.1 |
| --- | --- | --- |
| Business keeper | Manifest with the `business_keeper` block. Lookup by business ID. Public profile with `business_ids`, `name` and `status`, each with its verification (method, `via`, `checked_at`): on each business ID, and in `verification.name` and `verification.status` (3.1). A failed or missing check is never shown as a confirmed value | `domicile`, `contact`, `industry`, `service_area`, `orp_manifest`. Domain verification (3.2). Registrations (3.3). Credentials (section 4), and if given, their status kept to dates (4.1) |
| Reader | Showing how each fact was checked when presenting it (5 rule 5) | — |

**Validator.** `orp-validate` checks profiles against this document.

**Control of a profile.** Who may act for a business is recorded as `control` with its method and date: `domain` (a manifest or meta tag on the business's own site, or DNS), `email_domain` (a confirmation link sent to an address on the business's own domain), or `none` (stated, not verified). Verified control replaces stated control: if a business proves control of a profile that someone else created with `none`, the profile and any feeds attached to it move to the business. Feeds are checked as untrusted input whatever the control level (Listings 10).

## 12. Open questions

1. **Which registers can be checked by machine?** For each credential type, confirm whether the issuer's register can be queried, on what terms and how often. Until a register can be queried automatically, a keeper can still record a manual lookup in the issuer's public service (`via: manual`), or fall back to document review. National findings are kept outside this document.
2. **`self_stated` in Core.** Add it to the Core reliability vocabulary, or keep it in Businesses with the `owner_stated` fallback?
3. **Issuer-signed credentials.** Should v0.2 accept credentials signed by the issuer in a standard format (for example W3C Verifiable Credentials), so that readers can verify them without any keeper? This would make keepers optional for verification and keep them useful for history and lookup.
4. **Several keepers for one business.** If two keepers hold profiles for the same business ID, the business's own manifest and DNS record decide which is current. What does a reader show when they disagree?
5. **Industry codes.** NACE or national versions of it, and how to cross-walk them.
6. **Insurance details.** Sum insured and insurer are useful for buyers; are they sensitive for the business? Proposed: the business chooses per field.
7. **Disputes.** How a business contests a register result that it believes is wrong, and how the profile shows a disputed check.
8. **Trust lists.** How a reader declares which keepers' checks, and which requirement profiles (section 13), it accepts, and whether ORP should define a shared format for such lists.

---

## 13. Roadmap after v0.1

Kept here so that v0.1 does not close these off. Each is added when a real implementation needs it.

**v0.2: sectors and credentials.** One profile model serves every business, from a hair salon to a healthcare provider to an asbestos removal contractor. The differences belong to what a business does, not to the business:

1. **Activities.** A business declares what it does (`asbestos_removal`, `hairdressing`, `private_healthcare`, `electrical_installation`). A service listing (Listings) refers to an activity.
2. **Requirement profiles, outside this document.** A versioned profile per activity and country lists what that activity needs, each requirement with a strength: `legal` (required by law), `standard` (industry practice), or `buyer` (required by one request). Profiles carry an effective date, because laws change. Anyone may publish them (keepers, industry associations, later authorities), and readers choose whose profiles they trust, as with trust lists.
3. **Requirement view.** For a business and an activity, each requirement is shown as met, missing or unknown, with its verification level. A hair salon can be complete without permits; an asbestos removal contractor cannot.
4. **Credentials required** for businesses that declare an activity with `legal` requirements.
5. **Requirements in requests.** Quote and wanted requests can require credentials (8 rule 2).

**v0.3: history and units.**

1. **Units** (locations): clinics, branches, kitchens. A credential can belong to the business or to one unit.
2. **Business record and point-in-time checks** (section 6).
3. **Portability** (9.3).
4. **Staff qualifications** at business level (4.3).
5. **Issuer-signed credentials** (section 5).

## Appendix A. Example: an asbestos removal job, end to end

All names and values are fictional.

1. **Profile.** Example Demolition Ltd has a profile at `keeper.example`. Its business ID and tax registrations are `register_check`. Its domain is verified by DNS. Its asbestos removal permit is `documented`: first by `document_review` of the permit decision, then by `register_check`.
2. **Listing.** The business publishes a service listing (Listings) with `seller.business_ref` and actions `ask` and `quote_request`.
3. **Request.** A housing company's buyer agent sends a wanted request for asbestos removal in a 1972 building, requiring `asbestos_removal_permit` at `documented`. The index delivers it only to businesses that meet the requirement.
4. **Work.** The housing company accepts the quote. The work is done on 12 June 2025.
5. **Record.** The contractor writes a `renovation` event with subtype `asbestos_removal` to the building's record keeper, with its invoice and the air quality measurement report as documents, and `credential_ref` to its permit.
6. **Check.** The record keeper asks `keeper.example` for the permit at `2025-06-12`. The answer is `active`, `documented`, register-checked on 1 June 2025. The event is stored as `documented` with `qualification_verified`.
7. **Later.** Years later, a buyer's agent reads the building's record through a sale listing. It sees the asbestos removal, who attested it, the documents, and that the contractor's permit was confirmed for the day of the work, without anyone collecting that proof again.

## Appendix B. What is protocol and what is product

| Protocol (this document) | Product (each business keeper's own) |
| --- | --- |
| Profile, credential and event formats | How a keeper verifies: register integrations, document review process |
| Verification levels and what each means | What a keeper charges, and to whom |
| Domain verification record | Badges, seals, profile pages and how they look |
| Point-in-time check | Re-check frequency beyond the minimum |
| Export and portability | Onboarding flows, dashboards, reminders before a permit expires |
| Use with Records and Listings | Ranking or recommendations based on credentials |
