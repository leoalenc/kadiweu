#!/usr/bin/env bash
# Run from the repository root. All outputs go to a new directory.
set -euo pipefail
base="$PWD/data/griffiths"
pilot="$base/reports/phase5"
segments=${GRIFFITHS_SEGMENTS:-"$base/segmented/phase3-197/entries.jsonl"}
reviewed=${GRIFFITHS_REVIEWED:-"$base/reviewed/reviewed-197.jsonl.gz"}
proposals=${GRIFFITHS_PILOT_PROPOSALS:-"$pilot/proposals.json"}
reference=${GRIFFITHS_PILOT_REFERENCE:-"$pilot/assisted/griffiths-pilot-assisted-v4.json"}
for file in "$segments" "$reviewed" "$proposals" "$reference"; do
    if [[ ! -f "$file" ]]; then
        echo "Missing input $file. See docs/griffiths/refinements.md" >&2
        exit 1
    fi
done
out=$(mktemp -d "$pilot/refinements.XXXXXXXX")
echo "Saving results in $out"
for mode in rules readings; do
    echo "$mode"
    records="$out/$mode.jsonl"
    python3 src/griffiths/parse_entries.py "$segments" --refine "$mode" -o "$records"
    python3 src/griffiths/validate_entries.py "$records" --segments "$segments" \
        --report "$out/$mode-audit.json"
    python3 src/griffiths/pilot.py score --records "$records" --segments "$segments" \
        --reviewed "$reviewed" --proposals "$proposals" --reference "$reference" \
        --out "$out/$mode-score.json"
    sha256sum "$records"
done
