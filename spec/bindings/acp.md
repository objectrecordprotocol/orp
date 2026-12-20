# ORP Binding: ACP v0.1

**Status:** draft v0.1, published for public review on 20 December 2026. Written from the Agentic Commerce Protocol (beta) as read on 8 December 2026: the product feed schema (file upload, products) and the protocol's release 2026-04-17 (agentic checkout, delegated payment and feed OpenAPI files, changelog), and implemented. Comments and proposals: [GitHub issues](https://github.com/objectrecordprotocol/orp/issues).

**Licence:** specification [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), reference code [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0).

> ORP stays its own protocol. ACP is one way to deliver ORP listings, beside MCP, Poppy ([Poppy binding](poppy.md)) and UCP ([UCP binding](ucp.md)). ACP's feed has less room than ORP, and this binding says what is lost (Listings 11).

The key words MUST, MUST NOT, SHOULD and MAY are used as in RFC 2119.

---

## 1. What fits

| ORP listing | In ACP | Why |
| --- | --- | --- |
| `product` with a public price above zero, a brand, an image and a seller name | Yes, one feed row | The feed is one row per purchasable item, and `brand`, `image_url`, `seller_name` and `price` are required |
| `product` without one of those | Left out, counted by reason | A required field is never filled with a guess (Listings 5.4 rule 3) |
| `vehicle`, `boat`, `real_estate` | No | ACP has no viewing, test drive or contact, and renovations, inspections and provenance have no field |
| `silent` | Never | Silent listings stay pseudonymous (Core 3.6, Listings 9 rule 2) |

## 2. The feed

- **Format:** the product feed file format, JSON Lines, one object per row, UTF-8, a full snapshot each time.
- **Where:** a URL on the seller's domain, or on a service that publishes on the seller's behalf (Listings 2), for example `https://feeds.example/{source}/acp/products.jsonl`, written from the seller's ORP feed. The seller gives this address as the hosted feed URL to the agent platform. The feed belongs to the seller, as the ORP feed does.
- **Left-out listings** are counted by reason (`no_public_price`, `missing_brand`, `missing_image`, `missing_seller`), so that the seller can see what to fix.
- **Search only.** Every row has `is_eligible_search: true` and `is_eligible_checkout: false`. Checkout needs a separately enabled integration, a payment provider and the seller as merchant of record. It belongs to the seller's own commerce platform, never to a service that publishes the feed for the seller.
- **Country:** `target_countries` and `store_country` are the seller's country (ISO 3166-1 alpha-2).
- ACP's Feed API (push, integer minor units) is not used: it is described as unreleased and differs from the file format.

## 3. Mapping

| ACP field | From ORP |
| --- | --- |
| `item_id` | The listing id |
| `title` | `title`, at most 150 characters |
| `description` | Written from the listing's fields, as in the [UCP binding](ucp.md) section 4. Seller free text is not copied |
| `url` | `source_url`, the seller's own page |
| `brand` | `brand`. Required: without it the listing is left out |
| `seller_name` | `seller.name` |
| `seller_url` | The origin of `source_url` |
| `image_url`, `additional_image_urls` | `images`: the first, then up to nine more |
| `availability` | `for_sale` → `in_stock`; `coming_soon` → `pre_order`; `reserved` → `out_of_stock` |
| `price` | `"<amount with two decimals> <CURRENCY>"`, e.g. `"2490.00 EUR"` |
| `condition` | `condition` (`new`, `used`) |
| `gtin` | `gtin`, when it has 8, 12, 13 or 14 digits |
| `mpn` | `mpn` where present |
| `color`, `size` | Colour and size fields where present |
| `is_eligible_search`, `is_eligible_checkout` | `true`, `false` |

**Not carried** (no field in ACP): `provenance`, `unit` and `pack_size` beyond the description, ORP `actions`, and other profile fields beyond the description. ACP's feed has no free metadata object, so unlike UCP these stay only in ORP. An agent that needs them reads the ORP feed.

## 4. Open questions

1. **Countries.** As agent platforms open markets beyond their first ones, whether rows for other countries are accepted as they are.
2. **Checkout.** If a seller's platform implements ACP checkout, whether rows may carry `is_eligible_checkout: true` with the seller's `seller_privacy_policy` and `seller_tos`, the checkout itself staying with the seller.
3. **Product categories.** `product_category` as a path from ORP categories.
4. **Pack products.** Whether a pack price should be sent as a unit price, or kept per pack with the size in the title.
