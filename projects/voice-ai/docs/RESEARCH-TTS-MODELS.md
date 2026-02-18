# VoiceAI — TTS Model Research for Bulgarian

*Research date: 2026-02-17*

## The Core Question
Can we build a fully self-hosted Bulgarian TTS pipeline using open-source models on a Mac Studio M4 Pro (128GB), or do we need paid APIs?

---

## Complete Model Assessment

### TIER 1: Could work for Bulgarian OUT OF THE BOX (no fine-tuning)

#### 🥇 Fish Speech 1.5 (fishaudio)
- **Size:** ~500M params
- **License:** Apache 2.0 (commercial OK)
- **Languages:** Trained on 1M+ hours, claims multilingual "just paste text"
- **Bulgarian:** Not explicitly listed but architecture is language-agnostic — worth testing
- **Fine-tuning:** Supported, well-documented
- **Mac Studio:** ✅ Should run fine
- **Key advantage:** Zero-shot voice cloning, very fast (20 tokens/sec on 4090)
- **Verdict:** 🔥 TEST FIRST — if it handles Bulgarian text passably, fine-tuning could make it excellent

#### 🥈 Coqui XTTS-v2
- **Size:** ~1.6B params  
- **License:** CPML (non-commercial base, commercial requires license)
- **Languages:** 17 languages trained, multilingual architecture
- **Bulgarian:** Not in base training, but Slavic languages (Polish, Czech) are — Bulgarian is close
- **Fine-tuning:** Well-documented, community-proven for new languages
- **Mac Studio:** ✅ Fits in memory, training feasible
- **Key advantage:** Most battle-tested for adding new languages via fine-tuning
- **Verdict:** Strong fallback if Fish Speech doesn't work

#### 🥉 F5-TTS
- **Size:** ~330M params
- **License:** CC-BY-NC-4.0 (⚠️ non-commercial)
- **Languages:** English + Chinese base, but proven community fine-tunes for Polish, German, Tamil
- **Bulgarian:** Community has added Polish (closest Slavic) — same approach for Bulgarian
- **Fine-tuning:** Explicitly supported, F5-TTS-Expansion repo exists for adding languages
- **Mac Studio:** ✅ Small enough, very feasible
- **Key advantage:** Lightweight, fast, proven fine-tune pipeline for new languages
- **Verdict:** Great option BUT non-commercial license is a dealbreaker for B2B product ⚠️

---

### TIER 2: Possible with fine-tuning (more work)

#### Qwen3-TTS (1.7B Base)
- **Size:** 1.7B params
- **License:** Apache 2.0 (commercial OK)
- **Languages:** 10 (CN, EN, JP, KR, DE, FR, RU, PT, ES, IT) — no Bulgarian
- **Bulgarian:** Would need fine-tuning from Base model
- **Fine-tuning:** Explicitly designed for it (Base model description says "for fine-tuning")
- **Mac Studio:** Tight but doable with MLX optimization on 128GB unified memory
- **Key advantage:** High quality base, streaming support, newest architecture
- **Risk:** PyTorch/MPS support uncertain for training; may need workarounds
- **Verdict:** High ceiling but harder path

#### CosyVoice 3 (Alibaba/FunAudioLLM)
- **Size:** 0.5B params
- **License:** Apache 2.0
- **Languages:** Chinese, English, Japanese, Korean + dialects
- **Bulgarian:** Not supported, would need fine-tuning
- **Fine-tuning:** Full training pipeline provided
- **Mac Studio:** ✅ Small model, easy
- **Key advantage:** Zero-shot voice cloning, 150ms latency
- **Verdict:** Worth considering but less proven for adding Western languages

---

### TIER 3: Interesting but NOT suitable for Bulgarian

#### NVIDIA PersonaPlex 7B
- **What it is:** Full-duplex speech-to-speech conversational model (NOT just TTS)
- **Languages:** English only (trained on Fisher English corpus)
- **Bulgarian:** ❌ No — English only, would need massive retraining
- **License:** Commercial OK
- **Key insight:** This is the FUTURE architecture (single model does STT+LLM+TTS) but not ready for Bulgarian
- **Verdict:** Watch for multilingual versions; not usable now

#### Kokoro TTS
- **Size:** 82M params (tiny!)
- **Languages:** English, French, Korean, Japanese, Mandarin
- **Bulgarian:** ❌ No
- **Fine-tuning:** Possible but very limited community for new languages
- **Verdict:** Too small, too limited for our needs

#### Zonos (Zyphra)
- **Size:** ~500M params
- **Languages:** English, Japanese, Chinese, French, German
- **Bulgarian:** ❌ No
- **Verdict:** Good model but wrong languages, limited fine-tune ecosystem

#### Chatterbox Multilingual (Resemble AI)
- **Size:** 500M params
- **License:** MIT (commercial OK!)
- **Languages:** 23 — Arabic, Danish, German, Greek, English, Spanish, Finnish, French, Hebrew, Hindi, Italian, Japanese, Korean, Malay, Dutch, Norwegian, Polish, Portuguese, Russian, Swedish, Swahili, Turkish, Chinese
- **Bulgarian:** ❌ NOT included (despite 23 languages!)
- **Fine-tuning:** Not well-documented for adding new languages
- **Key advantage:** MIT license, production-ready, great quality
- **Verdict:** If they add Bulgarian later, this becomes #1 choice. For now, not usable without custom work.

#### Chatterbox Turbo (Resemble AI)
- **Size:** 350M params
- **Languages:** English only
- **Verdict:** ❌ English only

---

## RECOMMENDED PATH

### Strategy: Dual-track (Ship fast + Build moat)

**Track 1 — Ship NOW (paid APIs, 1-2 weeks):**
| Service | Bulgarian TTS | Quality | Cost | Latency |
|---------|--------------|---------|------|---------|
| ElevenLabs | ✅ Yes | Excellent | $0.15-0.30/min | ~300ms |
| Google Cloud TTS | ✅ Yes | Good | $0.004/char (~$0.06/min) | ~200ms |
| Azure TTS | ✅ Yes | Good | $0.016/char (~$0.24/min) | ~200ms |

**Recommendation:** Start with Google Cloud TTS (cheapest) or ElevenLabs (best quality). Ship MVP, get customers, validate market.

**Track 2 — Build MOAT (self-hosted, 4-8 weeks):**

1. **Test Fish Speech 1.5 with Bulgarian text** — if passable, fine-tune
2. **If Fish Speech fails: Fine-tune XTTS-v2** — proven path for adding Slavic languages  
3. **Collect Bulgarian speech data** (Common Voice + YouTube + LibriVox)
4. **Train on Mac Studio** — feasible for both models
5. **Once quality matches paid APIs → migrate, eliminate API costs**

### Why this matters for the business:
- **Track 1** = Revenue starts in weeks, not months
- **Track 2** = Margins go from ~60% to ~90% (no API costs per call)
- **Track 2** = Competitive moat (nobody else has a fine-tuned Bulgarian TTS)
- **Track 2** = Can sell/license the Bulgarian TTS model itself

---

## Mac Studio M4 Pro Feasibility

| Model | Params | VRAM/RAM Needed | Training Feasible? | Inference? |
|-------|--------|----------------|-------------------|------------|
| Fish Speech 1.5 | ~500M | ~4GB | ✅ Easy | ✅ Real-time |
| XTTS-v2 | ~1.6B | ~8GB | ✅ Yes | ✅ Real-time |
| F5-TTS | ~330M | ~2GB | ✅ Easy | ✅ Real-time |
| Qwen3-TTS 1.7B | 1.7B | ~10GB | ⚠️ Possible | ✅ Yes |
| CosyVoice 3 0.5B | 500M | ~4GB | ✅ Easy | ✅ Real-time |

**128GB unified memory = all models fit comfortably for both training and inference.**

---

## Bulgarian Speech Data Sources (for fine-tuning)

| Source | Hours | Quality | Transcribed? | License |
|--------|-------|---------|-------------|---------|
| Mozilla Common Voice | ~50-100h (estimated) | Variable | ✅ Yes | CC-0 |
| LibriVox Bulgarian | ~20-50h | Good (audiobooks) | ✅ Yes | Public domain |
| YouTube (scraped) | Unlimited | Variable | Needs Whisper | ⚠️ Gray area |
| Bulgarian National Radio archives | Unknown | Professional | Needs work | Unknown |

**Minimum needed for fine-tuning: 10-20 hours of clean, transcribed audio**
**Ideal: 50-100 hours for high quality**

*Sub-agent research pending with exact numbers.*
