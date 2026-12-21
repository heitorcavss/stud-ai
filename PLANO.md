# Plano do stud-ai

As regras do projeto estão no [MEMORY.md](MEMORY.md).

## Fase 0: Dados ✅

- [x] Baixar o Alvorada-bench (4.515 questões)
- [x] `preparar_dados.py`: área pela posição no ENEM, remoção de duplicadas, filtros de fórmula quebrada e revisão manual
- [x] Validação = ENEM 2022 a 2024, provas inteiras (65 questões de Matemática sem figura). Treino = o resto (3.902 questões)

## Fase 1: Medir os modelos base ✅

- [x] `avaliar.py`, com margem de erro, marcação de respostas cortadas e contagem de tokens
- [x] Referência dos modelos do Alvorada nas mesmas questões
- [x] 2B e 4B, com e sem thinking, em Matemática
- [x] 4B sem thinking em todas as áreas, e com thinking em Natureza
- [x] `explicar.py`, 10 explicações revisadas e rubrica v2
- [x] Explicação sem thinking nas 65 questões de Matemática

### Números (validação: ENEM 2022–2024, só questões sem figura)

| Modelo e forma | Matemática (65) | Natureza (90) | Humanas (116) | Linguagens (104) |
|---|---|---|---|---|
| 2B, só a letra | 29% | – | – | – |
| 2B, thinking | 71% | – | – | – |
| 4B, só a letra | 34% | 79% | 94% | 88% |
| 4B, explicação sem thinking | 82% | – | – | – |
| 4B, thinking | 94% | 98% | – | – |
| 4B, thinking + explicação | 92% | – | – | – |
| o3 (Alvorada, referência) | 97% | 99% | 99% | 97% |

Margem de erro: ±3 a ±12 pontos, conforme o número de questões e o acerto.
O 2B com thinking teve 10 respostas cortadas em 16 mil tokens; o 4B, nenhuma.
Mediana de tokens com thinking em Matemática: 2B 6,5 mil, 4B 1,8 mil.

4B em Matemática, nas mesmas 65 questões:

| Formato | Acerto | Tokens (mediana) | Tempo (mediana) |
|---|---|---|---|
| Só explicação | 53 (82%) | 1,4 mil | 39 s |
| Só rascunho (thinking) | 61 (94%) | 1,8 mil | 47 s |
| Rascunho + explicação | 60 (92%) | 3,8 mil | 110 s |

- Rascunho + explicação contra só explicação: acerta 8 a mais e erra 1 a mais. Pensar antes de explicar ajuda.
- Contra só rascunho: diferença de uma questão, que é ruído. Uma questão foi cortada nos 16 mil tokens.
- Em todos os formatos o 4B erra a q155 e a q173 de 2023. Com thinking, também erra a q159 de 2024.
- No PC local, rascunho + explicação leva quase 2 minutos por questão. Encurtar isso pode ser um objetivo do treino.

Limitações:
- Só questões de texto, cerca de 70% de cada prova.
- Os modelos podem ter visto essas provas no pré-treino.
- No Alvorada, os modelos responderam só com JSON, então a comparação com eles é aproximada.

## Fase 2: Treino ⬜

- [x] Medir rascunho + explicação juntos (`explicar.py --pensar`): 92% em Matemática, empatado com o
  só rascunho, mas com o dobro do tempo. É o formato do tutor.
- [ ] Notebook 1 no Colab: teste do caminho inteiro (treinar → converter para GGUF → carregar no Ollama)
- [ ] Prompt do professor seguindo a rubrica v2: linguagem de aluno, conceito explícito, texto curto
- [ ] Notebook 2: o professor gera as explicações do treino, e a gente guarda só as que chegam no gabarito
- [ ] Treinar o 4B (principal) e o 2B (comparação) com LoRA
- [ ] Avaliador automático das explicações com a rubrica, conferido com uma amostra revisada à mão

## Fase 3: Avaliar o modelo treinado ⬜

- [ ] Rodar o `avaliar.py` e o `explicar.py` nos modelos treinados
- [ ] Montar a tabela 2×2 (antes e depois do treino, 2B e 4B), com comparação pareada nas mesmas questões

## Depois ⬜

- [ ] Teste final: ENEM 2026 e PPL 2025/2026, extraídos dos PDFs do INEP
- [ ] Trocar o ENEM 2022 e 2023 da validação pela PPL 2022 a 2024 e devolver esses anos ao treino
- [ ] Questões com imagem (`maritaca-ai/enem`, BLUEX)
- [ ] `quiz.py` com o modelo treinado, como demonstração
- [ ] Apresentação para o professor

## Decisões em aberto

- O professor vai ser o Qwen 3.5 9B ou o próprio 4B gerando várias explicações (autodestilação)?
- Como fazer o modelo avisar quando não tem certeza, em vez de explicar errado?
