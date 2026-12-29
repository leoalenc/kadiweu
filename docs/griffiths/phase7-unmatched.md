# Phase 7 review of unmatched equivalents

Run from the repository root with the audited Phase 6 and Phase 7 files.

```bash
base=data/griffiths
python3 src/griffiths/review_unmatched.py \
  "$base/segmented/phase6/readings.jsonl" \
  "$base/reports/phase7/portuguese.jsonl" \
  -o "$base/reports/phase7/unmatched-review.tsv"
```

The script checks both SHA-256 digests and requires a new output path.
Keep the rendered TSV private. The versioned table identifies each occurrence
by reverse ID and zero-based equivalent index. It covers all 65 occurrences
without candidates. Four alignments are adjudicated and 61 remain proposals.
Comparison IDs can include contrasting forms. No link is automatically accepted.
The PDF columns count pages from 1 including front matter. Appendix references
provide supplementary evidence and may show different spelling.

For *ainda estava*, *almoço* and *dez*, read the next equivalent in the same
record together with the unmatched fragment. Each pair reproduces a forward
headword after whitespace normalization. The next fragments already have
candidates of their own. For *pessoa preguiçosa*, the printed string equals
two concatenated headwords with the same gloss. Preserve the source in both
situations. Review the grouping before regenerating backlinks.

The 4,415 reverse occurrences and 4,415 forward senses count different units.
For example, *mamão* and *papaia* index one sense of *japayo*. Conversely,
*derrubar* and *fazer cair* each list both variants of a single two-sense
headword. A future alignment should permit multiple links per sense and
record which source fragments each link covers.

## Flexão possessiva em quatro ocorrências

Griffiths (2002, p. 337, PDF 342, Quadro 1) descreve os prefixos dos
substantivos presos. A coluna de comparação indica a base proposta.
A segmentação é editorial. O vocabulário conserva a grafia original.

| Vocabulário (PDF) | Análise proposta | Base (PDF) | Acepção |
|---|---|---|---|
| maneira de viver (sua), 212 | ǥad- + akatigi | -akatigi, 18 | 1, maneira de viver |
| defeito, 194 | ni- + beyacaǥajegi | -beyacaǥajegi, 34 | única, defeito, mancha |
| mancha, 212 | ni- + beyacaǥajegi | -beyacaǥajegi, 34 | mesma acepção |
| pluma, 223 | n- + amodi | -amodi, 22 | 2, pluma, pena |

Antes de vogal, ǥad- ocorre nas duas linhas de segunda pessoa do quadro.
A glosa *sua* não determina o número do possuidor. Compare-se
*ǥodakatigi* (PDF 64), com possuidor de primeira pessoa do plural.

Na linha “possuidor desconhecido”, o quadro registra ni- e # antes de
consoante e n- antes de vogal. As formas *libeyacaǥajegi* (PDF 106) e
*lamodi* (PDF 99) ilustram o contraste com li- e l-. A análise de
*namodi* depende da glosa. O vocabulário distingue *palha* (PDF 219)
de *pluma* (PDF 223). O verbete *-namodi* (PDF 129) inclui *inamodi*
‘minha palha’. Nesse paradigma, o n pertence à base.

Estas propostas não autorizam a remoção automática de prefixos ou hífens.
A contagem de 65 ocorrências sem correspondência automática permanece
inalterada. As propostas não modificam os vínculos gerados pelo extrator.

## Quatro alinhamentos adjudicados

As páginas abaixo seguem a numeração do PDF. A adjudicação diz respeito ao vínculo lexical.
As explicações das divergências são hipóteses editoriais.

- **abana** (178). A linha anterior, *abalar -igike*, motiva a
  proposta de *abanar* como forma de citação portuguesa. Conservar
  *abana* na transcrição. A forma *-apileǥe* corresponde à sequência que segue
  o *y-* de *yapileǥe* (173), verbo intransitivo com a glosa “(cachorro)
  abanando rabo”. O Quadro 3 (242) admite *y-* na terceira pessoa em
  certas subclasses. Falta um paradigma específico para confirmar a análise.
- **ainda mais** (179). A primeira alternativa, *epaanaǥa* (53), já
  consta do índice. A segunda, *eǥepaanaǥa*, difere de *jeǥepaanaǥa*
  (93) apenas pelo *j* inicial. Ambos os advérbios têm também a acepção
  “cada vez mais”. Sob essa glosa (186), aparecem na mesma ordem, com
  *j* na segunda forma. A proposta diz respeito à primeira acepção.
- **distribuir** (196). A primeira alternativa, *-edia*, corresponde
  à segunda acepção do verbete da página 46. Esse verbete remete a
  *-nedia(tiniwace)* (133). Para a segunda alternativa, *-edia(tiniwace)*,
  propõe-se esse último lema, também registrado no paradigma da página
  313. A TBP registra *inediatiniwace* e *nediatiniwace*. A coincidência
  não garante independência entre as fontes.
- **veado** (237). Entre *ǥalecani* e *oticaǥanigo*, lê-se
  *ǥaǥalecaniwa*. Deslocar o primeiro *ǥa* para o fim produz
  *ǥalecaniwaǥa* “veado mateiro” (61). O verbete *ǥalecani* distingue
  o animal menor do maior. A glosa genérica não resolve a identificação.
  O primeiro equivalente já é *ǥalecani*. A ausência de
  indicação de possuidor enfraquece a leitura possessiva da segunda
  forma. Adota-se o vínculo com *ǥalecaniwaǥa* por provável transposição.
