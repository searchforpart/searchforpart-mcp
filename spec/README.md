# Specifications

| File | Status |
|---|---|
| `part-result-schema.json` | **Live.** JSON Schema for what the part tools return today |
| `correlation-id-contract.yaml` | **Live.** How the optional tracing header behaves |
| `parts-pricing-range.jsonld` | **Draft format.** Not returned by the MCP server yet |

## Price options (draft)

A part can have up to three kinds of offer. The draft gives each one its own `Offer` with a `UnitPriceSpecification`:

| `category` | Meaning |
|---|---|
| `oem-dealer` | The equipment maker's own part |
| `us-aftermarket` | New aftermarket part, shipped from a US warehouse |
| `shipped-import` | New aftermarket part, shipped from abroad |

- One price: use `price`. A range: use `minPrice` and `maxPrice`, only when both ends come from real offers.
- `validFrom` is the day the price was checked. `deliveryLeadTime` is in business days.
- A core charge is a second price specification named `Core charge`, only when the listing states one.
- **No source, no offer.** Leave a kind out when nobody has quoted it. Never estimate a dealer price.

The example file has one offer because one is all SearchForPart lists for that part. Its price was read on
2026-12-29: ask the server for the current one.
