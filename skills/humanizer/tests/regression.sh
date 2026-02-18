#!/bin/bash
# Regression tests for humanizer pattern detection
# Each test case MUST trigger at least one pattern
# Run: bash skills/humanizer/tests/regression.sh

SCRIPT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
HUMANIZER="$SCRIPT_DIR/humanizer.sh"
PASS=0
FAIL=0

assert_detects() {
  local test_name="$1"
  local expected_category="$2"
  local text="$3"
  
  result=$(echo "$text" | bash "$HUMANIZER" 2>&1)
  if echo "$result" | grep -q "$expected_category"; then
    PASS=$((PASS + 1))
  else
    echo "FAIL: $test_name"
    echo "  Expected: $expected_category"
    echo "  Got: $result"
    FAIL=$((FAIL + 1))
  fi
}

assert_clean() {
  local test_name="$1"
  local text="$2"
  
  result=$(echo "$text" | bash "$HUMANIZER" 2>&1)
  if echo "$result" | grep -q "No AI writing patterns"; then
    PASS=$((PASS + 1))
  else
    echo "FAIL: $test_name (should be clean)"
    echo "  Got: $result"
    FAIL=$((FAIL + 1))
  fi
}

echo "=== Humanizer Regression Tests ==="
echo ""

# --- Stock phrases ---
assert_detects "stock: at the end of the day" "STOCK" \
  "At the end of the day, this project succeeded."

assert_detects "stock: it's worth noting" "STOCK" \
  "It's worth noting that the API changed last week."

assert_detects "stock: testament" "STOCK" \
  "This stands as a testament to the team's hard work."

assert_detects "stock: hope this helps" "STOCK" \
  "Here's the summary. I hope this helps!"

assert_detects "stock: great question" "STOCK" \
  "Great question! The answer involves several factors."

assert_detects "stock: exciting times" "STOCK" \
  "Exciting times lie ahead for the platform."

# --- AI vocabulary ---
assert_detects "vocab: delve" "VOCAB" \
  "Let's delve into the architecture of this system."

assert_detects "vocab: crucial" "VOCAB" \
  "This is a crucial step in the deployment pipeline."

assert_detects "vocab: fostering" "VOCAB" \
  "The program is aimed at fostering community growth."

assert_detects "vocab: vibrant" "VOCAB" \
  "Sofia has a vibrant tech scene with many startups."

assert_detects "vocab: tapestry" "VOCAB" \
  "The rich tapestry of European culture includes many traditions."

assert_detects "vocab: landscape" "VOCAB" \
  "The evolving landscape of AI development moves fast."

assert_detects "vocab: pivotal" "VOCAB" \
  "This was a pivotal moment in the company's history."

assert_detects "vocab: showcasing" "VOCAB" \
  "The demo is showcasing the new features effectively."

# --- Structural patterns ---
assert_detects "structure: em dash overuse" "STYLE" \
  "The system—built with care—handles errors—even edge cases—gracefully."

assert_detects "structure: rule of three" "STRUCTURE" \
  "It offers speed, reliability, and scalability. Users get simplicity, power, and flexibility."

assert_detects "structure: negative parallelism" "STRUCTURE" \
  "It's not just a tool, it's a revolution in how we work."

assert_detects "structure: -ing analysis" "STRUCTURE" \
  "The update improved speed, highlighting the team's commitment to performance."

# --- Content patterns ---
assert_detects "content: vague attribution" "CONTENT" \
  "Industry experts believe this will change everything."

assert_detects "content: promotional language" "CONTENT" \
  "Nestled in the heart of the valley, this breathtaking destination is a must-visit."

# --- Grammar patterns ---
assert_detects "grammar: copula avoidance" "GRAMMAR" \
  "The library serves as a central hub for the community."

# --- Tone patterns ---
assert_detects "tone: sycophantic opener" "TONE" \
  "Certainly! Here's what you need to know about Docker networking."

assert_detects "tone: excessive hedging" "TONE" \
  "This could potentially possibly be argued that it might perhaps have some effect."

# --- Filler phrases ---
assert_detects "filler: in order to" "FILLER" \
  "In order to achieve this, we need to refactor the module."

assert_detects "filler: due to the fact" "FILLER" \
  "We delayed the launch due to the fact that testing wasn't complete."

assert_detects "filler: at this point in time" "FILLER" \
  "At this point in time, we don't have enough data."

# --- Clean text (should NOT trigger) ---
assert_clean "clean: simple prose" \
  "The server crashed at 3am. We found a memory leak in the connection pool. Fixed it by morning."

assert_clean "clean: technical writing" \
  "Run npm install to set up dependencies. The config file goes in the root directory."

assert_clean "clean: casual tone" \
  "Honestly, I'm not sure this approach works. The benchmarks look weird and I can't explain why."

echo ""
echo "=== Results: $PASS passed, $FAIL failed ==="

if [ "$FAIL" -gt 0 ]; then
  exit 1
else
  echo "All tests passed ✅"
  exit 0
fi
