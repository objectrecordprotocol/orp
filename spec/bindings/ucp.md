# ORP Binding: UCP v0.1

**Status:** draft v0.1, published for public review on 20 December 2026. Written from the Universal Commerce Protocol release 2026-08-25 ([ucp.dev](https://ucp.dev): overview, shopping and checkout, catalog, catalog search and lookup with their REST and MCP bindings, read 8 December 2026; the Signatures page was not available and identity linking was not read) and implemented. Comments and proposals: [GitHub issues](https://github.com/objectrecordprotocol/orp/issues).

**Licence:** specification [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), reference code [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0).

> ORP stays its own protocol. UCP is one way to deliver ORP listings to agents, beside MCP and Poppy ([Poppy binding](poppy.md)). This binding maps; it does not add meaning (Listings 11).

The key words MUST, MUST NOT, SHOULD and MAY are used as in RFC 2119.

---

## 1. What fits

| ORP listing | In UCP | Why |
| --- | --- | --- |
| `product`, state `for_sale`, `coming_soon` or `reserved`, `price_status: public`, price above zero | Yes, as a Product with one Variant | UCP's catalog describes priced goods |
| `product` with price on request, for logged-in buyers, or a wish | No | Product `price_range` and Variant `price` are required, and a price is never invented |
| `vehicle`, `boat`, `real_estate` | No | They are bought by viewing, test drive and contact; UCP has none of these, and their history (renovations, inspections, provenance) has no field. They stay in ORP through MCP and Poppy |
| `silent` | Never | Silent listings stay pseudonymous (Core 3.6, Listings 9 rule 2) |

UCP's draft lodging booking and its Ask capability may later carry viewings or questions. Not in v0.1.

## 2. Roles and discovery

- **Business** (UCP) is the seller. Its profile is served on its own host at `/.well-known/ucp`. The endpoint MAY be on a door host or an index that publishes on the seller's behalf, as with the Poppy door ([Poppy binding](poppy.md) section 2).
- **Catalog only.** The profile declares `dev.ucp.shopping.catalog.search` and `dev.ucp.shopping.catalog.lookup`, the `dev.ucp.shopping` service with transport `rest`, and `payment_handlers: {}`. It never declares `dev.ucp.shopping.checkout`: the seller is the merchant of record, so checkout belongs to the seller's own commerce platform. A door host or an index never takes payment.
- A door host gives each seller its profile to place on the seller's site, with an endpoint of its own per seller, for example `https://doorhost.example/ucp/{source}` (no trailing slash).

## 3. Operations (REST)

Relative to the endpoint, all `POST`, JSON in and out, as in UCP's catalog REST binding:

| Path | Body | Answer |
| --- | --- | --- |
| `/catalog/search` | `query` (every word must appear in the listing's title, brand or attributes), `filters.price.min` and `.max` (minor units), `pagination.cursor` and `.limit` (default 10, at most 50) | `{ ucp, products, pagination: { has_next_page, total_count, cursor? } }` |
| `/catalog/lookup` | `ids` (listing ids, at most 50) | `{ ucp, products, messages? }`. An id not found is an `info` message `not_found` |
| `/catalog/product` | `id` | `{ ucp, product }`, or `ucp.status: "error"` with message `not_found`, severity `unrecoverable` |

- `ucp` carries `version` and the capability that answered. Only the seller's own products, and only the public listings any agent gets from the ORP feed.
- `UCP-Agent: profile="…"` names the platform in the call log.
- Reads are anonymous in v0.1. RFC 9421 signatures and `Content-Digest` are not verified (open question 1).
- The MCP transport (`search_catalog`, `lookup_catalog`, `get_product`) is not part of v0.1. Agents that use MCP reach the same listings through the MCP binding.

## 4. Mapping

| UCP | From ORP |
| --- | --- |
| Product `id`, Variant `id` | The listing id (Listings 8.1 form when served by an index). One Variant per listing |
| `title` | `title` |
| `description.plain` | Written from the listing's fields (title, brand, unit or pack size, condition, category fields, size, colour, municipality). Seller free text is not copied: it is untrusted content (Listings 10), and the description says no more than the fields |
| `url` | `source_url`, the seller's own page |
| `price_range.min` = `.max`, Variant `price` | `price`, in minor units (`amount × 100` for EUR), `currency` in upper case |
| `media[]` | `images`, as `{ "type": "image", "url": … }` |
| Variant `availability` | `for_sale` → `available: true, status: "in_stock"`; `coming_soon` → `preorder`; `reserved` → `out_of_stock` |
| Variant `barcodes[]` | `gtin`, as `{ "type": "gtin", "value": … }` |
| Variant `sku` | `mpn` where present |
| Variant `seller` | `{ "name": seller.name, "links": [] }` |
| Product `metadata["objectrecordprotocol.org/orp"]` | What UCP has no field for: `id`, `unit`, `pack_size`, `actions`, `provenance`, and other profile fields such as `attributes`, `compatible_with` and `spare_part_of` where present |

Not carried: `location` beyond the description, `condition_grade` beyond the description, and ORP actions as UCP actions (UCP's actions are checkout steps). An agent that reads `metadata["objectrecordprotocol.org/orp"].actions` calls them through ORP, never through UCP.

**Provenance.** A value that is `derived` or `owner_stated` in ORP has no reliability field in UCP. Where the binding cannot carry it, it travels in `metadata` (Listings 11 rule 1), and the mapped field holds only what the listing states.

## 5. Open questions

1. **Signatures.** Whether catalog reads must be signed (RFC 9421) and how a business verifies a platform. The specification page was not available when this was written.
2. **Categories.** Mapping ORP product categories to `google_product_category` for `categories[]` and `filters.categories`.
3. **Checkout handoff.** When a seller's own platform offers UCP checkout, whether the profile should point to it (two services in one profile) or the seller keeps two profiles.
4. **Viewings and questions.** UCP Ask and the draft booking capability for listings that are not checkout goods.
