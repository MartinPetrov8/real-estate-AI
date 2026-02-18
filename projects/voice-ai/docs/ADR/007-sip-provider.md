# ADR-007: SIP Provider for Bulgarian Phone Numbers

**Date:** 2026-02-18  
**Status:** Accepted

---

## DECISION
Use **Zadarma** as the primary SIP provider for Bulgarian phone numbers, with **DIDLogic** as fallback.

---

## CONTEXT
We need Bulgarian phone numbers (+359 2 XXX XXXX for Sofia, +359 XX XXX XXXX for other cities) that:
- Route inbound calls to our FreeSWITCH server via SIP
- Support standard codecs (G.711, preferably Opus)
- Are affordable for small businesses (€3-10/month per number)
- Don't require complex legal setup (no telecom license needed)

Bulgarian market context:
- Most VoIP providers target enterprises (expensive, high minimums)
- Few providers offer SIP trunking (most are app-only like Viber for Business)
- Call forwarding from regular mobile numbers is expensive (~€0.10/min)

---

## OPTIONS

### Option 1: Zadarma — **CHOSEN**
**Type:** International VoIP provider with Bulgarian presence

**Pros:**
- **Bulgarian numbers available:** Sofia (+359 2), Plovdiv (+359 32), Varna (+359 52)
- **SIP trunking:** Native support, well-documented
- **Affordable:** €3-5/month per number, €0.015/min inbound
- **FreeSWITCH compatibility:** Official guide exists
- **No contracts:** Pay-as-you-go, cancel anytime
- **API:** Can provision numbers programmatically
- **Good uptime:** 99.5%+ reported by users
- **Support:** English + Russian (not Bulgarian, but acceptable)

**Cons:**
- Not a Bulgarian company (based in UK/Russia)
- Support is email-only (no phone support, ironic)
- Bulgarian number stock can be limited (may need to request)

**Pricing:**
- Number rental: €3-5/month
- Inbound: €0.015/min
- Outbound (if needed later): €0.02/min

**Cost per business (300 min/month inbound):**
- Rental: €5
- Usage: 300 × €0.015 = €4.50
- **Total: ~€10/month**

**Verdict:** Best balance of availability, price, and compatibility.

---

### Option 2: DIDLogic
**Type:** International DID (Direct Inward Dialing) provider

**Pros:**
- **Bulgarian numbers available:** Sofia, regional cities
- **SIP trunking:** Yes
- **Competitive pricing:** $2.50-4/month per number
- **Good documentation:** Clear setup guides
- **API available:** Provisioning, CDR records

**Cons:**
- Fewer Bulgarian number options than Zadarma
- Less well-known (smaller company, higher risk)

**Pricing:**
- Number rental: $2.50-4/month (~€2.30-3.70)
- Inbound: $0.012/min (~€0.011/min)
- **Total cost/business: ~€7/month** (slightly cheaper than Zadarma)

**Verdict:** Good fallback if Zadarma runs out of numbers.

---

### Option 3: FlyNumber
**Type:** Virtual phone number provider

**Pros:**
- Bulgarian numbers available
- Simple web interface
- Call forwarding to SIP

**Cons:**
- **More expensive:** $10-15/month per number
- Less focus on SIP trunking (more on forwarding)
- No API for programmatic provisioning

**Verdict:** Too expensive for Phase 1 margins.

---

### Option 4: Vivacom / A1 / Yettel (Bulgarian Carriers)
**Type:** Traditional Bulgarian telecom operators

**Pros:**
- Local presence, Bulgarian support
- Highest trust from customers (recognized brands)

**Cons:**
- **Enterprise-only:** Require business contracts, minimum commitments
- **No SIP trunking:** Would need PRI lines or proprietary gateways
- **Expensive:** €50-100/month setup, €20+/month per line
- **Slow provisioning:** Days to weeks for new numbers

**Verdict:** Not viable for MVP. Consider for Phase 3 if enterprises demand local carrier.

---

### Option 5: Twilio
**Type:** Global CPaaS provider

**Pros:**
- Best API/developer experience
- Excellent documentation
- Reliable (99.95% uptime)

**Cons:**
- **No Bulgarian numbers:** Twilio doesn't offer +359 numbers
- Would need workaround (buy US/UK number, forward to Bulgarian)

**Verdict:** Not an option (no Bulgarian numbers).

---

### Option 6: Vonage (formerly Nexmo)
**Type:** Global CPaaS provider

**Pros:**
- Good API

**Cons:**
- **No Bulgarian numbers**

**Verdict:** Same as Twilio — not an option.

---

## CHOSEN
**Primary: Zadarma**  
**Fallback: DIDLogic**

### Why Zadarma wins:
1. **Bulgarian number availability:** Sofia + regional cities
2. **SIP compatibility:** FreeSWITCH guide exists
3. **Price:** €10/month per business (fits our margins)
4. **API:** Can automate number provisioning
5. **No contracts:** Easy to test, easy to scale

### DIDLogic as fallback:
- Slightly cheaper (~€7/month vs €10)
- Use if Zadarma runs out of Sofia numbers
- Similar SIP setup

---

## CONSEQUENCES

### Positive:
- Low cost per business (€10/month leaves room for 80% margin)
- Can provision numbers via API (automated onboarding)
- No telecom license needed (Zadarma handles compliance)

### Negative:
- Foreign provider (not Bulgarian company — but legal)
- Email-only support (if SIP issues arise, slower resolution)
- Number availability risk (if Zadarma runs out of +359 2 numbers)

### Mitigation:
- Monitor Zadarma uptime (set up external SIP ping)
- Keep DIDLogic credentials ready (can switch in <1 day)
- Document SIP setup process (reduce dependency on Zadarma support)

---

## IMPLEMENTATION NOTES

### Zadarma SIP Configuration

**File:** `freeswitch/sip_profiles/external/zadarma.xml`

```xml
<gateway name="zadarma">
  <param name="username" value="YOUR_ZADARMA_SIP_ID"/>
  <param name="password" value="YOUR_ZADARMA_SIP_PASSWORD"/>
  <param name="realm" value="sip.zadarma.com"/>
  <param name="proxy" value="sip.zadarma.com"/>
  <param name="register" value="true"/>
  <param name="register-transport" value="udp"/>
  <param name="expire-seconds" value="3600"/>
  <param name="retry-seconds" value="30"/>
</gateway>
```

### Provisioning Flow (via API)

1. **Business signs up** on dashboard
2. **Call Zadarma API:** `POST /v1/numbers/buy`
   ```json
   {
     "country": "BG",
     "city": "Sofia",
     "quantity": 1
   }
   ```
3. **Zadarma returns:** `{"number": "+359 2 XXX XXXX", "sip_id": "123456"}`
4. **Store in DB:** Insert into `phone_numbers` table
5. **Configure FreeSWITCH:** Add gateway config, reload SIP profiles
6. **Test:** Send test call, verify orchestrator receives event

### Cost Tracking

Store provider costs in `calls` table for margin analysis:

```sql
-- Add to calls table
provider_cost_eur DECIMAL(10, 4);  -- Zadarma charges

-- Calculate margin per call
SELECT 
  AVG(total_cost_eur) as avg_cost,
  AVG(provider_cost_eur) as avg_provider,
  AVG(total_cost_eur - provider_cost_eur) as avg_margin
FROM calls
WHERE business_id = '...';
```

---

## NUMBER POOLING STRATEGY

### Phase 1 (50 businesses):
- **Dedicated number per business** (no sharing)
- Business keeps number even if they cancel (grace period)

### Phase 2 (500+ businesses):
- Consider shared pools for inactive businesses
- DID rotation (assign number on first call, release after cancellation)

### Why dedicated for Phase 1:
- Simpler (1:1 mapping, no routing logic)
- Better UX (business can print number on cards)
- Affordable at 50× €5/month = €250/month cost

---

## NUMBER PORTABILITY

Can businesses bring their own numbers?

**Short answer:** Not in Phase 1.

**Why:**
- Bulgarian number portability requires telecom license
- Process takes 2-4 weeks
- Not worth complexity for MVP

**Phase 3+:** Partner with a Bulgarian carrier for porting.

---

## LEGAL / COMPLIANCE

### Call Recording Consent (Bulgaria):
- EU GDPR applies (Bulgaria is EU member)
- Must inform caller that call is recorded
- Greeting script: *"Това обаждане се записва за качество на обслужването."* (This call is recorded for quality assurance.)

### Data Retention:
- Call logs: Keep for accounting (7 years in Bulgaria for businesses)
- Recordings: Delete after 90 days (unless business owner requests longer)

### Zadarma compliance:
- They handle telecom licensing in Bulgaria
- We're just a customer (no license needed)

---

## MONITORING

### Health checks:
- **SIP registration status:** Check every 5 minutes
- **Inbound call test:** Send test call weekly
- **Latency monitoring:** Track RTP quality metrics

### Alerts:
- SIP registration failed for >10 minutes → Alert ops
- Call quality drops (jitter >50ms, packet loss >5%) → Log, investigate

---

## COST PROJECTIONS

### Phase 1 (50 businesses):
- 50 numbers × €5/month = €250/month rental
- ~15,000 minutes/month × €0.015 = €225/month usage
- **Total: €475/month**

**Revenue:** 50 × €49 = €2,450/month  
**SIP cost:** €475  
**Other costs (LLM, TTS):** ~€500  
**Gross profit:** €1,475 (~60% margin)

### Phase 2 (500 businesses):
- €4,750/month SIP costs
- €24,500/month revenue
- **Still 60%+ margin** (good for SaaS)

---

## ALTERNATIVES IF THIS FAILS

### If Zadarma becomes unreliable:
1. **Switch to DIDLogic** (1-day migration)
2. **Add second provider** for redundancy (50% on Zadarma, 50% on DIDLogic)
3. **Partner with Bulgarian carrier** (Vivacom, A1) for enterprise tier

### If Bulgarian numbers run out:
- Use adjacent countries' numbers (Romania, Serbia) — not ideal but possible
- Offer call forwarding from customer's existing number (less elegant)

---

## REFERENCES
- Zadarma pricing: https://zadarma.com/en/numbers/bulgaria/
- Zadarma FreeSWITCH guide: https://zadarma.com/en/support/instructions/freeswitch/
- DIDLogic: https://www.didlogic.com/
- Bulgarian telecom regulations: https://www.crc.bg/ (Communications Regulation Commission)
