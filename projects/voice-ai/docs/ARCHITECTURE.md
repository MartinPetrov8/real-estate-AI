# VoiceAI — System Architecture (Phase 1)

**Goal:** Handle inbound calls in Bulgarian for SMBs using ElevenLabs API for TTS (self-hosted TTS in Phase 2).

---

## High-Level Architecture

```
┌─────────────┐
│   Caller    │
│  (Patient)  │
└──────┬──────┘
       │ Calls business number
       ↓
┌──────────────────────┐
│  SIP Provider        │
│  (Zadarma)           │ ← Bulgarian phone numbers
│  +359 2 XXX XXXX    │
└──────┬───────────────┘
       │ SIP/RTP
       ↓
┌──────────────────────┐
│  FreeSWITCH          │ ← SIP server (call routing + media handling)
│  (VoIP Gateway)      │
└──────┬───────────────┘
       │ Audio stream (RTP) + Events (ESL)
       ↓
┌──────────────────────┐
│  Call Orchestrator   │ ← Node.js service (main brain)
│  (Node.js + TS)      │
└─┬────┬────┬────┬─────┘
  │    │    │    │
  │    │    │    └──→ PostgreSQL (calls, messages, appointments, FAQs)
  │    │    │
  │    │    └──→ Google Calendar API (appointment booking)
  │    │
  │    └──→ Telegram Bot API (notifications)
  │
  ↓
┌──────────────────────┐
│  AI Pipeline         │
└─┬────┬────┬──────────┘
  │    │    │
  │    │    └──→ ElevenLabs API (Bulgarian TTS)
  │    │
  │    └──→ OpenAI API (GPT-4o-mini for conversation LLM)
  │
  └──→ Whisper STT (self-hosted on same VPS)
       (faster-whisper, quantized model)


┌──────────────────────┐
│  Dashboard (Web)     │ ← Business owner UI
│  Next.js + React     │
└──────┬───────────────┘
       │ HTTPS
       ↓
┌──────────────────────┐
│  API Server          │ ← REST API (same Node.js app as orchestrator)
│  (Express.js)        │
└──────┬───────────────┘
       │
       └──→ PostgreSQL
```

---

## Component Breakdown

### 1. SIP Provider (Zadarma)

**What:** Third-party service providing Bulgarian phone numbers and SIP trunking.

**Technology:** Zadarma API + SIP registration  
**File location:** `server/src/services/zadarma.ts` (API client)  
**Configuration:** `server/config/sip.json` (credentials, numbers)

**Input:**  
- Inbound SIP INVITE (when caller dials the business number)
- Outbound SIP registration from FreeSWITCH

**Output:**  
- SIP signaling to FreeSWITCH
- RTP audio stream (G.711 codec, 8kHz)

**Error handling:**  
- SIP registration failure → Retry every 30s, alert if down >5min
- Call rejected → Log + increment error counter, fallback to voicemail if >3 consecutive failures

**WHY Zadarma:**  
- One of few providers with Bulgarian (+359) numbers
- SIP trunking support (not just app-based)
- Affordable (€3-5/month per number)
- No setup fees

**Alternative:** DIDLogic, FlyNumber (see ADR-007)

---

### 2. FreeSWITCH (SIP Server)

**What:** Open-source telephony platform. Handles SIP registration, call routing, audio transcoding, and media streaming.

**Technology:** FreeSWITCH 1.10+ (C/C++)  
**File location:** `/etc/freeswitch/` (config), `server/src/services/freeswitch.ts` (ESL client)  
**Port:** 5060 (SIP), 5080 (SIP TLS), 8021 (ESL - Event Socket Layer)

**Input:**  
- Inbound SIP calls from Zadarma
- Commands from Call Orchestrator via ESL (answer, play audio, hangup)

**Output:**  
- Audio stream (RTP) → Call Orchestrator
- Call events via ESL → Call Orchestrator (ringing, answered, dtmf, hangup)

**Configuration:**  
```xml
<!-- dialplan/default.xml -->
<extension name="inbound_ai">
  <condition field="destination_number" expression="^(\d+)$">
    <action application="park"/>  <!-- Hold call, orchestrator takes over -->
  </condition>
</extension>
```

**Error handling:**  
- SIP registration failure → Retry, alert ops
- Audio codec mismatch → Transcode to G.711
- Network jitter/packet loss → Enable jitter buffer, log quality metrics

**WHY FreeSWITCH:**  
- More modern than Asterisk (better performance, cleaner API)
- ESL (Event Socket Layer) allows full control from Node.js
- Built-in audio transcoding
- Active community, good Bulgarian language support for prompts

**Alternative:** Asterisk (see ADR-001)

---

### 3. Call Orchestrator (Node.js Service)

**What:** The main brain. Coordinates the entire call flow from pickup to hangup.

**Technology:** Node.js 20+, TypeScript, `esl` library (FreeSWITCH control)  
**File location:** `server/src/orchestrator/` (main loop), `server/src/services/` (AI integrations)

**Call Flow (Step-by-Step):**

1. **Call arrives** → FreeSWITCH sends ESL event → Orchestrator receives
2. **Lookup business** by `destination_number` (phone_numbers table)
3. **Create call record** in PostgreSQL (status: 'in_progress')
4. **Answer call** via ESL, play greeting (pre-recorded or TTS)
5. **Start listening loop:**
   - Wait for caller to speak (VAD - Voice Activity Detection via FreeSWITCH)
   - When speech detected:
     - **Stop recording** audio chunk
     - **Send to Whisper STT** → get transcript
     - **Log call_event** (type: 'caller_speech', transcript)
     - **Send transcript to LLM** with business context (FAQs, calendar availability)
     - **LLM returns:** intent + response text
     - **Log call_event** (type: 'ai_response', response_text, intent)
     - **Send response to TTS** (ElevenLabs) → get audio file URL
     - **Play audio** via FreeSWITCH
   - Repeat until:
     - Call ends (hangup)
     - Intent requires side effect (booking, message)
6. **Handle side effects:**
   - **Appointment booking:** Create appointment record + add to Google Calendar
   - **Message taking:** Create message record + send Telegram notification
   - **FAQ answer:** Just log, no side effect
7. **Hangup** → Update call record (ended_at, duration, outcome, total_cost)

**Input:**  
- ESL events from FreeSWITCH
- Audio chunks (8kHz PCM, via RTP stream)
- Business config from PostgreSQL

**Output:**  
- ESL commands to FreeSWITCH (answer, play, hangup)
- Database writes (calls, call_events, messages, appointments)
- API calls to Whisper, LLM, TTS
- Notifications via Telegram

**Error handling:**  
| Error | Action |
|-------|--------|
| STT failure (Whisper timeout) | Retry 2x, then play "Моля повторете" (Please repeat) |
| LLM timeout | Fallback to canned response "Моля изчакайте..." (Please wait) |
| TTS failure | Fallback to pre-recorded audio or transfer to voicemail |
| Calendar API down | Take message instead of booking |
| Database write fails | Log to file, retry async, alert ops |

**Latency budget:**  
- VAD (silence detection): ~500ms
- STT (Whisper): ~300-800ms (depends on speech length)
- LLM (GPT-4o-mini): ~500-1500ms
- TTS (ElevenLabs): ~400-800ms
- **Total: 1.7-3.6s** (target <2s average)

**WHY Node.js:**  
- Async I/O perfect for orchestrating multiple API calls
- Large ecosystem (ESL, PostgreSQL, REST clients)
- Same language as dashboard backend → code reuse

---

### 4. Whisper STT (Self-Hosted)

**What:** Speech-to-text engine for Bulgarian transcription.

**Technology:** `faster-whisper` (Python), `whisper-medium` model, int8 quantization  
**File location:** `ai/whisper-service/` (Python FastAPI service)  
**API:** `POST /transcribe` (audio file → text)

**Input:**  
- Audio file (WAV, 8kHz or 16kHz, mono)
- Language hint: `bg` (Bulgarian)

**Output:**  
- JSON: `{"text": "Здравейте, искам да запиша час за зъболекар", "confidence": 0.92}`

**Error handling:**  
- Audio too short (<0.5s) → Return empty transcript, log warning
- Whisper crash → Restart service, return error to orchestrator
- Low confidence (<0.6) → Flag in call_events for review

**Performance:**  
- Medium model: ~300-800ms per 5s audio chunk on CPU (8 cores)
- GPU (if available): ~100-300ms

**WHY self-hosted Whisper:**  
- Free (no API costs)
- Bulgarian support is excellent (Whisper v3 trained on Bulgarian data)
- Low latency with quantized medium model
- Privacy (no data leaves our server)

**Alternative:** Google Cloud STT, Azure STT (see ADR-003)

**Deployment:**  
```dockerfile
FROM python:3.11-slim
RUN pip install faster-whisper fastapi uvicorn
COPY whisper-service/ /app
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
```

---

### 5. LLM (GPT-4o-mini or Claude Haiku)

**What:** Conversation intelligence. Understands caller intent, generates natural responses, decides actions.

**Technology:** OpenAI API (GPT-4o-mini) or Anthropic API (Claude Haiku)  
**File location:** `server/src/services/llm.ts`  
**API:** Chat completions endpoint

**Input (System Prompt):**  
```
You are a helpful Bulgarian-language AI assistant for [Business Name].

Business info:
- Name: Дентална Клиника "Осмивка"
- Hours: Mon-Fri 9-18
- Services: Cleaning (80 лв), Filling (150 лв), Whitening (200 лв)

FAQs:
[Loaded from faq_entries table]

Calendar availability (next 7 days):
[Loaded from Google Calendar API]

Your job:
1. Understand what the caller wants (appointment, question, message)
2. Answer FAQs naturally in Bulgarian
3. Book appointments if requested and slots are available
4. Take messages if you can't help

Respond in JSON:
{
  "intent": "appointment" | "faq" | "message" | "unknown",
  "response": "Разбирам. Искате час за почистване. Свободни часове имаме утре в 10 или 14 часа. Кой ви устройва?",
  "action": {
    "type": "offer_slots" | "confirm_booking" | "record_message" | null,
    "data": {...}
  }
}
```

**User Message:**  
```
[Conversation history]
Caller: "Здравейте, искам да запиша час за почистване"
```

**Output Example:**  
```json
{
  "intent": "appointment",
  "response": "Разбирам. Искате час за почистване на зъби. Имаме свободни часове утре в 10 и 14 часа, и вдругиден в 11 часа. Кой ви устройва?",
  "action": {
    "type": "offer_slots",
    "data": {
      "service": "cleaning",
      "slots": [
        {"date": "2026-02-19", "time": "10:00"},
        {"date": "2026-02-19", "time": "14:00"},
        {"date": "2026-02-20", "time": "11:00"}
      ]
    }
  }
}
```

**Error handling:**  
- Timeout (>5s) → Retry with shorter context
- Invalid JSON → Parse with regex fallback, extract just response text
- Rate limit → Queue request, play "Моля изчакайте" to caller

**Cost tracking:**  
- Log tokens per request (prompt + completion)
- Store in `calls.total_cost_eur` for margin analysis

**WHY GPT-4o-mini / Claude Haiku:**  
- Both excel at Bulgarian language understanding
- Fast (500-1500ms latency)
- Affordable (~$0.15-0.75 per 1000 input tokens)
- Structured output support (JSON mode)

**Alternative:** Llama 3.1 70B (self-hosted on GPU, see ADR-004)

---

### 6. ElevenLabs TTS (Phase 1)

**What:** Text-to-speech API for natural Bulgarian voice.

**Technology:** ElevenLabs API (Eleven Multilingual v2)  
**File location:** `server/src/services/tts.ts`  
**API:** `POST /v1/text-to-speech/{voice_id}`

**Input:**  
```json
{
  "text": "Разбирам. Искате час за почистване на зъби.",
  "model_id": "eleven_multilingual_v2",
  "voice_settings": {
    "stability": 0.5,
    "similarity_boost": 0.75
  }
}
```

**Output:**  
- MP3 audio file (base64 or binary stream)

**Voice Selection:**  
- Use pre-made Bulgarian voice from ElevenLabs library
- Test multiple voices during onboarding, let business owner choose
- Store `voice_id` in `businesses` table

**Error handling:**  
- API timeout → Retry 2x, then fallback to pre-recorded audio
- Rate limit → Queue, play hold music to caller
- Cost quota exceeded → Alert ops, pause new calls

**Performance:**  
- Latency: ~400-800ms for 20-30 words
- Streaming support: Yes (return audio as it's generated)

**WHY ElevenLabs (Phase 1):**  
- Best Bulgarian TTS quality on the market
- No upfront training needed
- Fast time-to-market

**Phase 2 migration:** Replace with self-hosted TTS (OpenAudio S1-mini fine-tuned on Bulgarian data)

**Cost:**  
- Starter plan: $5/month (30,000 characters)
- Creator plan: $22/month (100,000 characters)
- ~50-100 characters per response = 600-1000 responses/month on Starter

---

### 7. PostgreSQL Database

**What:** Persistent storage for all business data.

**Technology:** PostgreSQL 15+  
**File location:** `server/migrations/` (schema), `server/src/db/` (queries)  
**Access:** `pg` library (Node.js)

**Schema:** See `DATA_MODEL.md`

**Key tables:**  
- `businesses`, `users`, `phone_numbers` → Configuration
- `calls`, `call_events` → Call tracking
- `messages`, `appointments` → Side effects
- `faq_entries`, `business_hours` → Knowledge base

**Error handling:**  
- Connection lost → Retry with exponential backoff
- Constraint violation → Log + return 400 to client
- Deadlock → Retry transaction

**Backup strategy:**  
- Daily automated backups via `pg_dump`
- Store in S3-compatible storage (Hetzner Object Storage)
- Retention: 7 daily, 4 weekly, 3 monthly

---

### 8. Google Calendar API

**What:** Integration for appointment booking.

**Technology:** Google Calendar API v3, OAuth 2.0  
**File location:** `server/src/services/calendar.ts`

**Authentication flow:**  
1. Business owner clicks "Connect Google Calendar" in dashboard
2. OAuth flow → authorization code → refresh token
3. Store `refresh_token` (encrypted) in `businesses.calendar_credentials`

**API operations:**  
- **Check availability:** `GET /calendars/{calendarId}/events` (filter by time range)
- **Create event:** `POST /calendars/{calendarId}/events`
- **Update event:** `PATCH /calendars/{calendarId}/events/{eventId}`

**Input (Create Event):**  
```json
{
  "summary": "Почистване на зъби - Иван Петров",
  "start": {"dateTime": "2026-02-19T10:00:00+02:00"},
  "end": {"dateTime": "2026-02-19T11:00:00+02:00"},
  "attendees": [{"email": "ivan@example.com"}],
  "description": "Телефон: +359 88 123 4567\nЗаписано от AI асистент"
}
```

**Output:**  
- `event.id` (store in `appointments.calendar_event_id`)

**Error handling:**  
- OAuth token expired → Refresh token, retry
- Calendar not found → Fallback to built-in calendar (database-only)
- Event conflict → Offer different slots

**WHY Google Calendar:**  
- Most Bulgarian SMBs use Gmail/Google Workspace
- Free API
- Well-documented

**Alternative:** Built-in calendar (just database records, no external sync)

---

### 9. Telegram Bot (Notifications)

**What:** Push notifications to business owner about new messages, appointments, missed calls.

**Technology:** Telegram Bot API  
**File location:** `server/src/services/telegram.ts`

**Setup:**  
1. Business owner starts bot: `/start`
2. Bot responds with link: "Click here to connect your account"
3. User clicks → Web page → Login → Link `telegram_chat_id` to `users` table

**Notification types:**  
- New message: "📩 Ново съобщение от +359 88 XXX XXXX: [message preview]"
- New appointment: "📅 Нов запис: 19.02 в 10:00 - Иван Петров (почистване)"
- Missed call: "📞 Пропуснато обаждане от +359 88 XXX XXXX"

**Error handling:**  
- Chat not found → User blocked bot, disable notifications, log
- API rate limit → Queue messages, send in batches

**WHY Telegram:**  
- Free
- Instant delivery
- Popular in Bulgaria
- No email spam filters

---

### 10. Dashboard (Next.js Web App)

**What:** Business owner UI for viewing calls, messages, appointments, and configuring AI.

**Technology:** Next.js 14 (App Router), React, TailwindCSS  
**File location:** `dashboard/` (separate monorepo package)

**Pages:**  
- `/login` — Authentication
- `/dashboard` — Overview (today's calls, unread messages, upcoming appointments)
- `/calls` — Call log with filters
- `/messages` — Message inbox
- `/appointments` — Appointment calendar
- `/settings` — Business profile, FAQ editor, voice selection
- `/billing` — Subscription management

**API calls:**  
- All via REST API (`/api/*` endpoints served by Express.js)

**Authentication:**  
- JWT tokens (httpOnly cookies)
- Refresh token rotation

**Error handling:**  
- API timeout → Show error toast, retry button
- Unauthorized → Redirect to login
- Network offline → Show offline banner

**WHY Next.js:**  
- Server-side rendering for SEO (landing pages)
- API routes for backend (same codebase)
- Great DX for rapid iteration

---

### 11. API Server (Express.js)

**What:** REST API for dashboard and future integrations.

**Technology:** Express.js, TypeScript  
**File location:** `server/src/api/` (routes)

**See `API.md` for full endpoint documentation.**

---

## Data Flow Examples

### Example 1: Appointment Booking
```
1. Caller: "Искам час за почистване утре в 10"
   ↓
2. FreeSWITCH → audio chunk → Orchestrator
   ↓
3. Whisper STT → "Искам час за почистване утре в 10"
   ↓
4. Orchestrator → Logs call_event (caller_speech)
   ↓
5. Orchestrator → LLM (GPT-4o-mini)
   System prompt: Business FAQs + calendar availability
   User: "Искам час за почистване утре в 10"
   ↓
6. LLM response:
   {
     "intent": "appointment",
     "response": "Отлично! Утре в 10 часа имаме свободен час за почистване. Как се казвате?",
     "action": {"type": "confirm_name", "data": {"service": "cleaning", "time": "2026-02-19T10:00"}}
   }
   ↓
7. Orchestrator → ElevenLabs TTS
   Input: "Отлично! Утре в 10 часа имаме свободен час за почистване. Как се казвате?"
   Output: audio.mp3
   ↓
8. Orchestrator → FreeSWITCH play(audio.mp3)
   ↓
9. Caller hears response
   ↓
10. Caller: "Иван Петров"
    ↓
11. (Repeat STT → LLM → TTS)
    ↓
12. LLM confirms, Orchestrator → Google Calendar API
    Creates event: "Почистване - Иван Петров, 19.02 10:00"
    ↓
13. Orchestrator → PostgreSQL
    INSERT INTO appointments (...)
    ↓
14. Orchestrator → Telegram Bot
    "📅 Нов запис: 19.02 в 10:00 - Иван Петров (почистване)"
    ↓
15. Call ends, update calls table
```

---

### Example 2: FAQ Response
```
1. Caller: "Колко струва избелването?"
   ↓
2. Whisper STT → "Колко струва избелването?"
   ↓
3. LLM (with FAQ context)
   {
     "intent": "faq",
     "response": "Избелването струва 200 лева. Процедурата трае около 1 час.",
     "action": null
   }
   ↓
4. ElevenLabs TTS → audio
   ↓
5. Play to caller
   ↓
6. No side effects (just log call_event)
```

---

## Deployment Architecture

### Hosting (Phase 1: Single VPS)
**Provider:** Hetzner Cloud (Germany or Finland datacenter)  
**Instance:** CPX31 (4 vCPU, 8GB RAM, 160GB SSD) = €14.90/month

**Services on VPS:**
- FreeSWITCH (SIP server)
- PostgreSQL
- Node.js orchestrator + API server
- Whisper STT service (Python FastAPI)
- Nginx (reverse proxy for dashboard + API)

**External services:**
- Zadarma (SIP provider)
- ElevenLabs (TTS API)
- OpenAI / Anthropic (LLM API)
- Google Calendar API
- Telegram Bot API

### Port Mapping
| Service | Internal Port | External Port | Protocol |
|---------|---------------|---------------|----------|
| FreeSWITCH SIP | 5060 | 5060 | UDP |
| FreeSWITCH RTP | 16384-32768 | 16384-32768 | UDP |
| PostgreSQL | 5432 | — | Internal only |
| API Server | 3000 | — | Internal (via Nginx) |
| Dashboard | 3001 | — | Internal (via Nginx) |
| Whisper STT | 8001 | — | Internal only |
| Nginx | 80, 443 | 80, 443 | TCP (HTTPS) |

### Security
- UFW firewall: Allow only 22 (SSH), 80/443 (HTTPS), 5060 (SIP), 16384-32768 (RTP)
- All API keys in environment variables (never in code)
- PostgreSQL credentials encrypted at rest
- SSL/TLS for all external communication

---

## Monitoring & Observability

### Metrics to track:
- Call volume (per business, per day)
- Average call duration
- Intent distribution (appointment vs FAQ vs message)
- STT/LLM/TTS latency (p50, p95, p99)
- Error rates (failed calls, API timeouts)
- Cost per call (LLM + TTS)

### Logging:
- Structured JSON logs (Winston or Pino)
- Log levels: ERROR, WARN, INFO, DEBUG
- Centralized logging (optional: Loki or CloudWatch)

### Alerts:
- FreeSWITCH down → Restart service, alert via Telegram
- Database connection lost → Alert immediately
- API error rate >5% → Alert
- Cost per call >€0.50 → Review (should be ~€0.05-0.15)

---

## Scaling Considerations (Future)

**Phase 2 (500+ businesses):**
- Separate database server (read replicas for dashboard queries)
- Load balancer for orchestrator instances
- Object storage for call recordings (S3/Hetzner)

**Phase 3 (5000+ businesses):**
- Multi-region deployment (Sofia + EU West)
- Kubernetes orchestration
- Self-hosted LLM (GPU cluster for cost savings)
- CDN for dashboard assets

---

## Summary

This architecture prioritizes:
1. **Speed to market** — Use APIs (ElevenLabs, OpenAI) instead of training models
2. **Cost efficiency** — Self-host Whisper, use affordable LLM (GPT-4o-mini)
3. **Reliability** — PostgreSQL for durability, FreeSWITCH battle-tested for telephony
4. **Bulgarian quality** — ElevenLabs best-in-class for Bulgarian TTS

Phase 2 will replace ElevenLabs with self-hosted TTS (OpenAudio S1-mini) for higher margins and competitive moat.
