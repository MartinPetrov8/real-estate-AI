# VoiceAI — Problem Statement

## WHO
Small and medium businesses in Bulgaria — dental clinics, beauty salons, auto repair shops, medical offices, law firms, real estate agencies, restaurants, hotels, etc.

## PROBLEM
Bulgarian SMBs miss calls, lose customers, and waste staff time on repetitive phone tasks (booking appointments, answering FAQs, taking messages). There's no affordable Bulgarian-language voice AI solution on the market — all existing players focus on English/major EU languages.

## CURRENT (How they solve it now)
- Hire a receptionist (€600-1200/month in Bulgaria)
- Miss calls during busy hours / after hours
- Use basic voicemail (most callers hang up)
- Some use call centers (expensive, impersonal)
- No Bulgarian-language AI voice assistant exists at accessible price points

## GOAL
Build a **Bulgarian-language AI voice assistant platform** that SMBs can subscribe to for handling inbound calls: answering, booking appointments, recording messages, and providing business info. Sell as B2B SaaS.

**Measurable success:**
- MVP: Working demo that can handle a phone call in Bulgarian (understand + respond naturally)
- Product-market fit: 5 paying pilot customers within 3 months of launch
- Revenue target: €2,000 MRR within 6 months

## SCOPE (MVP)
- Inbound call handling in Bulgarian
- Speech-to-text (caller understanding)
- Text-to-speech (natural Bulgarian voice responses)
- Appointment booking (calendar integration)
- Message recording & transcription
- Business FAQ responses (configurable per client)
- Web dashboard for business owner (view calls, messages, settings)

## OUT OF SCOPE (v1)
- Outbound calling
- Multi-language support beyond Bulgarian (and basic English fallback)
- Video calls
- SMS/WhatsApp integration
- Custom voice cloning per business
- Mobile app

---

## Competitive Scan

### Global Players (none serve Bulgarian well)
| Competitor | Bulgarian Support | Price | Notes |
|------------|------------------|-------|-------|
| **Bland.ai** | ❌ No Bulgarian | $0.09/min | Enterprise-focused, English-first |
| **Vapi.ai** | ❌ Limited | $0.05/min + provider | Devtool, no Bulgarian TTS |
| **Synthflow** | ❌ No Bulgarian | €29-450/mo | No-code, but English/Spanish/German only |
| **Air.ai** | ❌ No Bulgarian | Custom | US market only |
| **Retell.ai** | ❌ Limited | $0.07-0.15/min | Developer platform |
| **PlayAI** | ⚠️ Partial | Custom | Some Slavic languages |

### Bulgarian Market
| Competitor | What they do | AI Voice? |
|------------|-------------|-----------|
| **Callbox.bg** | Call center services | ❌ Human agents |
| **Zaracom** | Telecom/PBX | ❌ No AI |
| **Various IT firms** | Custom dev | ❌ No productized solution |

**Key insight:** There is NO productized Bulgarian AI voice assistant. The market is wide open.

### Tech Landscape — Bulgarian TTS/STT
| Technology | Bulgarian STT | Bulgarian TTS | Quality | Self-hostable |
|------------|--------------|--------------|---------|---------------|
| **OpenAI Whisper** | ✅ Good | N/A | High | ✅ Yes |
| **Google Cloud** | ✅ Good | ✅ Decent | Medium-High | ❌ API only |
| **Azure** | ✅ Good | ✅ Decent | Medium-High | ❌ API only |
| **ElevenLabs** | N/A | ✅ Good | High | ❌ API only |
| **Coqui XTTS-v2** | N/A | ⚠️ Needs fine-tune | Medium→High | ✅ Yes |
| **Meta MMS-TTS** | N/A | ✅ Basic | Low-Medium | ✅ Yes |
| **Qwen3-TTS** | N/A | ⚠️ Needs fine-tune | Potentially High | ✅ Yes |

---

## Success Metrics

**METRIC 1:** Bulgarian speech recognition accuracy >90% on conversational phone audio (measured on 100 test calls)

**METRIC 2:** TTS output rated "natural" by 7/10 native Bulgarian speakers in blind test

**METRIC 3:** End-to-end call latency <1.5s (caller speaks → AI responds)

**METRIC 4:** Successfully book an appointment in >80% of test scenarios

**METRIC 5:** 5 paying pilot customers within 3 months of launch
