# VoiceAI — Master Plan

## Vision
Bulgarian-language AI voice assistant platform for SMBs. B2B SaaS. Answer phones, book appointments, take messages.

## Market Gap
Zero competition in Bulgaria for AI voice assistants. ElevenLabs is best paid Bulgarian TTS. No open-source Bulgarian TTS exists yet.

---

## Phase 1: ElevenLabs MVP (Weeks 1-6)

### Product: Call-forwarding AI assistant
- Dentist/salon sets up call forwarding to our VoIP number
- AI answers in Bulgarian, books appointments, takes messages
- Web dashboard for business owner
- Telegram notifications

### Tech Stack
| Component | Technology | Cost |
|-----------|-----------|------|
| VoIP/SIP | FreeSWITCH or Asterisk | Free |
| Bulgarian numbers | Zadarma (~€3-5/mo) | €5/client |
| STT | Whisper (self-hosted) | Free |
| LLM (brain) | GPT-4o-mini or Claude Haiku | ~€2-5/client/mo |
| TTS | ElevenLabs API | ~€5-10/client/mo |
| Calendar | Google Calendar API | Free |
| Dashboard | Next.js + PostgreSQL | €20/mo total |
| Notifications | Telegram Bot API | Free |
| Hosting | Hetzner VPS | €20-40/mo |

### Cost per client: ~€10-15/mo
### Price to client: €49-99/mo
### Margin: 75-85%

### Architecture
```
Patient calls → Carrier forwards → SIP Provider (Zadarma) → FreeSWITCH
  → Whisper STT → LLM (intent + response) → ElevenLabs TTS → Audio back to caller
  → Side effects: Calendar booking / Message storage / Telegram notification
```

### MVP UX (Option A — Call Forwarding)
1. Dentist signs up at voiceai.bg
2. Fills business profile (name, hours, services, prices)
3. Connects Google Calendar or uses built-in
4. Gets dedicated phone number
5. Sets call forwarding on their existing phone
6. AI handles calls — dentist gets notifications

### Sprint Breakdown (TBD — to be detailed when starting)
- Sprint 1: SIP + Whisper STT + ElevenLabs TTS = phone rings, AI answers in Bulgarian
- Sprint 2: Conversation engine (LLM + intent routing + appointment booking)
- Sprint 3: Web dashboard + business onboarding
- Sprint 4: Calendar integration + notifications
- Sprint 5: Integration testing + pilot deployment

### Goal: 3-5 pilot customers in Sofia

---

## Phase 2: Self-Hosted TTS (After Mac Studio arrives, ~3 weeks)

### Objective: Replace ElevenLabs with fine-tuned open-source model

### Best candidate: OpenAudio S1-mini (0.5B params)
- Apache 2.0 license (commercial OK)
- #2 on TTS Arena (behind ElevenLabs)
- RLHF-tuned for human-like speech
- Documented fine-tuning pipeline
- Runs on Mac Studio M4 Pro 128GB

### Bulgarian Data Sources
| Source | Est. Hours | Quality | Transcribed | License |
|--------|-----------|---------|-------------|---------|
| Mozilla Common Voice BG | ~50-100h | Variable | ✅ | CC-0 |
| LibriVox Bulgarian | ~20-50h | Good | ✅ | Public domain |
| YouTube (scraped via Whisper) | Unlimited | Variable | Via Whisper | ⚠️ Gray area |

### Fine-tuning Plan
1. Collect 20-50 hours clean Bulgarian audio
2. Process: WhisperX (alignment) + demucs (denoise) + silero-vad (segmentation)
3. Fine-tune S1-mini LLAMA component on Mac Studio (~2-4 days training)
4. Evaluate against ElevenLabs Bulgarian output
5. Deploy self-hosted, replace API calls

### Expected quality: 80-90% of ElevenLabs (sufficient for business calls)
### New margin: 90-95% (near-zero variable cost)
### Bonus: Could license the Bulgarian TTS model to others

---

## Phase 3: Scale (Month 3+)
- 50+ clients target
- Expand verticals: medical, legal, restaurants, hotels
- Add outbound calling (appointment reminders)
- Multi-language support if demand exists
- €2,000+ MRR target

---

## Key Research Findings (2026-02-17)
- ElevenLabs = best paid Bulgarian TTS (Eleven v3, 74 languages)
- No open-source model supports Bulgarian out of the box
- OpenAudio S1 (Fish Audio) = best fine-tuning candidate
- Whisper handles Bulgarian STT well
- SIP providers: Zadarma, FlyNumber, DIDLogic for Bulgarian numbers
- Legal: Must disclose AI to callers, GDPR applies, call recording needs consent notice

## Detailed Research Files
- `docs/PROBLEM.md` — Problem statement + competitive scan
- `docs/USER_STORIES.md` — 8 MVP user stories
- `docs/SCOPE.md` — Project scope + type classification
- `docs/RESEARCH-TTS-MODELS.md` — Full TTS model comparison (12+ models evaluated)
