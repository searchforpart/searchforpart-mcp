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

- `price` is one exact listed number, or empty when there is none. No ranges, no estimates.
- `validFrom` is the day the price was checked. `deliveryLeadTime` is in business days.
- A core charge is a second price specification named `Core charge`, only when the listing states one.
- **No source, no offer.** Leave a kind out when nobody has quoted it. Never estimate a dealer price.

This file is a format example only: it holds no prices. On a real listing `price` is the single number listed for that
part, or empty when there is none. Ask the server for current prices.
