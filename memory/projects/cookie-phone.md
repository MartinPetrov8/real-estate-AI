# Cookie Phone — Voice Assistant Skill

## Status: Idea / Backlog
**Created:** 2026-02-17

## Concept
Give Cookie a phone number. Martin can forward calls to it. Cookie answers, takes messages, handles basic queries — like a personal AI secretary.

## How it would work
- SIP number (Zadarma or similar) → FreeSWITCH → Whisper STT → Cookie (OpenClaw) → TTS → caller
- Essentially the same stack as VoiceAI but wired into Cookie's brain instead of a business template
- Could use the VoiceAI infrastructure once it's built

## Notes
- Martin mentioned this as "a cool skill to have" — low priority, toy project
- Would be a nice dogfooding opportunity for VoiceAI tech
- Depends on VoiceAI progress (shared infrastructure)

## Next Steps
- Revisit after VoiceAI Phase 1 is working
