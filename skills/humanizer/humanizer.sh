#!/bin/bash
# Humanizer pattern detector — checks text for AI writing tells
# Usage: echo "text" | bash humanizer.sh
#   or:  bash humanizer.sh < file.txt
# Returns: list of detected patterns with line numbers
# Exit code: 0 = clean, 1 = patterns found

INPUT=$(cat)
FOUND=0
REPORT=""

add_finding() {
  local category="$1"
  local pattern_name="$2"
  local match="$3"
  REPORT="${REPORT}\n⚠️ [${category}] ${pattern_name}: \"${match}\""
  FOUND=1
}

# === STOCK PHRASES ===
while IFS= read -r phrase; do
  if echo "$INPUT" | grep -qi "$phrase"; then
    add_finding "STOCK" "Stock phrase" "$phrase"
  fi
done <<'PHRASES'
at the end of the day
it's worth noting
it is worth noting
it bears mentioning
needless to say
in today's world
in this day and age
only time will tell
stands as a testament
serves as a reminder
serves as a testament
it's important to note
it is important to note
setting the stage for
marking a pivotal
a key turning point
the evolving landscape
indelible mark
deeply rooted
I hope this helps
let me know if you
here is a
would you like me to
great question
you're absolutely right
that's an excellent point
exciting times lie ahead
the future looks bright
a step in the right direction
PHRASES

# === AI VOCABULARY (high-frequency AI words) ===
while IFS= read -r word; do
  count=$(echo "$INPUT" | grep -oi "\b${word}\b" | wc -l)
  if [ "$count" -gt 0 ]; then
    add_finding "VOCAB" "AI vocabulary" "${word} (×${count})"
  fi
done <<'WORDS'
additionally
delve
crucial
pivotal
underscore
underscores
fostering
garner
interplay
intricate
intricacies
tapestry
vibrant
testament
showcasing
showcases
landscape
enduring
WORDS

# === STRUCTURAL PATTERNS ===

# Em dash overuse (more than 2)
em_count=$(echo "$INPUT" | grep -o "—" | wc -l)
if [ "$em_count" -gt 2 ]; then
  add_finding "STYLE" "Em dash overuse" "${em_count} em dashes"
fi

# Rule of three (X, Y, and Z pattern — check for multiple instances)
three_count=$(echo "$INPUT" | grep -oE '[a-z]+, [a-z]+, and [a-z]+' | wc -l)
if [ "$three_count" -gt 1 ]; then
  add_finding "STRUCTURE" "Rule of three overuse" "${three_count} instances"
fi

# Negative parallelisms
if echo "$INPUT" | grep -qiE "not only.*but also|it's not just.*it's|not merely.*but"; then
  add_finding "STRUCTURE" "Negative parallelism" "not only/not just/not merely pattern"
fi

# -ing superficial analysis
ing_count=$(echo "$INPUT" | grep -oE ', (highlighting|underscoring|emphasizing|ensuring|reflecting|symbolizing|contributing|cultivating|fostering|encompassing|showcasing)' | wc -l)
if [ "$ing_count" -gt 0 ]; then
  add_finding "STRUCTURE" "Superficial -ing analysis" "${ing_count} instances"
fi

# Vague attributions
if echo "$INPUT" | grep -qiE "industry (reports|experts)|observers have|experts (argue|believe|suggest)|some critics argue"; then
  add_finding "CONTENT" "Vague attribution" "unspecific expert/industry claim"
fi

# Promotional language
promo_count=0
while IFS= read -r word; do
  if echo "$INPUT" | grep -qi "\b${word}\b"; then
    promo_count=$((promo_count + 1))
  fi
done <<'PROMO'
boasts
nestled
breathtaking
groundbreaking
renowned
stunning
must-visit
in the heart of
commitment to
natural beauty
PROMO
if [ "$promo_count" -gt 1 ]; then
  add_finding "CONTENT" "Promotional language" "${promo_count} promotional terms"
fi

# Copula avoidance
if echo "$INPUT" | grep -qiE "serves as a|stands as a|marks a|represents a"; then
  add_finding "GRAMMAR" "Copula avoidance" "serves/stands/marks/represents as"
fi

# Sycophantic openers
if echo "$INPUT" | grep -qiE "^(certainly|of course|absolutely|great question)"; then
  add_finding "TONE" "Sycophantic opener" "starts with filler agreement"
fi

# Excessive hedging
hedge_count=$(echo "$INPUT" | grep -oiE '\b(potentially|possibly|arguably|might|could potentially|perhaps)\b' | wc -l)
if [ "$hedge_count" -gt 3 ]; then
  add_finding "TONE" "Excessive hedging" "${hedge_count} hedge words"
fi

# Filler phrases
while IFS= read -r filler; do
  if echo "$INPUT" | grep -qi "$filler"; then
    add_finding "FILLER" "Filler phrase" "$filler"
  fi
done <<'FILLERS'
in order to
due to the fact that
at this point in time
in the event that
has the ability to
it is important to note
on the other hand
in terms of
with regard to
FILLERS

# Curly quotes
if echo "$INPUT" | grep -qP '[\x{201C}\x{201D}\x{2018}\x{2019}]' 2>/dev/null; then
  add_finding "STYLE" "Curly quotes" "found curly quotation marks"
fi

# Bold header lists (- **Word:** pattern, 3+ in a row)
bold_list=$(echo "$INPUT" | grep -cE '^\s*[-*]\s*\*\*[^*]+\*\*:')
if [ "$bold_list" -gt 2 ]; then
  add_finding "STYLE" "Bold header list" "${bold_list} bolded list items"
fi

# === OUTPUT ===
if [ "$FOUND" -eq 0 ]; then
  echo "✅ No AI writing patterns detected"
  exit 0
else
  echo "🔍 AI writing patterns detected:"
  echo -e "$REPORT"
  exit 1
fi
