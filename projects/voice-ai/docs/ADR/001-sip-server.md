# ADR-001: SIP Server Choice

**Date:** 2026-02-18  
**Status:** Accepted

---

## DECISION
Use **FreeSWITCH** as the SIP server for handling telephony.

---

## CONTEXT
We need a SIP server to:
- Register with SIP providers (Zadarma) for Bulgarian phone numbers
- Route inbound calls to our AI orchestrator
- Handle RTP audio streams (receive caller audio, play AI responses)
- Provide programmatic control via API (answer, play audio, hangup)

The SIP server is the critical bridge between traditional telephony and our AI pipeline.

---

## OPTIONS

### Option 1: FreeSWITCH
**Pros:**
- Modern codebase (C++, active development)
- Event Socket Layer (ESL) provides clean API for external control
- Excellent audio codec support (G.711, Opus, etc.)
- Lower resource usage than Asterisk (important for VPS deployment)
- Better documentation for programmatic control
- Active community, extensive modules

**Cons:**
- Smaller community than Asterisk (but growing)
- Steeper learning curve for XML-based configuration
- Less Bulgarian-specific documentation

**Cost:** Free (MPL 1.1 license)

---

### Option 2: Asterisk
**Pros:**
- Huge community, mature (20+ years old)
- Tons of Bulgarian VoIP provider guides
- AGI (Asterisk Gateway Interface) for external control
- Very stable for traditional PBX use cases

**Cons:**
- Older codebase (more legacy baggage)
- AGI is less modern than FreeSWITCH ESL
- Higher resource usage (memory + CPU)
- Configuration via dialplan files is clunkier

**Cost:** Free (GPL)

---

### Option 3: Kamailio
**Pros:**
- Very lightweight (designed for high-scale SIP routing)
- Best performance for pure SIP proxy scenarios

**Cons:**
- Does NOT handle media (RTP) by default — would need separate media server
- Overkill for our use case (we're not routing thousands of concurrent calls)
- More complex architecture (SIP proxy + media server)

**Cost:** Free (GPL)

---

### Option 4: Twilio Programmable Voice (SaaS)
**Pros:**
- Zero infrastructure (fully managed)
- Simple REST API
- Excellent uptime

**Cons:**
- No Bulgarian phone number support (US/UK/major markets only)
- Higher cost (~$0.013/min inbound + $0.085/min outbound)
- Vendor lock-in

**Cost:** $0.10-0.15 per call (vs ~€0.02 with Zadarma + self-hosted)

---

## CHOSEN
**FreeSWITCH** — Best balance of modern API, performance, and control.

### Why FreeSWITCH wins:
1. **ESL (Event Socket Layer):** Clean, modern API for Node.js integration. We can control calls programmatically without brittle dialplan hacks.
   
2. **Performance:** Lower memory footprint than Asterisk (~100-200MB vs 300-500MB). Critical for running on a single VPS alongside PostgreSQL, Whisper, and the orchestrator.

3. **Active development:** FreeSWITCH 1.10+ has better WebRTC support (future-proofing for browser-based calls).

4. **Audio quality:** Built-in jitter buffer and packet loss concealment for VoIP calls.

5. **Bulgarian provider compatibility:** Zadarma officially supports FreeSWITCH (SIP registration tested).

---

## CONSEQUENCES

### Positive:
- Clean Node.js integration via `esl` library
- Easy to park calls and take control from orchestrator
- Can scale to 50-100 concurrent calls on a single instance
- Built-in call recording (useful for debugging + compliance)

### Negative:
- Team must learn FreeSWITCH XML configuration (dialplan, SIP profiles)
- Smaller Bulgarian community (fewer local tutorials)
- Debugging SIP issues requires Wireshark + understanding SIP protocol

### Mitigation:
- Use minimal FreeSWITCH config (just park calls, orchestrator does the rest)
- Keep detailed notes in `/freeswitch/README.md`
- Set up structured logging for SIP events (ESL logging → Winston)

---

## IMPLEMENTATION NOTES

### FreeSWITCH Setup:
1. Install via Docker (`drachtio/freeswitch` image) for development
2. Production: Compile from source on Hetzner VPS (better performance)
3. Minimal modules loaded (no video, no conferencing — just SIP + RTP)

### ESL Integration:
```typescript
import { Connection } from 'esl';

const conn = new Connection('localhost', 8021, 'ClueCon', () => {
  conn.api('originate sofia/external/...');
});

conn.on('esl::event::CHANNEL_ANSWER', (event) => {
  const callId = event.getHeader('Unique-ID');
  orchestrator.handleInboundCall(callId);
});
```

### Key Config Files:
- `dialplan/default.xml` — Route all inbound to `park` application
- `sip_profiles/external.xml` — Zadarma SIP credentials
- `autoload_configs/event_socket.conf.xml` — Enable ESL on port 8021

---

## ALTERNATIVES CONSIDERED IF THIS FAILS
If FreeSWITCH proves too complex:
1. **Switch to Asterisk** (more examples, easier onboarding)
2. **Use Twilio + VoIP provider proxy** (Twilio for media, forward to Bulgarian number)

Neither is ideal, but Asterisk is the fallback.

---

## REFERENCES
- FreeSWITCH docs: https://freeswitch.org/confluence/
- ESL library (Node.js): https://github.com/englercj/node-esl
- Zadarma FreeSWITCH guide: https://zadarma.com/en/support/instructions/freeswitch/
