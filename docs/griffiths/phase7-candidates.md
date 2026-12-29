# Revisão dos 49 casos com candidatos

O índice contém 34 ocorrências com lemas homógrafos e 15 com correspondências
apenas em formas secundárias (12 em um verbete e 3 em vários). A chave de
cada ocorrência combina o identificador português e o índice do equivalente
a partir de zero. A tabela registra 48 propostas e uma decisão editorial com dois alvos.
A revisão não altera a transcrição nem os vínculos automáticos.

- Para 33 ocorrências com homógrafos, a glosa identifica uma acepção.
  Para *babar*, conservar os dois verbetes de *-awale* (PDF 30).
  No PDF 264, o paradigma I apresenta *dawale* e o T, *yawale* na
  terceira pessoa do singular. São dois verbos relacionados, com
  valências e paradigmas distintos. Ambos conservam o hífen inicial e
  correspondem à mesma forma de citação portuguesa, *babar* (PDF 183).
  O infinitivo português não marca esse contraste de valência. Vincular
  a ocorrência à primeira acepção de cada verbete. Manter a explicação
  *deixando saliva cair* exclusivamente no transitivo. Ver também #200.
- Dois fragmentos completam as expressões de *ainda estava* e *dez*
  já identificadas na revisão dos 65 casos sem candidatos. Contar
  cada expressão uma única vez ao integrar os vínculos.
- Cinco ocorrências correspondem a variantes em lemas conjuntos.
  Para *hora*, comparar *limedi* com a primeira acepção de *limedi(ta)*.
  Nos outros sete casos, indicar a forma dentro do verbete. A referência
  ao verbete que contém a forma não implica sinonímia entre forma e lema.

Em cada linha, s1 indica a primeira acepção e r4 indica a forma no
segmento de índice 4. Para alvos múltiplos, as referências seguem a ordem
dos identificadores. A coluna candidatos_originais conserva os identificadores
encontrados pelo extrator, inclusive quando o alvo proposto está fora da lista.

## Reprodução

Executar na raiz do repositório. Manter o relatório gerado em área privada.
O programa exige um arquivo de saída novo e confere os hashes dos insumos.

```bash
base=data/griffiths
python3 src/griffiths/review_candidates.py \
  "$base/segmented/phase6/readings.jsonl" \
  "$base/reports/phase7/portuguese.jsonl" \
  -o "$base/reports/phase7/candidates.tsv"
```
