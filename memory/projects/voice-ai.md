# VoiceAI — Bulgarian Voice Assistant Platform

## Status: Phase 0 — Discovery COMPLETE. Plan recorded. On hold until Martin is ready.
**Created:** 2026-02-17
**Goal:** B2B SaaS — AI voice assistant for Bulgarian SMBs (answer phones, book appointments, take messages)

## Key Decisions
- 2026-02-17: Project initiated. Bulgarian market has NO competition for AI voice assistants.
- 2026-02-17: Mac Studio M4 Pro (128GB) will be primary training hardware (arriving in ~2-3 weeks)
- 2026-02-17: Two-phase approach:
  - Phase 1: MVP with ElevenLabs TTS (start now-ish)
  - Phase 2: Fine-tune OpenAudio S1-mini for Bulgarian (after Mac Studio arrives)
- 2026-02-17: MVP model = call forwarding (zero install for client). Dentist forwards calls → AI answers.
- 2026-02-17: OpenAudio S1-mini (Fish Audio, 0.5B) chosen as best fine-tuning candidate for Bulgarian TTS
- 2026-02-17: Pricing: €49-99/month per client, cost ~€10-15/client, margin 75-85% (→90%+ after self-hosted TTS)

## Architecture
- STT: Whisper (self-hosted, Bulgarian works well)
- TTS Phase 1: ElevenLabs API
- TTS Phase 2: OpenAudio S1-mini fine-tuned on Bulgarian
- LLM: GPT-4o-mini or Claude Haiku (cheap, fast)
- Telephony: FreeSWITCH + Zadarma (Bulgarian SIP numbers)
- Dashboard: Next.js + PostgreSQL
- Notifications: Telegram Bot

## Project Files
- `projects/voice-ai/docs/PLAN.md` — Master plan with sprint breakdown
- `projects/voice-ai/docs/PROBLEM.md` — Problem statement + competitive scan
- `projects/voice-ai/docs/USER_STORIES.md` — 8 MVP user stories
- `projects/voice-ai/docs/SCOPE.md` — Scope + project type
- `projects/voice-ai/docs/RESEARCH-TTS-MODELS.md` — Full model comparison (12+ models)

## Next Steps
- Martin will return to this when ready to start building
- First sprint: SIP + Whisper + ElevenLabs = AI answers phone in Bulgarian
- Mac Studio arrival → start Bulgarian TTS fine-tuning
