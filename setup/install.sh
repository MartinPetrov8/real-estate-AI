#!/bin/bash
# ── Cookie's Environment Setup ──
# Run this after a fresh container/migration to restore dependencies.
# Usage: bash setup/install.sh
#
# Last updated: 2026-02-18

set -e
echo "🍪 Installing Cookie's dependencies..."

# ── System packages (apt) ──
echo "📦 System packages..."
apt-get update -qq
apt-get install -y --no-install-recommends \
  poppler-utils \
  python3-pip \
  2>&1 | tail -3

# ── Python packages ──
echo "🐍 Python packages..."
pip3 install --break-system-packages \
  PyMuPDF \
  Pillow \
  2>&1 | tail -3

# ── Verify ──
echo ""
echo "✅ Verification:"
which pdftotext && echo "  pdftotext: OK" || echo "  ❌ pdftotext: MISSING"
which pdftoppm && echo "  pdftoppm: OK" || echo "  ❌ pdftoppm: MISSING"
python3 -c "import fitz; print('  PyMuPDF: OK')" 2>/dev/null || echo "  ❌ PyMuPDF: MISSING"
python3 -c "import PIL; print('  Pillow: OK')" 2>/dev/null || echo "  ❌ Pillow: MISSING"

echo ""
echo "🍪 Setup complete."
