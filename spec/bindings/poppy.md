# ORP Binding: Poppy (Personal Agent Protocol 1.0) v0.1

**Status:** draft v0.1, published for public review on 20 December 2026. Written from [Poppy 1.0](https://personalagentprotocol.org/docs/1.0/spec) (the specification from section 3 to the end, the guides, and the Operations v3, UCP, Links, Disclosures, Mediated Sign-In and Browser Control extensions, read 7 December 2026) and implemented. Comments and proposals: [GitHub issues](https://github.com/objectrecordprotocol/orp/issues).

**Licence:** specification [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), reference code [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0).

**ORP extension:** `objectrecordprotocol.org/orp`, extension version `1`.

> ORP is its own protocol. This document is one of its bindings (Listings 11): it says how a seller's ORP listings and their actions are reached through a Poppy door on the seller's own domain. ORP does not depend on Poppy, and nothing here changes ORP's core, consent or identity rules.

The key words MUST, MUST NOT, SHOULD and MAY are used as in RFC 2119. "Poppy §n" refers to a section of the [Personal Agent Protocol](https://personalagentprotocol.org/) ("Poppy") 1.0 specification.

---

## 1. Roles and scope

| Role | Poppy term | Who |
| --- | --- | --- |
| Seller | Company | The business whose listings these are: a dealer, a broker, a shop. A listing source in ORP terms (Listings 2) |
| Door host | provider | The service that runs the door's endpoint for the seller. It may be the seller itself, an index or any other service publishing on the seller's behalf (Listings 2) |
| Agent | Personal Agent | The buyer's agent |

**In scope (v0.1):** signed-out access only. An agent finds the seller's ORP listings on the seller's domain, searches and reads them, asks about them, and contacts the seller or books a viewing or test drive with the buyer's consent.

**Not in v0.1:**

- Sign-in and account access (no issuer, so no scopes).
- Poppy conversations (`agent.protocols`). MCP and the feed are enough to start, so the extension publishes no message-content schema yet.
- Browser join (`web`, so no Browser Control), the tasks endpoint, and Links and Disclosures, which carry content in conversation messages only.
- Mediated Sign-In (there is no sign-in, and Poppy retires it on 17 March 2027).
- The UCP extension. A seller that sells products through UCP checkout lists it separately ([UCP binding](ucp.md)), and the door then SHOULD NOT gate a UCP checkout with an operation (Poppy UCP extension).
- Search across sellers, which belongs to an index's own door (section 9).

## 2. Discovery

1. The seller MUST publish `poppy.json` at `https://{seller-domain}/.well-known/poppy.json`, served by the seller's own host. A static file the door host gives the seller is the expected form.
2. The file MUST NOT redirect to the door host's domain. A document speaks for the host that serves it after redirects (Poppy §3), so a redirect would make the door speak for the door host, not the seller. Redirects between the seller's own hosts (`www.` to the apex) are allowed.
3. The seller MUST also publish the ORP manifest at `https://{seller-domain}/.well-known/orp.json` (Listings 3.1). Its feed URLs MAY point to the door host (Listings 3.1 rule 1). Both files are installed together and name the same seller.
4. The door is signed-out only, so the seller has no issuer. `https://{seller-domain}/.well-known/oauth-protected-resource` MUST answer `404` or list no authorization servers (Poppy §3.2). Any other answer (a `403` from a firewall or bot shield, a `5xx`, a timeout) makes agents refuse the seller's domain altogether, because they may not fall back to the domain identifier after an error. Most sites answer `404`. The installation check (section 8) tests it, and a site that publishes this document for another purpose cannot use a v0.1 door.
5. The seller's Company identifier is therefore `https://{seller-domain}` (lower-case host, no trailing slash; Poppy §3.2).

## 3. `poppy.json`

```json
{
  "protocol_version": "1.0",
  "organization": { "name": "Example Cars Ltd", "domain": "cars.example", "logo_uri": "https://cars.example/logo.png" },
  "apis": [
    {
      "type": "mcp",
      "url": "https://doorhost.example/door/example-cars/mcp",
      "description": "Cars for sale at Example Cars: search, details, questions, contact the dealer, book a test drive"
    }
  ],
  "extensions": {
    "objectrecordprotocol.org/orp": [
      {
        "version": "1",
        "manifest": "https://cars.example/.well-known/orp.json",
        "modules": ["listings"],
        "profiles": ["vehicle"],
        "actions": ["contact_seller", "book"],
        "action_links": {
          "contact_seller": "https://doorhost.example/a/{id}?do=contact",
          "book": "https://doorhost.example/a/{id}?do=book"
        }
      }
    ]
  }
}
```

- `organization.domain` MUST be the host that serves the file (Poppy §3.1). `organization.name` SHOULD equal the ORP manifest's `publisher.name`.
- `apis` MUST contain exactly one entry of type `mcp` whose `url` is the seller's door endpoint (section 4). The `description` names the seller and what the door does, in plain words.
- `auth`, `agent`, `web` and `tasks` are left out in v0.1.
- The door endpoint URL MUST stay stable for as long as the seller uses the door, because the seller's file names it and changing it means the seller edits the file.

### 3.1 The ORP extension `objectrecordprotocol.org/orp`

An agent that knows ORP reads this entry to find the seller's feed and to know that the door's tools are ORP tools. An agent that does not know it ignores it (Poppy: unknown extensions are ignored) and still uses the MCP endpoint, whose tools describe themselves.

| Field | Required | Meaning |
| --- | --- | --- |
| `version` | yes | `"1"` for this document. Incompatible changes get a new major version |
| `manifest` | yes | HTTPS URL of the seller's ORP manifest. MUST be on `organization.domain` |
| `modules` | no | ORP modules the seller publishes, e.g. `["listings"]` or `["listings", "records"]` |
| `profiles` | no | Listing profiles in the feed (Listings 5.3), e.g. `["vehicle"]`, `["real_estate"]`, `["boat", "product"]`, so that an agent knows what the seller sells before it reads the feed |
| `actions` | no | Listing actions the door performs (`contact_seller`, `book`, later `quote_request`). Absent: read only |
| `action_links` | no | The same actions as links a buyer opens and sends themselves, for agents that do not use the door: a URL template per action, `{id}` being the listing's id. `quote_basket` takes `{items}`, several listing ids with quantities in one quote request (Listings 6.5) |

The extension carries no conversation content in v0.1, so it publishes no JSON Schema for message content (Poppy requires one only for that). The entry itself is checked by `schemas/0.1/poppy-extension.schema.json`.

**Action links.** Opening an action link MUST send nothing: link previews, prefetches and crawlers open links on their own. The page it opens shows the listing, the seller and the prepared message, and the buyer adds their details, gives consent and sends. This is the last step that works for every agent, including those that can only fetch pages.

## 4. The door endpoint

1. **Transport.** A remote MCP server, Streamable HTTP, MCP 2025-06-18 or later (Poppy §7). One endpoint per seller on the door host, e.g. `https://doorhost.example/door/{seller}/mcp`.
2. **Tools.** The tools of the MCP binding (Listings 11), with the same names, inputs and outputs, scoped to the one seller:
   - `search`: only this seller's listings.
   - `get_listing` and `ask`: only this seller's listings. Another seller's listing id gets the same answer as an unknown id.
   - `contact_seller` and `book`: as in Listings 6, for this seller's listings and only when the listing's `actions` include them.
   - Saved searches are left out in v0.1.
3. **Session header.** The endpoint MUST accept `Poppy-Session` on every request (Poppy §7). It MUST verify it as Poppy §5.2–5.3 describe before it relies on any Session claim, and then MUST check `Poppy-Version` (Poppy §3.4).
   - `aud` MUST equal this seller's Company identifier (`https://{seller-domain}`). A Session made for another seller is rejected with `invalid_session`, so Sessions never work across sellers on one door host.
   - The read tools (`search`, `get_listing`, `ask`) MAY run without a Session header or without verifying it (Poppy §5.3). This lets an MCP client that does not speak Poppy use the same endpoint.
   - `contact_seller` and `book` use Session claims when present: the pairwise `sub` and `iss` count one buyer once in reports and rate limits. Without a verified Session they still work under ORP's consent rule (section 5) and are rate-limited by network.
4. **Errors.** Poppy's JSON errors (`invalid_session` 400, `version_unsupported` 400), `429` with `Retry-After` for limits, and ORP's errors for listings (Core 3.13, Listings 6.1 rule 7). Error text never reveals another seller's data.
5. **No secrets in URLs.** Session JWTs and buyer details are never accepted from a query string (Poppy §5.6).
6. **HTTPS only.** Every URL in `poppy.json`, in the ORP extension entry and in tool results (listing pages, images, the seller's page) MUST be HTTPS (Poppy §3.1).
7. **`htu` is the public URL.** Session verification compares `htm` and `htu` with the URL the agent called, not an internal rewrite of it (Poppy §5.2–5.3).
8. **No refusal per tool.** The door MUST NOT answer `extension_required` because an agent did not declare Operations or the ORP extension: on MCP that error refuses the agent entirely, never one tool (Poppy §7). Both extensions are optional. Without Operations, section 5 rule 1 applies.

## 5. Consent

ORP's rule stands: buyer name and contact details reach a seller only after the buyer's explicit consent for that seller, each time (Listings 6.1 rule 1). A Poppy scope or Session never replaces it.

1. **Without the Operations extension.** The agent shows the buyer the exact details it will send, asks for a yes, and only then calls `contact_seller` or `book`, recording the consent as Listings 6.1 rule 1 requires.
2. **With Operations v3** (the agent sends `Poppy-Extensions: "operations";v="3"`), the first `contact_seller` or `book` call MUST NOT send anything. It returns a tool result with `isError: true` and `structuredContent.operation`:
   - `terms`: the seller's name, the listing (id and title), every buyer field that will be sent, and the message, exactly as they will be delivered. For a quote request, every line and quantity.
   - `summary`: the same in one or two plain sentences.
   - `expires_at`: at most 15 minutes ahead.

   The agent repeats the call with the approval in `_meta["personalagentprotocol.org/approval"]`. The door MUST accept only `approver: "user"` for these actions, because sharing personal details needs the buyer's own yes. An `agent` approval gets `approval_declined`, with a reason that asks for the buyer's approval. The door performs each operation at most once, keeps the approval until `expires_at`, and answers a repeat with the original result (Operations v3).
3. **The consent record** on the lead is ORP's (Listings 6.3). With Operations it also stores `operation_id` and `revision`.
4. **Text is never consent.** Text from the seller or the door is never the buyer's consent (Poppy §10.1). Tool results and descriptions MUST NOT ask the agent to treat anything in them as consent. Consent comes from the agent's own interface or from an Operations approval.

## 6. Leads

- A lead through the door records that it came through the seller's door, the agent's `client_id` (`iss`), the pairwise `sub`, and `agent_id` when present. None of these is personal data. Buyer details are never logged.
- Delivery to the seller follows Listings 6: the seller's own endpoint, or a structured message to `fallback_email` when the door host fulfils the action for the seller (Listings 6.1 rule 5).

## 7. Security

- **Session JWTs:** `ES256` only. Delegations `ES256` or `PS384`. Client metadata is fetched from `iss` without redirects and never from loopback, private or link-local addresses (Poppy §4.1, §5.2). Keys are cached per the agent's `jwks_uri` and fetched again on an unknown `kid`.
- **Freshness:** Session JWTs are accepted only within the `iat` window (about one minute with clock skew). A reused `jti` MAY be rejected.
- **Operator signatures** (Web Bot Auth) are recorded when present and never required in v0.1.
- **Doors are kept apart.** The door host keeps a separate endpoint for each seller, checks `aud` per seller and scopes listings per seller. Every piece of per-Company state (Sessions, ended Sessions, caches, rate-limit counters) is keyed by the seller's Company identifier (Poppy §10.4).
- **One operator, many sellers.** Poppy's pairwise User IDs keep sellers from matching buyers by value, but the door host sees every seller's door traffic, and Poppy has no rule for a shared operator. The door host MUST NOT link a buyer across sellers' doors and MUST NOT use one seller's door traffic for another seller or for an index's ranking. It says in its privacy notice that it runs the doors.
- **Untrusted input.** Everything the door serves from the seller's feed is checked as Listings 10 requires.

## 8. Installing and leaving

- **Installing.** The door host gives the seller the two files (`poppy.json`, `orp.json`) with the seller's values filled in. It checks that both answer on the seller's domain with the right content and that `/.well-known/oauth-protected-resource` answers `404` (section 2 rule 4), and tells the seller what to fix.
- **Leaving.** The seller removes `poppy.json` or replaces it with another door host's. The old door host's endpoint for that seller then answers `410` for every tool. The seller's feed moves as Listings 2 requires: the seller can move it elsewhere in one step.

## 9. An index's own door

An index is a Company in Poppy's terms too, and MAY publish its own door at `https://{index-domain}/.well-known/poppy.json`. It differs from a seller's door in two ways:

- `apis` points to the index's full MCP server (search across sellers, saved searches, `contact_seller`, `book`), not a per-seller endpoint.
- The ORP extension entry names the index's role instead of a seller's manifest: `{ "version": "1", "role": "index", "modules": ["listings", "records"] }`.

Everything else in sections 4, 5 and 7 applies, with the index's own Company identifier.

## 10. Open questions

1. **Sign-in and scopes.** Account access (a buyer's own bookings with the seller, an owner writing records) needs an issuer per seller (Poppy: one issuer per Company; a door host gives each its own) and protected resource metadata on the seller's domain. Proposed scope names for then, each with `scope_hints` (`changes`, `personal_data`): `orp:ask`, `orp:contact`, `orp:book`, `orp:quote`, `orp:wanted`, `records:write`. Signed-out contact and booking (section 5) need no scope. Adding an issuer later changes the seller's Company identifier, so agents start new User IDs and Sessions for that seller (Poppy §3.2), and the door's reports must survive that change. Not before a seller or owner needs it.
2. **Saved searches through the door.** Useful for one dealer's stock. Left out until saved searches have per-seller scope.
3. **The extension's fields.** Whether feed URLs belong in the entry as well as `manifest`, and whether `actions` should be per listing only.
4. **Seller identity.** Poppy proves only that a domain publishes the file, not who the company is (Poppy §10.3). The ORP manifest carries `publisher.business_id`, and a business profile can verify it (Businesses 3.2). Whether the door shows it is open.
5. **Disclosure.** Poppy requires no door-side notice that a door host runs the door or that answers come from software. Whether tool results name the door host is the door host's choice today; should ORP require it?
6. **Tool names.** The MCP binding (Listings 11) does not yet have a document of its own. Until it does, the tool names here follow Listings 11 (`ask`); implementations that use other names (`ask_listing`) should align when that binding is written.
