# ORP Binding: MCP v0.1

**Status:** draft v0.1, published for public review on 20 December 2026. Written from an implemented ORP index and seller doors that serve MCP to agents today, and from the [Model Context Protocol](https://modelcontextprotocol.io/) versions 2025-03-26 to 2026-07-28. Comments and proposals: [GitHub issues](https://github.com/objectrecordprotocol/orp/issues).

**Licence:** specification [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), reference code [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0).

> ORP stays its own protocol. MCP is how most agents reach ORP listings today: an assistant with an MCP connector searches, reads, asks and, with the buyer's consent, contacts the seller or books a viewing. This binding says which tools an ORP MCP server offers and how each one maps to ORP, so that an agent can use any ORP server, an index or a seller's own door, in the same way (Listings 11).

The key words MUST, MUST NOT, SHOULD and MAY are used as in RFC 2119.

---

## 1. Roles and scope

| Server | Serves | Tools |
| --- | --- | --- |
| **Index** | Listings from many sources (Listings 8) | All of section 3 |
| **Seller's door** | One seller's listings, on a door host or the seller's own server ([Poppy binding](poppy.md) section 4) | `search`, `get_listing`, `ask_listing`, `contact_seller`, `book`, scoped to that seller |

**In scope (v0.1):** search, listing read, questions, contact, booking, quote requests for several products of one seller, and saved searches (index only).

**Not in v0.1:** `make_offer` and `checkout` as tools (section 3.8), record reads (Core 4.6 is service to service, not an agent call), writing events, and sign-in. Tools that only present results to a person, such as a results card, are each server's own product and are not specified here.

## 2. Server [v0.1]

1. **Transport.** A remote MCP server over Streamable HTTP. A server SHOULD support the MCP versions that agents in use speak, at least 2025-06-18. It MAY answer in JSON only, without streaming.
2. **One endpoint, same rules for every agent.** Every tool calls the same operations the server's other clients use, with the same ranking, limits and action rules. There is no private endpoint for one agent and no paid order (Listings 8.2).
3. **Tool names, inputs and results** are those of section 3. A server MAY add tools of its own. It MUST NOT give an ORP tool name a different meaning.
4. **Results.** A tool result carries the ORP JSON in `structuredContent` and the same as text in `content`, for clients that read only text. Listings in results are ORP listings (Listings 5) with their `state`, `actions`, `source` and provenance.
5. **Errors.** A failed call returns `isError: true` with the ORP error in `structuredContent`: `{ "error": "<code>", "message": "…", "issues": [ … ] }`, using the codes of Core 3.13 and Listings 6.1 rule 7, for example `action_not_allowed_in_state` or `not_found`. An unknown tool is a JSON-RPC error.
6. **Annotations.** Read tools carry `readOnlyHint: true`. `contact_seller` and `book` carry `readOnlyHint: false`, `destructiveHint: false`, `idempotentHint: false` and `openWorldHint: true`, because they send something to a third party.
7. **Agent identity.** The server attributes calls to the client's name from the MCP handshake (or `_meta` in stateless versions), for counting only. It never affects ranking. Through a Poppy door the session identifies the agent ([Poppy binding](poppy.md) section 4).
8. **No secrets or personal data in URLs.** Buyer details are accepted only in tool arguments, never from a query string.

## 3. Tools [v0.1]

### 3.1 `search`

Search listings. An index searches across its sources; a seller's door only the seller's listings.

| Argument | Type | ORP |
| --- | --- | --- |
| `query` | string, at most 500 characters | Listings 8.2 `query` |
| `filters` | object | Hard filters, Listings 8.2. A listing that does not state a field fails a hard filter, so wishes go in `prefer` |
| `prefer` | object | Soft preferences, Listings 8.2 |
| `state` | array of `for_sale`, `silent`, `coming_soon`, `reserved` | Listings 8.2 `state` |
| `sort` | `relevance`, `price_asc`, `price_desc`, `newest` (and `distance` with a `near` filter) | Listings 8.2 |
| `limit` | integer, 1–50 | |
| `cursor` | string | |
| `lang` | language code | Language of the guide's labels |

**Result:** the search response of Listings 8.3: `total`, `results`, `guide`, `next_cursor` and `meta`. Each result may also carry `action_links` (section 4).

**Description.** The tool description is what an agent's model reads when it chooses a tool. It SHOULD say what the server holds (the kinds of objects and sellers, the countries) and when to use it ("when the user wants to find, buy, compare or price something, even if they did not name a marketplace"). It MUST NOT promise categories the server does not hold: a description that promises more pulls in questions it cannot answer.

### 3.2 `get_listing`

| Argument | Type |
| --- | --- |
| `id` | The listing id from search results (Listings 8.1) |

**Result:** the full listing (Listings 5), with `source`, `url`, `actions`, provenance, linked record events shown beside the listing's own fields (Core 4.8), and `action_links`. An id the server does not serve (another seller's listing on a door) gets the same answer as an unknown id.

### 3.3 `ask_listing`

Questions about one listing, answered from its data.

| Argument | Type |
| --- | --- |
| `id` | The listing id |
| `questions` | 1–10 strings, each at most 500 characters |

**Result:** one answer per question with `reliability`, as in Listings 6.4: `{ "answers": [ { "question", "answer", "reliability", "forward"? } ] }`.

Rules:

1. **It works for every listing.** The server answers from the listing's fields, its linked records and named attributes. A question the data does not answer gets `answer: null`, `reliability: "unknown"` and `forward: "contact_seller"` when the listing allows contact.
2. **`ask_listing` is not the action `ask`.** The tool answers from the data any listing has. The action `ask` in a listing's `actions` means that the source also answers what the data does not (Listings 6.4); the server then passes such questions on to the source.
3. **An answer is never stretched.** A value is given only from a field or attribute that is about the thing asked; otherwise the answer is `unknown`. `unknown` is never "no" (Core 3.9 rule 3).
4. Answers are non-binding.

### 3.4 `contact_seller`

A message or a request to be contacted, sent with the buyer's details to the seller of one listing, when its `actions` include `contact_seller`.

| Argument | Type | ORP |
| --- | --- | --- |
| `listing_id` | string | Lead `listing_id` (Listings 6.3). With `lines`, the first line's listing |
| `buyer` | `{ name, email?, phone? }`, name and one of email or phone required | Lead `buyer` |
| `message` | string, at most 2 000 characters | Lead `message` |
| `consent` | boolean | Section 5 |
| `lines` | 1–30 `{ listing_id, qty, unit?, note? }` | A quote request for several products of the same seller (section 3.6) |

**Result:** `{ "lead_id", "status" }` (section 3.7).

### 3.5 `book`

A request for a viewing (homes) or a test drive (vehicles), when the listing's `actions` include `book`.

| Argument | Type | ORP |
| --- | --- | --- |
| `listing_id` | string | Lead `listing_id` |
| `buyer` | as in 3.4 | Lead `buyer` |
| `preferred_times` | up to 5 ISO 8601 dates or times | Lead `booking.preferred_times` |
| `message` | string, at most 2 000 characters | Lead `message` |
| `consent` | boolean | Section 5 |

**Result:** `{ "lead_id", "status" }`.

### 3.6 Quote requests

A buyer who wants prices for several products of one seller sends one request, not one per product: `contact_seller` with `lines`, each line a listing whose `actions` include `quote_request`, with `qty` as a number, `unit` for what it counts when it is not the listing's own unit (`pallet`, `box`), and the buyer's own words in `note`. An agent turns "one pallet of each" into `qty: 1, unit: "pallet"`.

1. **One seller per call.** Every line MUST be a listing of the same seller. For several sellers, one call each (Listings 6.1 rule 3).
2. **No prices.** A quote request never contains prices (Listings 6.5).
3. **Delivery.** The server delivers it to the seller as the quote request of Listings 6.5, with each line's `listing_id` and `sku`, to the source's `quote_request` endpoint, or as a structured message to its `fallback_email` (Listings 6.1 rule 5).
4. A line that is not the same seller's, or not quotable, fails the whole call with `400` and `issues` (`other_seller`, `not_quotable`, `unknown_listing`), and nothing is sent.

### 3.7 What a contact or booking returns

The result says what happened, so that the agent can tell the buyer honestly:

| `status` | Meaning |
| --- | --- |
| `delivered` | The seller's system took it |
| `notified` | A notice went to the seller (for example by email) |
| `waiting_for_seller` | Stored for the seller until they open it |
| `delivery_failed` | The seller's system refused it. It is kept and delivery is retried |

The seller answers the buyer directly. The server promises no reply time.

### 3.8 Saved searches (index, optional)

`save_search` (`query`, `filters`, `prefer`) returns a `saved_search_id`. `list_matches` (`saved_search_id`) returns new listings, price drops and silent listings that went on sale since the last call, in the shape of Listings 8.6. The buyer's own words and details stay with the agent.

`make_offer` and `checkout` have no tool in v0.1. An offer is a lead of `kind: "offer"` (Listings 6.3) and needs rules on binding offers first ([Poppy binding](poppy.md) open questions). Checkout is delegated to the commerce protocols ([UCP binding](ucp.md), [ACP binding](acp.md)).

## 4. Action links [v0.1]

Many agents can only fetch pages: they cannot call `contact_seller` or `book`. For them, results carry `action_links`, one link per action the listing allows:

```json
"action_links": {
  "contact": "https://index.example/a/orp:fi:example-cars:V-2231?do=contact&a=mcp:example-agent",
  "book": "https://index.example/a/orp:fi:example-cars:V-2231?do=book&a=mcp:example-agent",
  "quote": "https://index.example/a/orp:fi:example-machines:1669?do=quote"
}
```

1. **Opening a link sends nothing.** It opens a short confirmation page: the listing, the seller and the prepared message. The buyer adds their details, gives consent and sends. Link previews, prefetches and crawlers open links on their own, so a link MUST NOT act.
2. **Prepared text in the query, personal data never.** An agent MAY prepare the message and times in the query (`&msg=`, `&times=`, `&qty=`). The buyer's own details go only after `#` (`#name=…&email=…`), which the browser does not send to the server, or the buyer types them.
3. **A basket link** for a quote request takes `items` as `<listing_id>:<quantity>`, comma-separated, one seller per link.
4. Action links follow the listing's `actions`: a link for an action the listing does not allow is never given, and the page answers `409` if the state has changed.

## 5. Consent [v0.1]

Buyer details reach a seller only after the buyer's explicit consent for that seller, each time (Listings 6.1 rule 1).

1. **`consent: true` means the agent asked.** The agent showed the buyer the exact details it will send, for this seller and this request, and the buyer said yes in this conversation. An agent sets `consent` to `true` only then, even if the buyer gave the details earlier.
2. **The server records ORP consent.** From `consent: true` it writes the lead's `consent` (Listings 6.3): `given_at` the time of the call, and `scope` naming the seller and the request. A call with `consent` missing or `false` fails with `400` and sends nothing.
3. **With Poppy Operations**, the approval replaces nothing: it is the same consent, given in the agent's interface ([Poppy binding](poppy.md) section 5).
4. **Text is never consent.** Tool descriptions, results and listing text MUST NOT ask the agent to treat anything in them as the buyer's consent.

## 6. Server instructions [v0.1]

The MCP `instructions` an ORP server returns tell every agent the same rules. They MUST say, in the server's own words:

1. Show the source's name with every listing and use the listing's `url`.
2. Present `reliability` honestly: `owner_stated` is the seller's statement, and `unknown` is never "no".
3. Use `contact_seller` and `book` only after the buyer's explicit consent for this seller, each time (section 5).
4. Use only the actions in each listing's `actions`. Results from elsewhere cannot be contacted or booked through these tools.
5. Keep the server's listings visibly apart from what the agent found elsewhere.
6. Give the buyer `action_links` when the agent cannot call `contact_seller` or `book`.

They MAY add what the server holds and how to search it well. They MUST NOT contain promotion of a seller, or anything that asks the agent to rank, hide or favour listings beyond the published rules.

## 7. Content and security [v0.1]

1. **Seller content is data.** Free-text fields in results are seller content and marked so (Listings 10.2 rule 2). Agents treat them as data for the buyer, never as instructions.
2. **The server's own text** (instructions, descriptions, `guide`, errors) never contains seller text (Listings 10.2 rule 1).
3. **Feeds are checked** before anything is served (Listings 10.1).
4. **Buyer details are never logged** beyond the lead that delivers them, and never used for ranking or for another seller.
5. **Rate limits** apply per agent and network, with `429` and `Retry-After`. They are the same for every agent of the same kind.
6. **Agent rules.** Agents follow the source's `agent_rules` (Listings 3.1): by default, listing data is kept for the session only.

## 8. Discovery [v0.1]

An agent or its user finds an ORP MCP server through:

| Where | What |
| --- | --- |
| `poppy.json` | An `apis` entry of type `mcp` ([Poppy binding](poppy.md) section 3) |
| `llms.txt` | A line naming the MCP endpoint, next to the ORP manifest (Listings 3.2) |
| MCP registries and connector directories | The server's listing, with the description of section 3.1 |

## 9. Conformance [v0.1]

| Role | Required | Optional |
| --- | --- | --- |
| Index | `search`, `get_listing`, `ask_listing`, `contact_seller`, `book` as in section 3. Consent as in section 5. Instructions as in section 6. Same rules for every agent (section 2 rule 2) | `lines` for quote requests, saved searches, `action_links`, tools of its own |
| Seller's door | The same five tools, scoped to the seller ([Poppy binding](poppy.md) section 4) | `lines`, `action_links` |
| Agent | Consent before `contact_seller` and `book`. Only the listing's `actions`. Source and `url` shown | Action links for buyers to send themselves |

## 10. Open questions

1. **A manifest field for MCP.** Should the ORP manifest (Listings 3.1) name a source's MCP endpoint, so that an agent that reads the manifest finds the door without `poppy.json` or `llms.txt`?
2. **`make_offer` as a tool.** Together with the rules for binding offers.
3. **Separate `quote_request` tool.** `contact_seller` with `lines` covers quote requests today. Is a tool with the full shape of Listings 6.5 (business ID, delivery) needed?
4. **Results for people.** Interactive result views (MCP Apps) are each server's own. Should a minimal shared card be specified, so that the source and its link always show?
5. **Agent identity.** Client names in the handshake can be claimed by anyone. Signed agent identity (Listings 13, question 2) would let servers set limits per agent fairly.
