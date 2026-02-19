# Dummy Visa Ticket Business

## Overview
Martin's company has a Bulgarian tour agent license (from Ministry of Tourism) and is building an OTA for dummy visa flight reservations — hold-only PNRs that customers use for visa applications, never ticketed.

## Key Decisions & Findings (2026-02-18/19)

### Duffel API
- **Self-service signup**, no contract needed, devs already in sandbox
- **Pricing:** $3/order + 1% managed content + $2/ancillary
- **ToS PROBLEM:** Section 2.5(j) explicitly prohibits "repeat hold orders without subsequent booking" — this blocks the dummy ticket use case
- **Email sent** to Duffel asking about hold-only pricing and whether $3 applies to non-ticketed holds
- Waiting for their reply — might offer custom terms, or might refuse
- DOB is required in their API (mandatory field for order creation)

### Amadeus Quick-Connect (AQC)
- Received formal offer (Feb 2026): "Offer TICKET ME AQC FEB 2026.pdf"
- **Setup:** €600 one-off (self-setup, no consultancy) — premium consultancy €3,720 if needed
- **Monthly:** €240/month flat AIR fee — covers FSC (full-service carrier) bookings
- LCC tier exists but NOT using it — FSC only (proper airlines for visa credibility)
- FSC bookings = unlimited under the flat monthly fee
- Much cheaper than Duffel for the use case
- REST/JSON API, ~1 month implementation
- Amadeus knows Martin is doing dummy visa tickets — no ToS risk

### Industry Research
- All competitors (dummyticketmaker, dummyflights, bestonwardticket, onwardticket) collect passenger name + DOB — it's industry standard
- DOB needed because embassy verifies PNR matches passport
- Competitors likely use Amadeus/Sabre/Travelport directly, not Duffel
- Pricing in market: $15-25 per dummy ticket

### Passenger Data
- OTA contact details (phone/email) can be the agency's — standard practice
- DOB must be real (customer's) for embassy verification
- Dummy DOB would undermine the product's value proposition

## Current State
- Duffel: email sent, awaiting reply
- Amadeus: slow onboarding, keep pushing in parallel
- Website: not fully operational yet

## Next Steps
- Wait for Duffel response
- Continue Amadeus onboarding
- Collect customer DOB in checkout form (industry standard)
- Consider Sabre/Travelport as backup GDS options
