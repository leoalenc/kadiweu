# Source from Bash. Never create or replace a dataset.
_griffiths_env() {
    local key file
    while (( $# )); do
        key=$1
        file=$2
        shift 2
        if [[ -r ${!key:-} && -f ${!key:-} ]]; then
            export "$key"
        elif [[ -f $file && -r $file ]]; then
            export "$key=$file"
        else
            unset "$key"
            printf 'Unavailable %s (%s)\n' "$key" "$file" >&2
        fi
    done
}
_griffiths_setup() {
    local root b p
    root=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd) || return 1
    b=$root/data/griffiths
    p=$b/reports/phase5
    _griffiths_env \
        GRIFFITHS_SEGMENTS "$b/segmented/phase3-197/entries.jsonl" \
        GRIFFITHS_REVIEWED "$b/reviewed/reviewed-197.jsonl.gz" \
        GRIFFITHS_READINGS "$b/segmented/phase6/readings.jsonl" \
        GRIFFITHS_PILOT_PROPOSALS "$p/proposals.json" \
        GRIFFITHS_PILOT_RECORDS "$b/segmented/phase4-1.2/lexicon.jsonl" \
        GRIFFITHS_PILOT_REFERENCE "$p/assisted/griffiths-pilot-assisted-v4.json" \
        GRIFFITHS_RAW "$b/extracted/griffiths-raw.jsonl.gz" \
        GRIFFITHS_NORMALIZED "$b/normalized/normalized-197.jsonl.gz" \
        KDDICT_PDF "$b/raw/KDDict.pdf" \
        TBP_LEXICON "$root/data/lexicon-kadiweu.json"
    _griffiths_env GRIFFITHS_PILOT_CURRENT "${GRIFFITHS_READINGS:-}"
    if [[ -z ${GRIFFITHS_PILOT_CURRENT:-} || -z ${GRIFFITHS_SEGMENTS:-} ||
          -z ${GRIFFITHS_REVIEWED:-} || -z ${GRIFFITHS_PILOT_PROPOSALS:-} ]]; then
        unset GRIFFITHS_PILOT_REFERENCE
    fi
    export GRIFFITHS_LINKED_V2="$HOME/Dropbox/kadiweu-private/griffiths/consultation/linked-v2"
}
_griffiths_setup
unset -f _griffiths_setup _griffiths_env
