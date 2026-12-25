#!/usr/bin/env python3
"""Generate a private offline concordance for reviewing candidate boundaries."""
import argparse
from html import escape
import json
from pathlib import Path

HEADER = """<!doctype html><html lang="pt-BR"><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Griffiths · revisão de verbetes</title>
<style>
body{max-width:860px;margin:auto;padding:0 4%;background:#faf8f2;color:#162f32;font:18px/1.48 Georgia,serif}
header{position:sticky;top:0;background:#faf8f2;padding:14px 0;border-bottom:2px solid #16625b}
h1{font-size:24px;margin:0}small,label,input,aside,summary{font:14px/1.5 system-ui,sans-serif}
input[type=search]{padding:8px;width:45%;border:1px solid #59827b;border-radius:5px}
article{padding:16px 0;border-bottom:1px solid #ccd2c8;scroll-margin-top:170px}
article[data-status=adjudicated] aside{color:#14634f}aside{color:#8a3f18}small,summary{color:#41625c}summary{cursor:pointer}
.head,.head_exception{color:#00675e;font-size:22px}.subentry_candidate{margin-left:1.6em}
.continuation{margin-left:1em}.label,.note,.loan_note{font-size:16px}
</style><header><h1>Griffiths (2002) · Kadiwéu–Português</h1>
<small>Segmentação provisória · busca literal em todo o texto · páginas do PDF</small><br>
<input type="search" id="q" aria-label="Busca" placeholder="Forma ou trecho em português">
<select id="flag" aria-label="Estado da revisão"><option value="">Todos</option>
<option value="adjudicated">Revisados</option><option value="pending">Pendentes</option>
<option value="unreviewed">Sem sinalização</option></select> · <small id="count"></small>
</header><details><summary>Como ler esta prévia</summary>
As linhas seguem as colunas do PDF. O recuo sugere uma subdivisão. O itálico foi preservado.
A busca distingue ǥ de g. Os sinais de revisão indicam rótulo não detectado, numeração
irregular, tipografia excepcional ou mudança de coluna.</details>"""
END = """<script>
const q=document.querySelector('#q'), flag=document.querySelector('#flag');
const data=Array.from(document.querySelectorAll('article'),a=>[a,a.textContent.toLowerCase()]);
function filter(){let n=0;for(const [a,t] of data){
a.hidden=(flag.value&&a.dataset.status!==flag.value)||!t.includes(q.value.toLowerCase());
if(!a.hidden)n++}document.querySelector('#count').textContent=n+' / '+data.length}
q.oninput=flag.onchange=filter;filter()
</script></html>"""


def preview(e):
    review = e.get("review", {})
    state = review.get("status", "pending" if e["flags"] else "unreviewed")
    flags = ""
    if state == "adjudicated":
        labels = {"source_label_absent":"sem rótulo na fonte",
                  "source_typographical_exception":"tipografia excepcional",
                  "source_numbering_irregularity":"numeração irregular na fonte",
                  "cross_column_confirmed":"continuação na coluna seguinte"}
        flags = "Revisado · " + escape(labels[review["decision"]])
    elif state == "pending":
        flags = "Pendente · " + escape(", ".join(e["flags"]) or "registro alterado")
    parts = ['<article id="%s" data-status="%s">' % (escape(e["id"]), escape(state))]
    place = None
    for line in e["lines"]:
        where = line["page"], line["column"]
        if where != place:
            parts.append("<small>PDF %d · coluna %d · %s</small>" % (*where, escape(e["id"])))
            place = where
        pieces = []
        for r in line["runs"]:
            word = escape(r["text"])
            if r["italic"]:
                word = "<i>" + word + "</i>"
            if r["bold"]:
                word = "<b>" + word + "</b>"
            pieces.append('<span class="%s" title="%s">%s</span>' %
                          (escape(r["role"]),escape(r["role"]),word))
        parts.append('<div class="%s">%s</div>' % (escape(line["kind"]), " ".join(pieces)))
    return "\n".join(parts + ["<aside>"+flags+"</aside></article>"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entries",type=Path)
    parser.add_argument("-o","--output",type=Path,required=True)
    args = parser.parse_args()
    with args.entries.open(encoding="utf8") as src, args.output.open("x",encoding="utf8") as out:
        print(HEADER,file=out)
        for line in src:
            print(preview(json.loads(line)),file=out)
        print(END,file=out)
