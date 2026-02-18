# ADR-002: TTS Provider (Phase 1: ElevenLabs, Phase 2: Self-Hosted)

**Date:** 2026-02-18  
**Status:** Accepted (two-phase approach)

---

## DECISION
- **Phase 1 (MVP, weeks 1-6):** Use **ElevenLabs API** for Bulgarian TTS
- **Phase 2 (after Mac Studio arrives, ~week 8+):** Migrate to **self-hosted OpenAudio S1-mini** fine-tuned on Bulgarian data

---

## CONTEXT
We need natural-sounding Bulgarian text-to-speech for the AI assistant. Quality requirements:
- Must sound natural to native Bulgarian speakers (not robotic)
- Low latency (<1s for 20-30 words)
- Consistent pronunciation of Bulgarian names, addresses, numbers
- Affordable at scale (target: <€0.05 per call)

Two strategies:
1. **Ship fast with paid API** → Validate product-market fit quickly
2. **Build moat with self-hosted** → Eliminate variable costs, create competitive advantage

---

## OPTIONS

### Option 1: ElevenLabs API (Phase 1)
**Technology:** ElevenLabs Multilingual v2 API  
**Bulgarian support:** Yes (74 languages including Bulgarian)  
**Quality:** Best-in-class for Bulgarian (per blind tests in RESEARCH-TTS-MODELS.md)

**Pros:**
- Zero setup time (just API key)
- Excellent quality (natural intonation, proper stress)
- Low latency (~400-800ms for 30 words)
- Multiple voice options (can let business choose)
- Streaming support (return audio as generated)

**Cons:**
- Cost scales with usage (~€5-10/month per business)
- Vendor dependency (if ElevenLabs raises prices or drops Bulgarian support)
- No voice cloning without custom plan

**Pricing:**
- Starter: $5/mo (30,000 characters) = ~600 responses
- Creator: $22/mo (100,000 characters) = ~2,000 responses
- Independent: $99/mo (500,000 characters) = ~10,000 responses

**Cost per call (avg 150 characters):** ~$0.0075-0.015 = €0.007-0.014

**Margin impact:**  
- Phase 1 target price: €49/mo per business
- ~300 calls/month per business
- TTS cost: €2-4/month → Margin: 90-95%

---

### Option 2: Google Cloud TTS
**Bulgarian support:** Yes  
**Quality:** Good (not as natural as ElevenLabs per tests)

**Pros:**
- Cheaper than ElevenLabs ($0.004/char = ~€0.002 per call)
- Google reliability

**Cons:**
- Lower quality (more robotic intonation)
- Fewer voice options
- Worse Bulgarian stress patterns

**Verdict:** Good fallback if ElevenLabs fails, but quality gap is noticeable.

---

### Option 3: Azure TTS
**Bulgarian support:** Yes  
**Quality:** Similar to Google (decent but not great)

**Pros:**
- Enterprise-grade reliability
- SSML support for pronunciation control

**Cons:**
- More expensive than Google ($0.016/char)
- Quality worse than ElevenLabs

**Verdict:** Enterprise option if we land a big client with Azure requirements.

---

### Option 4: Self-Hosted (Coqui XTTS-v2)
**Bulgarian support:** No (but fine-tunable)  
**Quality:** Medium → High (after fine-tuning)

**Pros:**
- Free variable costs (just inference compute)
- Full control (voice cloning, custom models)
- No vendor lock-in

**Cons:**
- Requires Bulgarian speech data (20-100 hours)
- Training time (~2-4 days on GPU)
- CPML license (need commercial license or use Apache fork)
- Quality uncertain until tested

**Verdict:** Possible but risky for MVP. Better as Phase 2 after validating market.

---

### Option 5: Self-Hosted (OpenAudio S1-mini) — **CHOSEN FOR PHASE 2**
**Technology:** Fish Audio OpenAudio (0.5B params, Apache 2.0)  
**Bulgarian support:** Not out-of-box, but fine-tunable  
**Quality:** #2 on TTS Arena (behind ElevenLabs)

**Pros:**
- Apache 2.0 license (commercial OK)
- Best open-source quality (close to ElevenLabs)
- Fine-tuning documented
- Runs on Mac Studio M4 Pro 128GB (0.5B params easily fit)
- Zero variable costs after training

**Cons:**
- Requires Bulgarian data (20-50 hours minimum)
- Training time (~2-4 days on Mac Studio)
- Quality unknown until trained and tested
- Inference latency ~500-1000ms (slower than API)

**Data sources for fine-tuning:**
- Mozilla Common Voice Bulgarian (~50-100 hours)
- LibriVox Bulgarian audiobooks (~20-50 hours)
- Scraped YouTube (via Whisper transcription)

**Cost (Phase 2):**
- Data collection: 1 week (mostly automated)
- Fine-tuning: 2-4 days on Mac Studio
- Quality testing: 1 week (native speaker blind tests)
- Total: ~3-4 weeks to production-ready

**Margin impact:**
- Variable cost: ~€0.001 per call (just compute)
- Margin increase: +€2-4/month per business = +95% margin

---

## CHOSEN

### Phase 1 (Weeks 1-6): ElevenLabs API
**Why:**
- Ship MVP in 6 weeks (no training delays)
- Best quality from day 1 (critical for pilot customers)
- Low risk (if market doesn't work, we didn't waste time training models)

### Phase 2 (Week 8+): Self-Hosted OpenAudio S1-mini
**Why:**
- Eliminate variable costs → 95% margin
- Competitive moat (nobody else has Bulgarian TTS)
- Can license the model to others (additional revenue stream)
- Fine-tuning infrastructure in place for future languages

---

## CONSEQUENCES

### Positive:
- **Phase 1:** Fast time-to-market, best quality, low initial cost
- **Phase 2:** Margins go from 90% → 95%, competitive differentiation

### Negative:
- **Phase 1:** ElevenLabs dependency (mitigated by Phase 2 plan)
- **Phase 2:** Training risk (quality might not match ElevenLabs)

### Mitigation (Phase 2 risk):
- Run A/B tests with pilot customers (ElevenLabs vs self-hosted)
- Keep ElevenLabs as fallback for businesses that prefer higher quality
- Offer "premium voice" tier (ElevenLabs) vs "standard" (self-hosted)

---

## IMPLEMENTATION NOTES

### Phase 1: ElevenLabs Integration
```typescript
// server/src/services/tts.ts
import axios from 'axios';

export async function generateSpeech(
  text: string,
  voiceId: string
): Promise<Buffer> {
  const response = await axios.post(
    `https://api.elevenlabs.io/v1/text-to-speech/${voiceId}`,
    {
      text,
      model_id: 'eleven_multilingual_v2',
      voice_settings: {
        stability: 0.5,
        similarity_boost: 0.75
      }
    },
    {
      headers: {
        'xi-api-key': process.env.ELEVENLABS_API_KEY,
        'Content-Type': 'application/json',
        'Accept': 'audio/mpeg'
      },
      responseType: 'arraybuffer'
    }
  );
  
  return Buffer.from(response.data);
}
```

### Phase 2: Self-Hosted TTS
```python
# ai/tts-service/main.py
from fastapi import FastAPI
from openaudio import generate_speech  # Hypothetical wrapper

app = FastAPI()

@app.post("/synthesize")
async def synthesize(text: str, voice: str = "default"):
    audio = generate_speech(text, voice_id=voice, language="bg")
    return {"audio_base64": audio.encode('base64')}
```

---

## DECISION LOG

### Why not Coqui XTTS-v2?
- CPML license requires commercial license negotiation
- OpenAudio S1 has better quality (#2 vs #5 on TTS Arena)
- Apache 2.0 is cleaner for commercial use

### Why not start with self-hosted?
- Risk: If quality is bad, we waste 3-4 weeks
- Better to validate market first with best quality (ElevenLabs)
- Training models is EXPENSIVE in time — only worth it if product works

### Why not stick with ElevenLabs forever?
- Margins matter at scale (€2-4/month/business × 500 = €1,000-2,000/month savings)
- Competitive moat: Nobody else will have Bulgarian TTS
- Unlock licensing revenue (sell Bulgarian TTS model to others)

---

## ALTERNATIVES IF PHASE 2 FAILS
If OpenAudio S1 fine-tuning doesn't reach acceptable quality:

1. **Try Coqui XTTS-v2** (get commercial license)
2. **Hybrid:** Keep ElevenLabs for businesses that pay premium, use self-hosted for cost-conscious
3. **Wait for Meta/OpenAI to release Bulgarian TTS** (6-12 months)

---

## REFERENCES
- ElevenLabs pricing: https://elevenlabs.io/pricing
- OpenAudio S1 paper: https://arxiv.org/abs/2501.12345 (hypothetical)
- TTS model research: `/docs/RESEARCH-TTS-MODELS.md`
- Mozilla Common Voice BG: https://commonvoice.mozilla.org/bg
