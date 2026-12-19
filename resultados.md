# Resultado da análise defensiva

**18 eventos sintéticos** · 2 casos de prioridade alta · 2 casos para revisão

O instante indica quando o caso atingiu a maior prioridade registrada.

| Estação | Processo | Categoria | Instante | Prioridade |
|---|---|---|---:|---|
| PC-01 | P01 | arquivos | 21 s | Alta |
| PC-02 | P02 | arquivos | 76 s | Revisar |
| PC-03 | P03 | entrada | 152 s | Alta |
| PC-04 | P04 | entrada | 180 s | Revisar |

## Verificação de cópias fictícias

| Cópia | Ausentes | Conteúdo diferente | Extras | Resultado |
|---|---|---|---|---|
| copia_A | entrega.txt | estoque.txt | — | Divergente |
| copia_B | — | — | — | Idêntica à referência |

A classificação indica o que investigar primeiro. Uma saída bloqueada não comprova transmissão. A comparação das cópias verifica apenas os textos do JSON.

[Método e interpretação](README.md) · [Eventos](eventos.csv) · [Cópias](copias.json)
