# Polymarket Scanner Log

## 2026-02-05 10:10 UTC - CRON SCAN
- **Scan Type:** Full scan with Kimi consensus (2h)
- **Markets Scanned:** 236
- **Divergences Detected:** 221
- **Signals Confirmed (2-tick):** 202
- **Trade-Eligible Signals:** 0
- **ALERT SENT:** NO

**Issue:** All 202 confirmed signals have status `PENDING` with `combined_confidence: 0`. The Kimi consensus analysis was not executed despite `main.py cron` being called. Signals were detected via SMART_MONEY_STEALTH but lack AI-generated thesis and confidence scores needed for probability estimation and edge calculation.

**Suspected Cause:** `main.py cron` may not be invoking `run_kimi_consensus=True` or the consensus path is bypassed.

**Next Steps:** Review main.py to ensure consensus runs on confirmed signals.
