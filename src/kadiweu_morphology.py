#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Utilities for Kadiwéu morphology used by the converter ecosystem.

This module centralizes small pieces of reusable linguistic knowledge that
should not be hard-coded in the conversion logic.

Current scope
-------------
- Deictic/numeral-classifier roots used in nG- demonstrative/pronominal forms.
- Generation of standard and reduced/non-standard nG- forms.
- Generation of bare gender + deictic-root classifier forms.
- Diagnostic inspection of generated mappings.

Linguistic note
---------------
For forms such as:

    niGida
    naGajo

the vowel after G is the gender marker:

    i = masculine
    a = feminine

The initial vowel after n may be absent in non-standard/source spelling:

    niGida -> nGida
    naGajo -> nGajo

The reduced spelling therefore suppresses only the first copied vowel, not the
gender-marking vowel after G.
"""

from __future__ import annotations

from functools import lru_cache
from pprint import pprint
from typing import Dict, Iterable, Mapping, MutableMapping, Optional


from kadiweu_normalization import normalize_form_for_lookup


ROOT_INFO: Dict[str, Dict[str, str]] = {
    "da": {"NumClass": "Standing", "meaning": "standing / vertically extended"},
    "ni": {"NumClass": "Sitting", "meaning": "sitting / non-extended"},
    "na": {"NumClass": "Coming", "meaning": "coming / approaching"},
    "di": {"NumClass": "Lying", "meaning": "lying / horizontally extended"},
    "jo": {"NumClass": "Going", "meaning": "going away"},
    "ca": {"NumClass": "Absent", "meaning": "absent / out of sight"},
}

DEICTIC_ROOT_GLOSSES: Dict[str, Dict[str, str]] = {
    "da": {
        "gloss_1": "standing",
        "gloss_2": "vertically extended",
    },
    "ni": {
        "gloss_1": "sitting",
        "gloss_2": "non-extended",
    },
    "na": {
        "gloss_1": "coming",
        "gloss_2": "approaching",
    },
    "di": {
        "gloss_1": "lying",
        "gloss_2": "horizontally extended",
    },
    "jo": {
        "gloss": "going away",
    },
    "ca": {
        "gloss_1": "absent",
        "gloss_2": "out of sight",
        "source_form": "ka",
    },
}


GENDER_VOWELS: Dict[str, str] = {
    "a": "Fem",
    "i": "Masc",
}



def pluralize_classifier_form(singular_form: str) -> str:
    """
    Build the dictionary-based plural form of a classifier.

    Griffiths (2002):
        niGidi -> niGidiwa
        niGini -> niGiniwa
        niGina -> niGinoa
        niGijo -> niGijoa
        niGida -> niGidoa
    """
    if singular_form.endswith("i"):
        return singular_form + "wa"

    if singular_form.endswith("a"):
        return singular_form[:-1] + "oa"

    if singular_form.endswith("o"):
        return singular_form + "a"

    return singular_form + "wa"


# Preserve the existing public name for converter code that imports it.
pluralize_ng_form = pluralize_classifier_form


def build_bare_deictic_form_map(
    roots: Optional[Mapping[str, Mapping[str, str]]] = None,
    gender_vowels: Optional[Mapping[str, str]] = None,
) -> Dict[str, Dict[str, str]]:
    """Build forms with the pattern GENDER + DEICTIC_ROOT, without nG-.

    Both gendered singulars are listed. Plural forms are generated from the
    masculine (i-) form, and are shared by the two genders, reflecting the
    masculine-shaped plural series. This follows the current Griffiths-based
    inventory; spelling variants are intentionally handled separately.
    """
    roots = roots or DEICTIC_ROOT_GLOSSES
    gender_vowels = gender_vowels or GENDER_VOWELS
    out: Dict[str, Dict[str, str]] = {}

    for root, gloss_info in roots.items():
        for vowel, gender in gender_vowels.items():
            singular = f"{vowel}{root}"
            out[singular] = {
                "standard_form": singular,
                "upos": "DET",
                "xpos": "D",
                "feats": f"Gender={gender}|Number=Sing|PronType=Dem",
                "gender": gender,
                "number": "Sing",
                "deictic_root": root,
                **dict(gloss_info),
            }

        masculine_singular = f"i{root}"
        plural = pluralize_classifier_form(masculine_singular)
        out[plural] = {
            "standard_form": plural,
            "upos": "DET",
            "xpos": "D",
            "feats": "Gender=Masc|Number=Plur|PronType=Dem",
            "gender": "Masc",
            "number": "Plur",
            "deictic_root": root,
            **dict(gloss_info),
        }

    return out

def build_ng_deictic_form_map(
    roots: Optional[Mapping[str, Mapping[str, str]]] = None,
    gender_vowels: Optional[Mapping[str, str]] = None,
) -> Dict[str, Dict[str, str]]:
    """
    Build standard and reduced nG- deictic forms.

    Standard form:
        n + V + G + V + root

    Reduced/non-standard form:
        n + G + V + root

    where V is the gender vowel:
        a = feminine
        i = masculine

    Examples:
        niGida -> nGida
        naGajo -> nGajo

    Returns
    -------
    dict
        A dictionary keyed by the reduced/non-standard spelling. Each value
        contains the corresponding standard form, gender, deictic root, and
        classifier/root gloss information.
    """
    roots = roots or DEICTIC_ROOT_GLOSSES
    gender_vowels = gender_vowels or GENDER_VOWELS

    out: Dict[str, Dict[str, str]] = {}

    for root, gloss_info in roots.items():
        # Singulars contrast in gender and have both standard and reduced
        # spellings.
        for vowel, gender in gender_vowels.items():
            standard_form = f"n{vowel}G{vowel}{root}"
            reduced_form = f"nG{vowel}{root}"
            singular_info = {
                "standard_form": standard_form,
                "standard_lemma": standard_form,
                "upos": "DET",
                "xpos": "D",
                "feats": f"Deixis=Prox|Gender={gender}|Number=Sing|PronType=Dem",
                "gender": gender,
                "number": "Sing",
                "deictic_root": root,
                **dict(gloss_info),
            }
            out[reduced_form] = dict(singular_info)
            out[standard_form] = dict(singular_info)

        # Plural number neutralizes singular gender. Generate just the
        # masculine-shaped plural and its reduced spelling for both genders.
        masculine_singular = f"niGi{root}"
        plural_form = pluralize_classifier_form(masculine_singular)
        reduced_plural_form = "n" + plural_form[2:]
        plural_info = {
            "standard_form": plural_form,
            "standard_lemma": plural_form,
            "upos": "DET",
            "xpos": "D",
            "feats": "Deixis=Prox|Gender=Masc|Number=Plur|PronType=Dem",
            "gender": "Masc",
            "number": "Plur",
            "deictic_root": root,
            **dict(gloss_info),
        }
        out[plural_form] = dict(plural_info)
        out[reduced_plural_form] = dict(plural_info)

    return out


@lru_cache(maxsize=1)
def _determiner_index() -> Dict[str, Dict[str, str]]:
    """Index both paradigms, keeping canonical forms and spelling aliases separate."""
    index = {}
    for paradigm in (build_bare_deictic_form_map(), build_ng_deictic_form_map()):
        for form, entry in paradigm.items():
            bundle = dict(item.split("=", 1) for item in entry["feats"].split("|"))
            bundle["NumClass"] = ROOT_INFO[entry["deictic_root"]]["NumClass"]
            index[form] = bundle
            if bundle["Number"] == "Plur" and form.endswith("oa"):
                index[form[:-1] + "wa"] = bundle
    # Attested typos without reliable correction metadata in the source exports.
    for typo, standard in {"nigijoa": "niGijoa", "nigidiwa": "niGidiwa"}.items():
        index[typo] = index[standard]
    return index


def determiner_features(form: str, xpos: str = "", *, correct_form: str = "",
                        standard_form: str = "") -> Dict[str, str]:
    """Return a fresh FEATS mapping for an exact D paradigm match on a DET."""
    if form.lower().endswith("tawece"):  # Pending #118 and #188.
        return {}
    for candidate in (correct_form, standard_form, form):
        if not candidate:
            continue
        key = normalize_form_for_lookup(candidate.replace("ǥ", "G"))
        if xpos == "DAPL" and key.endswith("taGa"):
            key = key[:-4]
        if key in _determiner_index():
            return _determiner_index()[key].copy()
    return {}


def build_form_corrections_from_ng_deictics(
    ng_map: Optional[Mapping[str, Mapping[str, str]]] = None,
) -> Dict[str, str]:
    """
    Build a simple typo-correction table from the rich nG- deictic mapping.

    This is suitable for feeding converter logic such as:

        lookup_form = FORM_CORRECTIONS.get(surface_form, surface_form)

    The richer metadata should still be kept for documentation and review.
    """
    ng_map = ng_map or build_ng_deictic_form_map()

    return {
        reduced_form: info["standard_form"]
        for reduced_form, info in ng_map.items()
    }


def describe_ng_deictic_form(
    form: str,
    ng_map: Optional[Mapping[str, Mapping[str, str]]] = None,
) -> Optional[Dict[str, str]]:
    """
    Return metadata for a reduced/non-standard nG- form, if known.
    """
    ng_map = ng_map or build_ng_deictic_form_map()
    item = ng_map.get(form)
    return dict(item) if item is not None else None

def correct_ng_deictic_form(form: str) -> Optional[dict]:
    """
    Return correction metadata for reduced nG- deictic forms.

    Example:
        nGida -> niGida
        nGajo -> naGajo
    """
    ng_map = build_ng_deictic_form_map()
    return ng_map.get(form)

def get_standard_form_correction(form: str) -> Optional[dict]:
    """
    Return correction metadata for known morphology-based spelling variants.
    """
    ng_info = correct_ng_deictic_form(form)
    if ng_info is not None:
        return ng_info

    return None

def test_ng_deictic_forms() -> None:
    """
    Print the generated nG- deictic mapping for manual inspection.

    Run:

        python3 kadiweu_morphology.py

    or import and call:

        from kadiweu_morphology import test_ng_deictic_forms
        test_ng_deictic_forms()
    """
    ng_map = build_ng_deictic_form_map()

    print("Reduced/non-standard nG- forms:")
    print_classifier_rows(
        (form, info)
        for form, info in sorted(ng_map.items())
        if form != info["standard_form"]
    )

    print()
    print("Simple form_corrections table:")
    pprint(build_form_corrections_from_ng_deictics(ng_map), sort_dicts=True)

    print()
    print("Bare gender + deictic-root forms (Griffiths-based):")
    print_classifier_rows(sorted(build_bare_deictic_form_map().items()))


def print_classifier_rows(rows: Iterable[tuple[str, Mapping[str, str]]]) -> None:
    """Print classifier entries with a shared column layout."""
    print(f"{'form':10s} {'standard_form':14s} {'features':50s} root  gloss")
    for form, info in rows:
        print(
            f"{form:10s} {info['standard_form']:14s} {info['feats']:50s} "
            f"{info['deictic_root']:4s}  {format_gloss(info)}"
        )


def format_gloss(info: Mapping[str, str]) -> str:
    """
    Format one gloss dictionary for compact display.
    """
    if "gloss" in info:
        return info["gloss"]

    glosses = []
    for key in ("gloss_1", "gloss_2"):
        value = info.get(key)
        if value:
            glosses.append(value)

    return " / ".join(glosses)


if __name__ == "__main__":
    test_ng_deictic_forms()
