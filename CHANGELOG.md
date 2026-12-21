# Changelog

## v0.1 draft, published for public review (20 December 2026)

First public draft: Core and Records, Listings, and Businesses.

### Added

- JSON Schemas (draft 2020-12) in `schemas/0.1/` for manifest, feed, listing, event, event write, record read, resolve request and response, link status, public skeleton, lead, quote request and business profile.
- Valid examples in `examples/` and negative tests in `tests/invalid/`, checked by `scripts/validate.py` in CI.
- Website build (`scripts/build_site.py`) publishing the specification to objectrecordprotocol.org.
- The manifesto (`docs/manifesto.md`), translated from the Finnish original.
- Bindings v0.1 in `spec/bindings/`: MCP (the tools `search`, `get_listing`, `ask_listing`, `contact_seller` with `lines` for quote requests, `book`, saved searches; consent; delivery status; action links; server instructions), Poppy (a seller's door on its own domain, the `objectrecordprotocol.org/orp` extension entry, contact and booking approved by the buyer through Poppy operations), UCP (products as a catalog, extra fields in `metadata["objectrecordprotocol.org/orp"]`) and ACP (products as a search feed). Schema `poppy-extension`. Listings 11 links to them and describes MCP, UCP and ACP as they are bound; the MCP tool for questions is `ask_listing`, distinct from the action `ask`.
- Businesses: open question 8 on trust lists, which section 5 already referred to.
- Core 2.1: two kinds of object, individuals (identity, state and record) and catalogue products (GTIN or SKU, state, no record), and the rule that a business is a party, not an object. Stated the same in Businesses 1.
- Core 3.2: a GTIN names a product type and may be published; the no-publishing rule applies to identifiers of individuals.
- Core 3.5: relation `instance_of` [v0.2] from an individual to its catalogue product.
- Core 3.2 and 4.3: resolved a conflict. The public skeleton's `anchors` may carry only public identifiers of buildings and real property; identifiers of shares, apartments, vehicles, boats and serial-numbered items never appear there.
- Businesses 3.1 and 11: resolved a conflict. Section 11 required a verification for `name` and `status`, but the profile had no place for one. The profile now has `verification.name` and `verification.status`.

### Aligned with implemented decisions

- Listings 5.1 and 5.3, from the implemented validator: images may carry `role` and `alt`; `attributes` and `color` (`base` from a colour list, `name` in the seller's words); `service_history` adds `stated`; `vehicle_type`, with light vehicles exempt from the `mileage_km` and `fuel` minimum; the boat minimum is `make`, `model` and `year`, with `boat_type`, `hull_material` and `engines` defined; `renovations_statement` for real estate; a public price of 0 is rejected. Schema and examples updated.
- Listings 5.2: the field is `state` only; the `status` alias is removed. A listing that lists an action its state does not allow is invalid; an index drops the action (Core 3.6 rule 3).
- Listings 6.5: one quote request shape. Lines name a product by `listing_id` or `sku`, with `qty` as a number, an optional `unit` and the buyer's words in `note`; one seller per request; new codes `unknown_listing` and `other_seller`. The MCP binding delivers `contact_seller` with `lines` in this shape.
- Listings 8.2–8.5, from the implemented index: `fields`, `explain` and the `price_rating` sort; the parts of `guide` defined (`refinements` with `options`, `nearest` with `misses`, `missing` with `share` and `tool`); `display.price_rating_note`; `meta.took_ms`. New schemas `search-request` and `search-response`.
- Listings 3.1: one block per role is now a rule (rule 4); a listing source's fields never appear at the top level of the manifest. `action_links` (URL templates per action, including `quote_basket`) replaces `basket_link` (rule 5, 6.5).

### Changed (editorial, no change to the protocol)

- Listings: section 9a renumbered to 10; Bindings, Conformance and Open questions are now 11, 12 and 13. References updated in Listings and Businesses.
- Core 3.6: the `sold` row points to transfer in 4.11 (was 4.10).
- Listings 3.1 rule 4 and Businesses: references to a "trust layers" section that does not exist in Core replaced by the relevant open questions.
- Businesses: status legend now defines `[v0.1 optional]` and `[v0.3]`.
- Cross-references between modules are links.
- Listings 11: the Poppy binding names the Personal Agent Protocol 1.0, links to it, and uses its terms (the `operations` extension, session, approval).
- Removed references to internal working documents and named implementations, so that the specification stands on its own.
