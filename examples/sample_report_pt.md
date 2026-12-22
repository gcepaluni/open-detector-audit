> Exemplo gerado com `oda run --texts examples/sample_texts --routes orig --detector mock --lang pt`. O detector `mock` é fictício e serve só para mostrar o formato do relatório; nenhum número aqui descreve um produto real.

# Relatório de auditoria de detector — mock

Data: 2026-12-22 · Trechos escritos por humanos: 1 · Limiar de alerta: pontuação >= 0.5

Todos os trechos desta auditoria foram escritos por pessoas. Qualquer trecho sinalizado pelo detector é um **falso positivo**: uma acusação contra um autor humano.

| Rota | Trechos | Sinalizados | Taxa de falso positivo | Intervalo 95% | Pontuação média |
|---|---|---|---|---|---|
| ORIG | 1 | 0 | 0.0% | 0.0%–79.3% | 0.45 |

## O que isso significa

- Nenhum trecho humano foi sinalizado nesta amostra. Em amostras pequenas, isso não prova que a taxa seja zero; observe o limite superior do intervalo.
- `ORIG` é o texto conforme enviado. `MT:<idioma>` é o mesmo texto após tradução de ida e volta, como ocorre quando o autor redige em outro idioma.
- Repita esta auditoria após qualquer atualização do fornecedor: modelos atrás de uma API podem mudar sem aviso.

## Política sugerida

1. Nunca puna ninguém apenas com base na pontuação de um detector.
2. Antes de adotar um detector, audite-o nos textos da sua instituição e publique a taxa de falso positivo.
3. Garanta a todo autor sinalizado o direito de contestação antes de qualquer consequência.
4. Reaudite ao menos uma vez por semestre e sempre que houver mudança no modelo do fornecedor.
