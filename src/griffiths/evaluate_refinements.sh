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
python_bin=${PYTHON:-python3}
if ! type -P -- "$python_bin" >/dev/null; then
    printf 'Python executable not found: %s. Set PYTHON to an executable name or path.\n' "$python_bin" >&2
    exit 1
fi
if ! "$python_bin" -c '
import sys
print("Python", sys.version.split()[0], sys.executable, flush=True)
from jsonschema import Draft202012Validator
'; then
    printf 'Python preflight failed. Check the interpreter and its dependencies.\n' >&2
    printf 'Install with: %q -m pip install -r src/griffiths/requirements-schema.txt\n' "$python_bin" >&2
    exit 1
fi
mkdir -p "$pilot"
out=$(mktemp -d "$pilot/refinements.XXXXXXXX")
echo "Saving results in $out"
for mode in rules readings; do
    echo "$mode"
    records="$out/$mode.jsonl"
    "$python_bin" src/griffiths/parse_entries.py "$segments" --refine "$mode" -o "$records"
    "$python_bin" src/griffiths/validate_entries.py "$records" --segments "$segments" \
        --report "$out/$mode-audit.json"
    "$python_bin" src/griffiths/pilot.py score --records "$records" --segments "$segments" \
        --reviewed "$reviewed" --proposals "$proposals" --reference "$reference" \
        --out "$out/$mode-score.json"
    sha256sum "$records"
done
