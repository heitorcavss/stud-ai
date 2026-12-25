# stud-ai

Um tutor de Matemática para vestibulandos que **explica o passo a passo**, e não só acerta a letra.
Ele usa um modelo aberto e pequeno (Qwen 3.5, de 4 bilhões de parâmetros) e roda inteiro num notebook comum, sem internet.

O projeto tenta responder a uma pergunta: **dá para melhorar um modelo pequeno treinando com poucas centenas de explicações?**

## Resumo dos resultados

- **O modelo de 4B sem treino já serve de tutor.** Pensando antes de responder, ele acertou **60 de 65** questões de
  Matemática do ENEM 2022 a 2024 (92% ± 6), com explicação, em cerca de 2 minutos por questão.
- **O que mais aumenta o acerto é deixar o modelo pensar.** No 2B, nas mesmas 35 questões e com o mesmo prompt, foram
  28 acertos com rascunho, contra 13 a 17 sem.
- **O treino não provou ganho de acerto.** Foram quatro treinos, de dois jeitos diferentes, e em nenhum a vantagem
  foi grande o bastante para descartar a sorte.
- **O treino mudou outras coisas.** O 2B treinado só com explicações responde em quase metade do tempo e deixa menos
  respostas pela metade.

## Um exemplo

Explicação do 4B com rascunho, sem edição (ENEM 2020, uma questão fora da avaliação):

> A caixa-d'água de um edifício terá a forma de um paralelepípedo retângulo reto com volume igual a 28 080 litros. Em uma
> maquete que representa o edifício, a caixa-d'água tem dimensões 2 cm × 3,51 cm × 4 cm. Dado: 1 dm³ = 1 L.
> A escala usada pelo arquiteto foi: A) 1 : 10 · B) 1 : 100 · C) 1 : 1 000 · D) 1 : 10 000 · E) 1 : 100 000

**O que a questão quer:** Encontrar o fator de escala linear do modelo em relação ao objeto real, usando os volumes dados.

**O que a gente tem:**
- Volume real: 28 080 L
- Dimensões modelo: 2 cm × 3,51 cm × 4 cm
- Conversão: 1 dm³ = 1 L

**A ideia por trás:** Para achar a escala linear, primeiro calculamos o volume do modelo e depois encontramos a raiz cúbica
da relação entre os volumes. Se a medida muda $k$ vezes, o volume muda $k^3$.

**Resolvendo:** Primeiro, a gente multiplica as dimensões para achar o volume do modelo em centímetros cúbicos.

$$V_{modelo} = 2 \times 3{,}51 \times 4$$
$$V_{modelo} = 28{,}08$$

Depois convertemos o volume real para o mesmo sistema de unidades (cm³).

$$V_{real} = 28\,080 \text{ L} \times 1\,000 \frac{\text{cm}^3}{\text{L}}$$
$$V_{real} = 28\,080\,000 \text{ cm}^3$$

Em seguida, dividimos o volume real pelo volume do modelo para achar a proporção dos volumes.

$$\frac{V_{real}}{V_{modelo}} = \frac{28\,080\,000}{28{,}08}$$
$$\frac{V_{real}}{V_{modelo}} = 1\,000\,000$$

Por fim, extraímos a raiz cúbica desse resultado para achar a escala linear ($k$).

$$k = \sqrt[3]{1\,000\,000}$$
$$k = 100$$

**Conferindo:** O valor encontrado é uma escala de 1 unidade no modelo para 100 unidades na realidade. Isso corresponde à
alternativa B.

Resposta: B

## Como foi medido

- **Questões:** [Alvorada-bench](https://huggingface.co/datasets/HenriqueGodoy/Alvorada-bench) (licença MIT), só com texto.
  A avaliação usa as 65 questões de Matemática sem figura do ENEM 2022, 2023 e 2024. Nenhuma delas entrou no treino.
- **Comparação:** sempre os dois modelos nas mesmas questões, com o mesmo prompt, o mesmo limite de tokens e a mesma
  compressão.
- **Critério escrito antes:** o que contaria como "o treino ajudou" foi anotado no [PLANO.md](PLANO.md) antes de cada
  medição do 2B.
- **p** é a chance de aparecer uma diferença pelo menos desse tamanho só por sorte. Abaixo de 0,05, conta como prova.

"Rascunho" é o *thinking*: o texto em que o modelo pensa antes de escrever a resposta.

### Pensar antes de responder

| Modelo | Prompt | Sem rascunho | Com rascunho | p |
|---|---|---|---|---|
| 4B | o da primeira fase | 53/65 | **60/65** | 0,04 |
| 2B | o do professor (V10) | 14, 13 e 17 de 35 (três rodadas) | **28/35** | de 0,001 a 0,013 |

O preço é o tempo. No 4B, a mediana foi de 39 para 110 segundos por questão.

### Treinar

O 4B resolveu questões de provas antigas com rascunho. As explicações que chegaram à letra certa foram revisadas, e as
aprovadas viraram material de treino (LoRA em 16 bits, no Kaggle).

| Treino | Exemplos | Sem treino | Treinado | p | Conclusão |
|---|---|---|---|---|---|
| 4B, só com a explicação | 67 | 47/65 | 41/65 | 0,24 | não melhorou |
| 2B, só com a explicação | 67 | 22/65 | 29/65 | 0,14 | bom sinal, sem prova |
| 2B, só com a explicação | 261 | 23 e 28 de 65 | 27 e 31 de 65 | 0,33 | bom sinal, sem prova |
| 2B, com rascunho e explicação | 243 | 28/35 | 24/35 | 0,34 | não melhorou |

Os três primeiros foram medidos sem rascunho, e o último, com rascunho.

- **Uma rodada que daria prova ficou de fora da conclusão.** A primeira medição do 2B com 261 exemplos deu 31 contra 22
  (p = 0,035). Como as respostas têm sorteio, os dois foram medidos mais duas vezes cada, e a regra era contar só as
  rodadas novas. A vantagem caiu de 9 para 3,5 questões em média.
- **O último treino foi medido pela metade.** O treinado fez as 65 questões e acertou 38, mas o original parou em 35.
  Mesmo que o original errasse todas as 30 que faltaram, o treinado não chegaria a p < 0,05.
- **Mais rápido:** o 2B treinado com 261 explicações fez as 65 questões em cerca de 15 minutos, contra 28 do original. Nas
  duas rodadas somadas, foram 5 respostas cortadas, contra 15.

## Limitações

- **São só 65 questões.** A margem passa de 10 pontos em quase todas as medições, então um ganho pequeno não aparece. As
  mesmas questões também foram usadas várias vezes.
- **Só Matemática e só texto.** As três provas somam 135 questões de Matemática, e 65 entraram. As outras têm figura ou
  vieram com o texto quebrado no dataset.
- **Os 60 de 65 são com o prompt da primeira fase.** O prompt final do professor (V10) com rascunho ainda não foi medido
  no 4B nas 65 questões. Sem rascunho, ele fez 47.
- **Letra certa não garante explicação certa.** O modelo às vezes acerta a letra com um erro no caminho.
- **A revisão do material de treino foi feita por uma IA** (o Claude), e não por um professor de Matemática.
- **O modelo pode ter visto essas provas antes.** Elas são públicas, e não dá para saber se estavam no treino original do Qwen.

## Como rodar

Precisa do [Ollama](https://ollama.com) e do Python. O projeto foi testado no Windows 11 com uma RTX 3050 de 6 GB.

```powershell
ollama pull qwen3.5:4b
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Um quiz com três questões de exemplo, que já vêm no repositório:

```powershell
python quiz.py --arquivo questoes/exemplo.json
```

O quiz é uma demonstração simples: o modelo recebe o gabarito e explica a resposta, com um prompt mais curto que o do professor.

Para usar as provas de verdade, baixe o `questions_data.csv` do
[Alvorada-bench](https://huggingface.co/datasets/HenriqueGodoy/Alvorada-bench) para `dados/alvorada/` e rode:

```powershell
python preparar_dados.py
python quiz.py --area Matemática
```

Para o tutor resolver sem ver o gabarito, que é como ele foi avaliado:

```powershell
python explicar.py --professor --pensar --ids enem_2024-2_q_140
```

A explicação fica salva em `dados/explicacoes/`.

## O que tem aqui

| Arquivo | Para que serve |
|---|---|
| [preparar_dados.py](preparar_dados.py) | limpa as questões e separa treino e validação |
| [avaliar.py](avaliar.py) | mede o acerto só com a letra |
| [explicar.py](explicar.py) | gera as explicações e mede o acerto |
| [prompts.py](prompts.py) | o prompt do professor |
| [conferir.py](conferir.py) | relê as explicações à procura de erro de conteúdo |
| [montar_treino.py](montar_treino.py) | junta as explicações aprovadas para o treino |
| [historico.py](historico.py) | monta o histórico de resultados |
| [quiz.py](quiz.py) | o quiz |
| [notebooks/](notebooks) | escolha do professor, geração das explicações e treinos |

Mais detalhes: [PLANO.md](PLANO.md) (andamento e decisões), [HISTORICO_RESULTADOS.md](HISTORICO_RESULTADOS.md) (todas as
medições) e [HISTORICO_PROMPTS.md](HISTORICO_PROMPTS.md) (todas as versões do prompt).

## Próximos passos

- Medir o 4B com o prompt final e com rascunho.
- Usar o prompt do professor no quiz.
- Avaliar em provas novas, começando pelas do ENEM PPL.
- Pedir a um professor de Matemática que revise uma amostra das explicações.
