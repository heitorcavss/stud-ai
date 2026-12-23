# Memória do projeto

Regras e contexto para quem trabalha no stud-ai, incluindo o Claude.
O andamento e os números ficam no [PLANO.md](PLANO.md).

## O projeto

Um tutor para vestibulandos que **explica e dá apoio**, e não só acerta a letra.
Ele roda localmente e é feito com fine-tuning de um modelo open weight pequeno.

- Modelo principal: `qwen3.5:4b`. Comparação: `qwen3.5:2b`. Os dois rodam pelo Ollama.
- O treino e a geração das explicações do professor rodam no Google Colab.
  A avaliação e o uso rodam no PC local (RTX 3050 Laptop, 6 GB de VRAM).
- Objetivo de curto prazo: um projeto apresentável para um professor, com comparação clara,
  margem de erro e limitações ditas explicitamente. Não é um produto.

## Como trabalhar

- Respostas e textos em português do Brasil.
- O Heitor já programa bem em Python: explicações de código curtas e diretas.
- Rodar os scripts com `.venv\Scripts\python.exe -X utf8 <script>.py`.
- **Guardar sempre o histórico.** Toda versão do prompt do professor entra no
  [HISTORICO_PROMPTS.md](HISTORICO_PROMPTS.md), com o texto completo, o motivo e o resultado, antes de rodar.
  Depois de cada medição, rodar o `historico.py`, que refaz o [HISTORICO_RESULTADOS.md](HISTORICO_RESULTADOS.md).
  Resultados antigos em `dados/` não são apagados nem sobrescritos.
- **Rodadas longas na GPU** (mais de alguns minutos) só começam quando o Heitor autorizar,
  porque ele usa o PC para outras coisas.

## Git

- Uma branch `feat/...` por mudança.
- Commitar só quando o Heitor pedir. "Junta e faz push" = merge fast-forward na `main` + push.
- **Commits só com a autoria do Heitor. Não incluir a linha `Co-Authored-By` do Claude.**
- Nunca commitar `dados/`: está no `.gitignore` e o repositório é público.
- Nunca fazer `git add` ou commit a partir de `C:\Users\heito`. A pasta pessoal também é um
  repositório git e contém `.ssh` e outros arquivos privados.

## Dados

- Fonte: [Alvorada-bench](https://huggingface.co/datasets/HenriqueGodoy/Alvorada-bench)
  (licença MIT), só texto. O próprio dataset já tirou as questões com imagem.
- `preparar_dados.py` gera `dados/processado/treino.jsonl` e `validacao.jsonl`.
  - Validação: ENEM 2022, 2023 e 2024, provas inteiras. Treino: o resto.
  - Teste final: ENEM 2026 e PPL 2025/2026, a extrair dos PDFs do INEP.
    O modelo nunca pode ter visto essas provas.
  - Plano: quando a PPL for extraída, trocar o ENEM 2022 e 2023 da validação pela PPL 2022–2024.
- No ENEM, a área sai da **posição da questão na prova**, não do rótulo do dataset.
- Na validação, **só sai questão objetivamente quebrada**, com revisão manual
  (lista `EXCLUIR_MANUAL`). Questão difícil não é questão quebrada.
  Questões que dependem de imagem sem o filtro pegar vão em `FIGURA_MANUAL`.
- Questões com imagem ficam para depois (candidatos: `maritaca-ai/enem`, BLUEX).

## Como medir

- `avaliar.py`: taxa de acerto com margem de erro, tokens, tempo e respostas cortadas.
  Contexto de 20.480 tokens e limite de 16.384 com thinking.
- `explicar.py`: explicações didáticas para revisar com a rubrica abaixo.
- Sempre comparar modelos **nas mesmas questões** e com os mesmos limites.
- Números do Alvorada só servem de referência aproximada: lá os modelos tinham que responder
  só com JSON, sem espaço para raciocinar.

## O que é uma boa explicação (rubrica v2, revisada pelo Heitor)

1. **Correção:** resposta errada é reprovada. Na dúvida, é melhor avisar do que explicar errado.
2. **Linguagem de aluno:** analogias e palavras do dia a dia ("experiência", "simulador de treino").
3. **Passo a passo:** todos os passos da resolução aparecem.
4. **Conceito explícito:** quando a questão depende de conteúdo, definir o conceito antes de usar.
5. **Alternativas erradas:** só se o aluno pedir. A explicação normal não comenta.
6. **Português e tamanho:** sem erros e sem enrolação.

Equação quebrada no enunciado (vinda do dataset) não conta contra o modelo.
