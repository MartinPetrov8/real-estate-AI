# VoiceAI — Scope & Project Type

## PROJECT_TYPE:
- [x] HAS_DATABASE → Backend architecture skill needed
- [x] HAS_API → Backend architecture skill needed
- [ ] HAS_SCRAPER
- [x] HAS_FRONTEND → Web dashboard
- [ ] DATA_PIPELINE
- [ ] SIMPLE_SCRIPT

## Key Technical Domains
1. **Voice/Telephony** — SIP/VoIP integration, real-time audio streaming
2. **AI/ML** — STT (Whisper), TTS (fine-tuned Bulgarian model), LLM for conversation
3. **Backend** — Call orchestration, business config, calendar integration
4. **Frontend** — Business owner dashboard

## MVP Timeline Estimate
- **Phase 0-1 (Discovery + Architecture):** 1 week
- **Phase 2 (Planning):** 2-3 days
- **Phase 3 (Build):** 4-6 weeks
  - Sprint 1: Bulgarian TTS model fine-tuning + STT pipeline
  - Sprint 2: Conversation engine + LLM integration
  - Sprint 3: Telephony integration (SIP/VoIP)
  - Sprint 4: Dashboard + onboarding
  - Sprint 5: Integration + polish
- **Phase 4-5 (QA + Ship):** 1 week
- **Total: ~8-10 weeks to MVP**

## Research Tasks (Phase 0 — Due Diligence)
- [ ] Bulgarian speech data availability (Common Voice, LibriVox, other)
- [ ] TTS model benchmarking (XTTS-v2 vs Qwen3-TTS vs paid APIs)
- [ ] Telephony provider options in Bulgaria (SIP trunking, virtual numbers)
- [ ] Legal requirements (call recording consent, GDPR, telecom regulations)
- [ ] Pricing model validation (what would Bulgarian SMBs pay?)
- [ ] Bulgarian NLP/LLM capabilities (understanding Bulgarian conversation)
