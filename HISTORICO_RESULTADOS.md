# Histórico de resultados

Gerado pelo [historico.py](historico.py) a partir dos arquivos em `dados/`. Não editar à mão.

Tokens e tempo são a mediana por questão. A taxa só aparece com 50 questões ou mais, com a margem de erro de 95% em pontos. As versões do prompt estão no [HISTORICO_PROMPTS.md](HISTORICO_PROMPTS.md).

## Só a letra (`avaliar.py`)

| Quando | Modelo | Rascunho | Área | Conjunto | Acertos | Taxa | Cortadas | Tokens | Tempo | Observação |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 19/12/2026 20:42 | qwen3.5:4b | não | Matemática | validação | 9/20 | – | – | – | 0 s |  |
| 19/12/2026 20:43 | qwen3.5:4b | sim | Matemática | validação | 15/20 | – | – | – | 42 s |  |
| 20/12/2026 03:18 | qwen3.5:4b | sim | Matemática | validação | 17/20 | – | 0 | 2096 | 60 s |  |
| 20/12/2026 03:57 | qwen3.5:2b | não | Matemática | validação | 7/20 | – | 0 | 5 | 0 s |  |
| 20/12/2026 03:58 | qwen3.5:2b | sim | Matemática | validação | 17/20 | – | 1 | 3742 | 74 s |  |
| 20/12/2026 14:58 | qwen3.5:2b | não | Matemática | validação | 19/65 | 29% ± 11 | 0 | 5 | 0 s |  |
| 20/12/2026 17:48 | qwen3.5:2b | sim | Matemática | validação | 46/65 | 71% ± 11 | 10 | 6489 | 122 s |  |
| 20/12/2026 20:44 | qwen3.5:4b | não | Matemática | validação | 22/65 | 34% ± 12 | 0 | 5 | 0 s |  |
| 20/12/2026 20:44 | qwen3.5:4b | sim | Matemática | validação | 61/65 | 94% ± 6 | 0 | 1805 | 47 s |  |
| 20/12/2026 22:49 | qwen3.5:4b | não | Linguagens | validação | 92/104 | 88% ± 6 | 0 | 5 | 0 s |  |
| 20/12/2026 22:49 | qwen3.5:4b | não | Humanas | validação | 109/116 | 94% ± 4 | 0 | 5 | 0 s |  |
| 20/12/2026 22:49 | qwen3.5:4b | não | Natureza | validação | 71/90 | 79% ± 8 | 0 | 5 | 0 s |  |
| 20/12/2026 22:49 | qwen3.5:4b | não | Matemática | validação | 22/65 | 34% ± 12 | 0 | 5 | 0 s |  |
| 21/12/2026 02:41 | qwen3.5:4b | sim | Natureza | validação | 88/90 | 98% ± 3 | 0 | 1123 | 31 s |  |

## Com explicação (`explicar.py`)

| Quando | Modelo | Rascunho | Prompt | Área | Conjunto | Acertos | Taxa | Cortadas | Tokens | Tempo | Observação |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 21/12/2026 00:48 | qwen3.5:4b | não | Fase 1 | Matemática e Natureza | validação | 8/10 | – | 0 | 1274 | 37 s |  |
| 21/12/2026 01:41 | qwen3.5:4b | não | Fase 1 | Matemática | validação | 48/65 | 74% ± 11 | 9 | 1352 | 39 s | Limite de 4.096 tokens. Com as 9 cortadas refeitas (rodada das 04:11), fica 53/65 (82%) |
| 21/12/2026 04:11 | qwen3.5:4b | não | Fase 1 | Matemática | validação | 5/9 | – | 0 | 3891 | 103 s | Só as 9 cortadas da rodada das 01:41, com limite de 12.000 tokens |
| 21/12/2026 11:59 | qwen3.5:4b | sim | Fase 1 | Matemática | validação | 60/65 | 92% ± 6 | 1 | 3833 | 110 s |  |
| 21/12/2026 16:53 | qwen3.5:4b | sim | V2 | Matemática e Natureza | validação | 9/10 | – | 0 | 4159 | 119 s |  |
| 21/12/2026 18:32 | qwen3.5:4b | sim | V3 | Matemática e Natureza | validação | 9/10 | – | 0 | 4283 | 119 s |  |
| 21/12/2026 19:17 | qwen3.5:4b | sim | V4 | Matemática e Natureza | treino | 10/10 | – | 0 | 3832 | 108 s | Letras certas, mas 5 explicações ensinavam algo errado |
| 21/12/2026 20:23 | qwen3.5:4b | sim | V5 | Matemática e Natureza | treino | 5/5 | – | 0 | 4013 | 116 s | As 5 questões com erro da rodada das 19:17 |
| 22/12/2026 20:10 | qwen3.5:4b | não | V5 | Matemática | validação | 49/65 | 75% ± 10 | 1 | 735 | 20 s |  |
| 22/12/2026 20:50 | qwen3.5:2b | não | V5 | Matemática | validação | 26/65 | 40% ± 12 | 2 | 558 | 11 s |  |
| 23/12/2026 12:00 | qwen3.5:4b | não | V6 | Matemática e Natureza | treino | 7/10 | – | 0 | 488 | 42 s |  |
| 23/12/2026 12:18 | qwen3.5:4b | não | V7 | Matemática | treino | 1/1 | – | 0 | 363 | 47 s | Interrompida depois da primeira questão, para trocar a regra de arredondamento |
| 23/12/2026 12:19 | qwen3.5:4b | não | V8 | Matemática e Natureza | treino | 11/12 | – | 0 | 439 | 34 s |  |
| 23/12/2026 12:32 | qwen3.5:4b | não | V9 | Matemática e Natureza | treino | 11/12 | – | 0 | 398 | 31 s |  |
| 23/12/2026 12:47 | qwen3.5:4b | sim | V9 | Matemática e Natureza | treino | 12/12 | – | 0 | 5354 | 409 s |  |
| 23/12/2026 18:00 | qwen3.5:4b | sim | V10 | Matemática | treino | 1/1 | – | 0 | 5392 | 157 s | Interrompida depois da primeira questão, porque o PC ia ser usado para outra coisa |
| 23/12/2026 18:47 | qwen3.5:4b | sim | V10 | Matemática e Natureza | treino | 12/12 | – | 0 | 4158 | 117 s |  |
| 23/12/2026 20:26 | qwen3.5:4b | não | V10 | Matemática | validação | 47/65 | 72% ± 11 | 7 | 590 | 16 s |  |
| 23/12/2026 20:59 | qwen3.5:2b | não | V10 | Matemática | validação | 22/65 | 34% ± 12 | 7 | 629 | 12 s |  |
| 24/12/2026 12:41 | qwen3.5:4b | sim | V10 | Matemática | treino | 9/9 | – | 0 | 4878 | 130 s | As 9 questões do treino piloto que faltavam quando a GPU do Colab acabou |
| 24/12/2026 15:13 | stud-ai-piloto-4b | não | V10 | Matemática | validação | 41/65 | 63% ± 12 | 4 | 434 | 12 s | 4B treinado com as 67 explicações do piloto (3 épocas), sem rascunho |
| 24/12/2026 16:54 | stud-ai-piloto-2b-q8 | não | V10 | Matemática | validação | 29/65 | 45% ± 12 | 1 | 458 | 9 s | 2B treinado com as mesmas 67 explicações (3 épocas, Q8_0), sem rascunho |
| 25/12/2026 00:38 | stud-ai-completo-2b-q8 | não | V10 | Matemática | validação | 31/65 | 48% ± 12 | 2 | 390 | 7 s | 2B treinado do zero com 261 explicações (3 épocas, Q8_0), sem rascunho |
| 25/12/2026 00:57 | stud-ai-completo-2b-q8 | não | V10 | Matemática | validação | 27/65 | 42% ± 12 | 2 | 390 | 8 s | Repetição 1 do 2B treinado com 261 |
| 25/12/2026 01:13 | qwen3.5:2b | não | V10 | Matemática | validação | 23/65 | 35% ± 12 | 8 | 672 | 13 s | Repetição 1 do 2B sem treino |
| 25/12/2026 01:41 | stud-ai-completo-2b-q8 | não | V10 | Matemática | validação | 31/65 | 48% ± 12 | 3 | 438 | 8 s | Repetição 2 do 2B treinado com 261 |
| 25/12/2026 01:54 | qwen3.5:2b | não | V10 | Matemática | validação | 28/65 | 43% ± 12 | 7 | 636 | 12 s | Repetição 2 do 2B sem treino |
| 25/12/2026 04:37 | stud-ai-rascunho-2b-q8 | sim | V10 | Matemática | validação | 38/65 | 58% ± 12 | 13 | 4863 | 91 s | 2B treinado com o rascunho do 4B (243 questões, 2ª época, Q8_0) |
| 25/12/2026 07:07 | qwen3.5:2b | sim | V10 | Matemática | validação | 28/35 | – | 3 | 6597 | 125 s | 2B sem treino, com o mesmo prompt. Parou em 35 das 65; nessas 35 o treinado fez 24 |

## Escolha do professor (Colab, com rascunho, 10 questões de validação)

| Modelo | Prompt | Acertos | Taxa | Cortadas | Tokens | Tempo |
| --- | --- | --- | --- | --- | --- | --- |
| qwen3.5:4b | V1 | 10/10 | – | 0 | 3041 | 62 s |
| qwen3.5:9b | V1 | 10/10 | – | 0 | 2834 | 116 s |

Nota média do Heitor na revisão cega: 4B 9,04 e 9B 8,75.

## Conferidor (`conferir.py`)

| Quando | Conferidor | Rodada conferida | Aprovadas | Observação |
| --- | --- | --- | --- | --- |
| 21/12/2026 20:06 | qwen3.5:4b | 21/12/2026 19:17 | 1/1 | Teste interrompido, com thinking ligado |
| 21/12/2026 20:16 | qwen3.5:4b | 21/12/2026 19:17 | 5/10 |  |
| 21/12/2026 20:33 | qwen3.5:4b | 21/12/2026 20:23 | 4/5 |  |
| 24/12/2026 13:09 | qwen3.5:4b | 24/12/2026 12:41 | 6/9 |  |
| 24/12/2026 13:13 | qwen3.5:4b | Colab, 24/12/2026 | 65/81 |  |
| 24/12/2026 22:24 | qwen3.5:4b | Kaggle, 24/12/2026 | 185/246 | As 246 do Kaggle. Relidas pelo Claude: saíram 52, e 24 delas o conferidor tinha aprovado |
