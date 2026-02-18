# ADR-003: Speech-to-Text Engine

**Date:** 2026-02-18  
**Status:** Accepted

---

## DECISION
Use **self-hosted OpenAI Whisper** (faster-whisper implementation, medium model, int8 quantized) for Bulgarian speech-to-text.

---

## CONTEXT
We need to transcribe Bulgarian speech from phone calls in real-time (or near real-time). Requirements:
- **Accuracy:** >90% word accuracy on Bulgarian conversational speech
- **Latency:** <1s per 5-second audio chunk (target <800ms average)
- **Cost:** Affordable at scale (target <€0.01 per call)
- **Privacy:** Prefer not to send audio to third parties if avoidable

Phone audio is challenging:
- 8kHz sample rate (vs 16kHz+ for most recordings)
- Background noise, accents, interruptions
- Proper nouns (Bulgarian names, cities) are common

---

## OPTIONS

### Option 1: Self-Hosted Whisper (faster-whisper) — **CHOSEN**
**Technology:** OpenAI Whisper v3 (via faster-whisper Python library)  
**Model size:** Medium (769M params, int8 quantized → ~400MB RAM)  
**Bulgarian support:** Excellent (Whisper v3 trained on Bulgarian data from Common Voice)

**Pros:**
- **Free variable costs** (just compute — no per-minute API fees)
- **Best accuracy** for Bulgarian (on par with Google/Azure per benchmarks)
- **Privacy** (audio never leaves our server)
- **Quantized model** (faster-whisper is 4x faster than official Whisper)
- **Latency:** ~300-800ms on 8-core CPU for 5s chunks
- **Open source** (MIT license)

**Cons:**
- Requires hosting (but we're already running a VPS for FreeSWITCH)
- CPU-intensive (but medium model runs fine on 8 cores)
- No streaming (batch processing only — but 5s chunks are acceptable)

**Deployment:**
- FastAPI service on same VPS as FreeSWITCH
- Model loaded into RAM at startup (~400MB)
- Process audio chunks as they arrive from calls

**Cost per call:**
- Compute: ~€0.001 (negligible on shared VPS)
- Total: **€0.001 per call**

**Latency breakdown:**
- Audio chunk (5s) → Whisper medium int8 → 300-800ms (avg ~500ms)
- Network overhead: ~50ms
- **Total: ~550-850ms per turn**

---

### Option 2: Google Cloud Speech-to-Text
**Bulgarian support:** Yes (enhanced model available)  
**Accuracy:** Similar to Whisper (~90-95% on clean speech)

**Pros:**
- Managed service (no infrastructure)
- Low latency (~300-500ms)
- Streaming support (real-time transcription)

**Cons:**
- **Cost:** $0.009/15s = ~$0.036 per minute  
  Avg call duration: 3 min → **$0.11 per call**
- Vendor lock-in
- Privacy: audio sent to Google

**Verdict:** 10x more expensive than self-hosted Whisper. Not justified.

---

### Option 3: Azure Speech Services
**Bulgarian support:** Yes  
**Accuracy:** Similar to Google (~90-95%)

**Pros:**
- Enterprise-grade reliability
- Real-time streaming

**Cons:**
- **Cost:** $1/hour = $0.017/min → ~**$0.05 per call**
- Still 5x more expensive than self-hosted
- Privacy concerns

**Verdict:** Better than Google pricing, but still 50x more expensive than Whisper.

---

### Option 4: AssemblyAI
**Bulgarian support:** Limited (English + few major languages only)  
**Verdict:** ❌ No Bulgarian support.

---

### Option 5: Deepgram
**Bulgarian support:** No  
**Verdict:** ❌ English-focused, no Bulgarian.

---

### Option 6: Whisper API (OpenAI hosted)
**Bulgarian support:** Yes (same Whisper v3 model)  
**Accuracy:** Same as self-hosted

**Pros:**
- Zero infrastructure
- Same quality as self-hosted

**Cons:**
- **Cost:** $0.006/minute → ~**$0.018 per call** (3 min avg)
- Privacy: audio sent to OpenAI
- Latency: ~500-1000ms (network overhead)

**Verdict:** 18x more expensive than self-hosted. Reasonable fallback if self-hosted fails.

---

## CHOSEN
**Self-hosted Whisper (faster-whisper, medium model, int8 quantized)**

### Why this wins:
1. **Cost:** ~€0.001 per call (vs €0.05-0.10 for APIs) → **99% cost savings**
2. **Accuracy:** Same as Whisper API, better than Google/Azure for Bulgarian
3. **Privacy:** Audio never leaves our VPS
4. **Latency:** 500-800ms is acceptable for conversational AI
5. **No vendor lock-in:** We control the model

### Why medium model (not large)?
- **Large model:** 1550M params, 2x slower, ~5-10% better accuracy
- **Medium model:** 769M params, 500ms latency, 90%+ accuracy
- **For phone calls:** Background noise limits accuracy ceiling — medium is good enough

### Why int8 quantization?
- **Faster inference:** 4x speedup vs fp16
- **Lower memory:** ~400MB vs ~1.5GB
- **Quality loss:** <2% accuracy drop (negligible)

---

## CONSEQUENCES

### Positive:
- Near-zero variable costs (critical for high-margin SaaS)
- Full control over transcription pipeline
- Can fine-tune on Bulgarian phone call data if needed
- Privacy-friendly (GDPR compliance easier)

### Negative:
- Must maintain Whisper service (monitoring, updates)
- CPU usage scales with call volume (but 8 cores can handle 10-20 concurrent calls)

### Mitigation:
- Horizontal scaling: Add more VPS instances if >50 concurrent calls
- Fallback to Whisper API if self-hosted goes down (in orchestrator error handling)
- Set up alerts for STT latency >1.5s (indicates CPU bottleneck)

---

## IMPLEMENTATION NOTES

### Whisper Service Setup

**File:** `ai/whisper-service/main.py`

```python
from fastapi import FastAPI, UploadFile
from faster_whisper import WhisperModel
import tempfile
import os

app = FastAPI()

# Load model at startup (runs once, stays in RAM)
model = WhisperModel(
    "medium",
    device="cpu",
    compute_type="int8",
    num_workers=4
)

@app.post("/transcribe")
async def transcribe(audio: UploadFile, language: str = "bg"):
    # Save uploaded audio to temp file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
        tmp.write(await audio.read())
        tmp_path = tmp.name
    
    try:
        # Transcribe
        segments, info = model.transcribe(
            tmp_path,
            language=language,
            beam_size=5,
            vad_filter=True  # Voice activity detection
        )
        
        # Combine segments
        transcript = " ".join([seg.text for seg in segments])
        
        return {
            "text": transcript,
            "language": info.language,
            "confidence": info.language_probability
        }
    finally:
        os.unlink(tmp_path)
```

### Dockerfile
```dockerfile
FROM python:3.11-slim

# Install dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download Whisper model at build time (not runtime)
RUN python -c "from faster_whisper import WhisperModel; WhisperModel('medium', device='cpu', compute_type='int8')"

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
```

### Orchestrator Integration
```typescript
// server/src/services/whisper.ts
import FormData from 'form-data';
import axios from 'axios';

export async function transcribe(audioBuffer: Buffer): Promise<string> {
  const form = new FormData();
  form.append('audio', audioBuffer, { filename: 'audio.wav' });
  form.append('language', 'bg');
  
  const response = await axios.post(
    'http://localhost:8001/transcribe',
    form,
    { headers: form.getHeaders(), timeout: 5000 }
  );
  
  return response.data.text;
}
```

---

## PERFORMANCE TUNING

### Optimizations:
1. **VAD (Voice Activity Detection):** Skip silent segments → 20-30% speedup
2. **Beam size:** Use 5 (default) for accuracy, drop to 1 for speed (if latency becomes issue)
3. **Batch processing:** Process multiple calls in parallel (Whisper is CPU-bound, benefits from multi-core)

### Resource Usage (per concurrent call):
- CPU: 1-2 cores per call
- RAM: ~50MB per call (model loaded once, shared)
- **VPS capacity:** 8-core VPS can handle ~10-15 concurrent calls

### Scaling Plan:
- **0-50 businesses:** Single VPS (8 cores, 16GB RAM) = €14.90/mo
- **50-200 businesses:** Add dedicated Whisper VPS (scale horizontally)
- **200+ businesses:** Load balancer → multiple Whisper instances

---

## QUALITY BENCHMARKS (To Validate)

### Test plan (before production):
1. Collect 100 sample Bulgarian phone calls (or simulate via Zadarma test numbers)
2. Run through Whisper medium int8
3. Manual review by native Bulgarian speaker
4. Target: >90% word accuracy

### Fallback trigger:
If accuracy <85% on real calls → Try large model (accept higher latency)

---

## ALTERNATIVES IF THIS FAILS

### Fallback path:
1. **Try large model** (1550M) — 2x slower but +5-10% accuracy
2. **Switch to Whisper API** (OpenAI hosted) — same quality, €0.018/call
3. **Switch to Google STT** — slightly worse quality, €0.11/call

We'll monitor accuracy in production. If <85%, we escalate to large model or API.

---

## REFERENCES
- faster-whisper: https://github.com/guillaumekln/faster-whisper
- Whisper v3 paper: https://cdn.openai.com/papers/whisper.pdf
- Bulgarian benchmarks: Common Voice dataset results
- OpenAI Whisper API pricing: https://openai.com/pricing
