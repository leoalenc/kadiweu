# Fase 7 — Verbetes sem vínculo em linked-v1

O arquivo de decisões cobre os 187 identificadores com lista de vínculos
vazia. Os grupos são classificações editoriais para triagem. Cada verbete
recebe um grupo principal, mesmo quando permite várias análises. A ação
“manter” preserva a edição atual e não exclui investigações futuras.

Na raiz do repositório, com a pasta de consulta privada já configurada,
escolha um destino novo para o relatório. O script confere os hashes dos
três insumos e não altera o índice.

```bash
b=data/griffiths
python3 src/griffiths/audit_unlinked.py "$b/segmented/phase6/readings.jsonl" \
    "$b/reports/consultation/linked-v1" -o "$b/reports/consultation/unlinked-187.tsv"
```

## Evidência

- Nenhum lema coincide integralmente com um equivalente da extração
  portuguesa, normalizados apenas NFC e espaços. A comparação preserva
  hífen, maiúsculas, acentos e duração vocálica.
- 69 verbetes aparecem entre os candidatos iniciais por meio de outras
  formas. Os outros 118 não aparecem nessa lista. Entre esses 118, a
  triagem atribuiu 84 à fauna, à flora ou a produtos vegetais.
- O relatório separa a candidatura original, a ocorrência do lema entre
  formas de outro verbete ligado e a coincidência de uma acepção inteira
  com uma entrada portuguesa (sem distinguir maiúsculas). Os critérios
  podem coincidir. Nenhum implica por si só equivalência lexical.
- Nos PDFs 47, 51 e 77, comparar as formas de ir com o paradigma do
  PDF 276. O vínculo de *-igo* com estar pronto não se transfere a elas.
  No PDF 166, *otota* remete a *-o(te)*. O PDF 331 registra a forma no
  paradigma de *-o(ta)*. Conservar a remissão impressa e anotar o contraste.
- No PDF 27, verificar a separação de lema e plural em um único segmento
  tipográfico. A eventual correção não cria uma linha no índice português.
- As duas decisões editoriais estão em `phase7_editorial_links.tsv`. A TBP registra ambas as grafias
  em cada caso e pode refletir a própria fonte. Não constitui confirmação
  independente.

O relatório é privado. Uma eventual ampliação do vocabulário deve distinguir
equivalentes editoriais de ocorrências impressas.

## Relações editoriais sobre linked-v1

Cada relação aponta da ocorrência portuguesa e do alvo original para um
verbete adicional. O índice começa em zero. O relatório continua a contar
as 187 entradas sem vínculo direto na edição original. Não modifica os JSONL.

- *Bagre* (PDF 183). A associação provisória parte de *ǥapiloǥo*, forma
  citada no segmento r5 de *walokeni* (170), e aponta para *ǥapiiloǥo*
  (62). Conservar i e ii. A segunda ocorrência, *walokeni*, permanece
  independente.
- *Algodão* (PDF 180). A grafia impressa remete a *gotamoǥo* (59).
  Registrar esse verbete como possível variante do principal *ǥotamoǥo*
  (69), que documenta o plural *ǥotamokijadi*. A preferência é editorial.
  Não generalizar a alternância inicial nem copiar o plural para a variante.
