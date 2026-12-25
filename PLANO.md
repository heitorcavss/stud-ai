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

## Fase 2: Treino ✅ (encerrada em 25/12/2026, sem ganho de acerto provado)

**Foco (decidido em 2026-12-21):** explicar bem **direto, sem rascunho**, de forma assertiva e rápida.
O professor pensa antes de explicar, e o aluno aprende só a explicação pronta.
Meta em Matemática: sair dos 82% do "só explicação" (39 s) e chegar perto dos 92% do
"rascunho + explicação" (110 s), sem perder o tempo curto.
**Acertar vem antes de ser rápido:** se o modelo treinado não chegar perto dos 92% sem rascunho, o tutor
continua usando o rascunho.

- [x] Medir rascunho + explicação juntos (`explicar.py --pensar`): 92% em Matemática, empatado com o
  só rascunho, mas com o dobro do tempo. É o formato do professor.
- [x] Escolher o professor (`notebooks/comparar_professores.ipynb`, revisão cega das 10 questões):
  os dois acertaram 10/10; nota média 9B 8,75 e 4B 9,04 (placar 4 a 4, 2 empates); o 4B é 2× mais rápido.
  **Decisão:** o 4B é o professor principal (autodestilação) e o 9B
  entra só nas questões que o 4B errar em todas as tentativas.
- [x] Fechar o prompt do professor (`prompts.py`, versões no [HISTORICO_PROMPTS.md](HISTORICO_PROMPTS.md)) com a revisão das 10 questões. Ajustes depois disso
  usam questões de treino, porque essas 10 são da validação
  - Aprovado pelo Heitor e já na V10: sem gírias, avisar antes de simplificar (a V9 escreveu "R$ 100 por km"
    no lugar de R$ 100 mil) e alternativas erradas fora da explicação
  - **Fechado na V10 (23/12/2026):** 12/12 com rascunho, sem gírias e sem comentar erradas. As 12 questões são as
    mesmas usadas para ajustar o prompt, então o 12/12 não garante o mesmo nas outras. Sobraram deslizes de
    conteúdo que não mudam a letra, e pegar isso fica com o conferidor
- [x] Salvar o rascunho e o prompt usado em cada explicação (`explicar.py`)
- [x] Medir o 4B e o 2B **sem treino** com o prompt do professor, sem rascunho, nas 65 de Matemática.
  É o "antes" do treino: sem isso, não dá para separar o efeito do treino do efeito do prompt
  - Com o prompt V5: 4B 49/65 (75%), 20 s; 2B 26/65 (40%), 11 s. É daqui que o treino parte, e não dos 82%
    do prompt da Fase 1. Se o prompt mudar, medir de novo
  - **Com a V10, a versão fechada (é o "antes" que vale): 4B 47/65 (72%), 16 s; 2B 22/65 (34%), 12 s.** Empate com
    a V5 dentro da margem. Em cada modelo, 7 respostas bateram no limite de 4.096 tokens, todas erradas
- [x] Notebook 1 no Colab (`notebooks/testar_treino.ipynb`): teste do caminho inteiro com poucos exemplos
  (LoRA em 16 bits → GGUF → Ollama). Com o 4B, funcionou do treino na T4 até o Ollama do PC
  - Memória: pico de 11,6 de 14,6 GB com 3.072 tokens. Conversão: 21 min, arquivo de 2,6 GB
  - No PC, a marca de teste apareceu nas 2 perguntas (uma delas de assunto fora do treino), o modelo parou
    sozinho e coube inteiro na GPU. O `qwen3.5:4b` original não escreve a marca
  - Só prova que o caminho funciona: foram 40 exemplos inventados, e não mede qualidade. O 2B não foi testado
- [ ] Avaliador automático das explicações com a rubrica, conferido com uma amostra revisada à mão
  - Primeira versão: `conferir.py`, que relê cada explicação com a letra certa e reprova a que ensina
    algo errado. Em 10 explicações de treino, pegou 4 das 5 com erro conhecido (deixou passar o Cerrado
    "desértico") e aprovou as 4 de Matemática sem erro, em uns 30 s cada
  - Falta medir numa amostra maior: quantos erros escapam e quantas explicações boas são reprovadas
- [ ] Notebook 2: gerar as explicações do treino. O 4B pensa antes de explicar, com uma tentativa por
  questão e repetição só das que errar; o 9B entra nas que sobrarem. Fica o que chega no gabarito e
  passa no avaliador
  - Começar com ENEM, Fuvest e Unicamp: 1.277 questões de Matemática e Natureza sem figura
    (ITA e IME são mais 624, bem mais difíceis)
  - Testar o vLLM na T4; se não rodar, usar o Ollama em partes
  - **Começar por um treino piloto (decidido em 23/12/2026):** 100 questões de Matemática
    (`notebooks/gerar_explicacoes.ipynb`, umas 3 h com o Ollama e sem o 9B), treinar o 4B com elas e medir nas 65.
    Se melhorar ou empatar, já no formato certo, gerar o resto das 365; se piorar, corrigir antes de gastar o
    resto do tempo. Com 65 questões, a margem é de uns 10 pontos, então o piloto não enxerga melhora pequena
  - **Geração do piloto feita (24/12/2026):** 90 das 100 com a letra certa, na primeira tentativa. O Colab fez 91
    (81 certas) até acabar a cota de GPU, e o PC fez as 9 que faltavam (9 certas). As 10 erradas não foram
    repetidas. O `montar_treino.py` junta tudo em `dados/treino/piloto.jsonl`
  - [x] Passar o `conferir.py` nas 90: ele deixou 19 suspeitas. Relidas todas pelo Claude, saíram 11 e ficaram **79**.
    Das 19, só 7 tinham problema de verdade; das 71 aprovadas, 4 tinham. Ou seja, o conferidor sozinho não basta.
    Motivos em `dados/treino/revisao_piloto.md`
  - [x] Segunda olhada em 20 das 79: saíram mais 4, quase todas por pular um passo importante. **O piloto fechou com 75**
    (lista das 15 excluídas em `dados/treino/excluidas_piloto.txt`)
  - Limitação: quem revisou o conteúdo foi o Claude, e o Heitor aprovou os cortes. Antes do treino grande, pedir a
    alguém de Matemática para olhar umas 10
  - [x] **ENEM 2018 com a área trocada:** 6 questões marcadas como Matemática são de Natureza (números 161, 163, 164,
    165, 167 e 169), porque a numeração veio errada no dataset. Corrigido no `preparar_dados.py` (`AREA_MANUAL`).
    A validação foi checada e não tem esse problema
  - **Resto das explicações, preparado em 24/12/2026:** sem essas 6, são 360 questões de Matemática. Tirando as já
    tentadas no piloto e uma da Fuvest 2019 com id repetido, faltam **261**. O `notebooks/gerar_explicacoes_kaggle.ipynb`
    usa as duas GPUs do Kaggle, repete só as que errarem e continua de onde parou. Estimativa de 5 a 6 h.
    Rodando no Kaggle desde 24/12/2026 (a 1ª versão caiu na instalação do Ollama, já corrigida)
- [ ] Treinar o 4B (principal) e o 2B (comparação) com LoRA, só com a explicação (sem o rascunho)
  - `notebooks/treinar.ipynb`, para o **Kaggle** (o Colab ficou sem cota de GPU). LoRA r=16, 3 épocas, 8 explicações
    separadas para ver se o modelo está decorando. O código foi testado no PC com um modelo minúsculo e sem GPU;
    rodou no Kaggle em 24/12/2026: 27 min no total, 12,5 de treino, pico de 13,4 GB
  - Erro (loss) nas 8 separadas: 0,539 antes, **0,472** na 1ª época, 0,473 na 2ª e 0,499 na 3ª. O modelo exportado é o
    da 3ª, que já dá sinal de decorar. O LoRA das três épocas ficou salvo no Output do Kaggle
  - [x] **Medido nas 65 (24/12/2026): 41/65 (63%), contra 47/65 (72%) antes do treino.** Ganhou 6 questões e perdeu 12
    (p = 0,24: não dá para afirmar que piorou, mas não melhorou). Em compensação, ficou 25% mais rápido (24 min contra
    32) e teve 4 respostas cortadas, contra 7
  - Hipótese para a queda: ele aprendeu a responder curto (mediana de 590 para 434 tokens). As explicações do treino
    mostram só a conta pronta, sem o raciocínio que levou a ela. Em 5 das 12 perdidas, o modelo original gastava mais
    de 1.400 tokens e o treinado gastou de 240 a 719. As outras são deslize de conta ou de leitura
  - Pela regra já decidida (acerto antes de velocidade), o tutor continua sendo o 4B original **com rascunho** (60/65).
    Para o 4B, não vale gerar o resto das 365 nesse formato (para o 2B, vale: ver abaixo)
  - **Próximo: treinar o 2B com as mesmas 75 explicações (decidido em 24/12/2026).** No 4B, o aluno era o próprio
    professor e tinha pouco a aprender. O 2B acerta 22/65 direto e 46/65 pensando antes, então tem espaço para subir.
    A pergunta é se o 2B treinado acerta mais que o 2B sem treino, e não se ele alcança o 4B
  - Regra combinada **antes** de ver o resultado, nas mesmas 65 e sem rascunho (antes: 22/65):
    33 ou mais = o treino ajudou, gerar o resto das explicações; 27 a 32 = bom sinal sem prova, testar com mais exemplos;
    26 ou menos = a receita não funciona, mudar as explicações
  - 1ª rodada do 2B (24/12/2026): treinou sem erro em 16 min, loss nas separadas 0,764 / 0,678 / 0,681 / 0,701. Mas saiu
    em **Q4_K_M**, e o `qwen3.5:2b` do Ollama é **Q8_0**: a comparação não seria justa. Percebido **antes** de medir.
    O notebook agora usa a compressão do modelo original. O 4B não tem esse problema (os dois são Q4_K_M)
  - [x] **2B treinado em Q8_0, medido nas 65 (24/12/2026): 29/65 (45%), contra 22/65 (34%) antes do treino.** Ganhou 12
    questões e perdeu 5 (p = 0,14). Pela regra combinada, é **bom sinal, sem prova**: testar com mais exemplos.
    Tempo de 26 para 14 min, e respostas cortadas de 7 para 1
  - Cuidados: o mesmo 2B sem treino fez 26/65 com o prompt V5, então parte da diferença pode ser sorteio. E letra certa
    não garante conta certa: na `enem_2024-2_q_177` ele acertou a letra com o raciocínio errado
  - [x] **Geração das 261 no Kaggle (24/12/2026):** 246 com a letra certa (239 na 1ª tentativa), em 4,8 h
  - [x] **Revisão das 246:** o Claude leu todas e o `conferir.py` apontou 61. Saíram **52** e ficaram **194**. Os motivos mais
    comuns: enunciado quebrado no dataset, conceito errado e conta pronta sem explicar. Só 3 das 52 saíram por causa do
    conferidor; o resto a leitura já tinha pego. Lista em `dados/treino/kaggle_261/reprovadas.txt`
  - [x] **2B treinado do zero com o arquivo completo (25/12/2026):** 75 do piloto + 194 novas = 269, sendo 261 para treinar e
    8 separadas. 16 min de treino, 24 no total. Loss nas separadas: 0,665 antes, **0,536** na 1ª época, 0,545 na 2ª e
    0,579 na 3ª (o modelo exportado é o da 3ª)
  - [x] **Medido nas 65 (25/12/2026): 31/65 (48%).** Pela régua, continua **bom sinal, sem prova** (faltaram 2 para 33)
    - Contra o 2B sem treino (22/65): ganhou 12 questões e perdeu 3 (p = 0,035)
    - Contra o piloto (29/65): ganhou 12 e perdeu 10 (p = 0,83). Quase 4 vezes mais explicações não deram melhora visível
    - Tempo de 26 para 14 min, e respostas cortadas de 7 para 2
  - Cuidado com o p = 0,035: a régua combinada antes era a dos 33 acertos, as mesmas 65 já foram usadas em várias
    medições, e o 2B sem treino já fez 26/65 com o prompt V5. As respostas têm sorteio (temperatura 0,7), então uma rodada
    só de cada modelo não separa o treino da sorte
  - [x] **Repetir a medição do 2B sem treino e do treinado (261), mais 2 vezes cada, autorizado em 25/12/2026.**
    Regra escrita **antes** de rodar:
    - Mesmas 65, prompt V10, sem rascunho. Contam só as 4 rodadas novas, porque as antigas já foram vistas
    - Cada questão vale quantas vezes o modelo acertou nas 2 rodadas dele (0, 1 ou 2), e a comparação é questão por questão
      (teste de permutação trocando os sinais das diferenças)
    - **Treinado na frente com p < 0,05 = o treino ajudou.** Na frente sem isso = bom sinal, sem prova. Empatado ou atrás
      = o 31 contra 22 foi sorte
    - Limite: vale para essas 65 questões do ENEM. Para afirmar além disso, só com questões novas
  - **Resultado da repetição (25/12/2026): bom sinal, sem prova.** Treinado 27 e 31, sem treino 23 e 28: média de 29 contra
    25,5 (+3,5 questões). Foi melhor em 19 questões e pior em 12 (p = 0,33)
    - Juntando as 3 rodadas de cada (31, 27, 31 contra 22, 23, 28), dá +5,3 questões e p = 0,029. **Não vale como prova:** a
      regra dizia para contar só as novas, e foi o 31 contra 22 que motivou a repetição
    - O que é claro: cerca de 45% menos tempo (15 min contra 28) e menos respostas cortadas (5 contra 15, nas 2 rodadas)
  - **Leitura:** treinar só com a explicação pronta rende pouco. O que mais pesa é o rascunho: o 2B sem treino vai de 22 a 28
    direto para 46 pensando antes
  - [x] **Treinar o 2B com o rascunho do 4B (decidido em 25/12/2026).** As mesmas 269 questões, agora com o rascunho antes da
    explicação (`montar_treino.py --com-rascunho`, `notebooks/treinar_com_rascunho.ipynb`). Muda também: exporta a época de
    menor eval_loss, porque nos treinos anteriores o modelo decorava depois da 1ª, e deixa de fora quem não couber na memória
    - Regra escrita **antes** de treinar: 2B treinado contra 2B original, os dois **com rascunho**, prompt V10, nas 65, uma
      rodada de cada. O 46/65 da Fase 1 foi com outro prompt, então o original também é medido de novo
    - **Treinado na frente com p < 0,05 (teste pareado) = o treino ajudou.** Na frente sem isso = bom sinal, sem prova.
      Empatado ou atrás = o rascunho do 4B também não ensina o 2B a acertar mais
    - Olhar junto: respostas cortadas e tempo por questão
    - [x] Treino no Kaggle (25/12/2026): 243 questões (18 passavam de 8.192 tokens), 99 min, pico de 13,4 GB. Loss nas 8
      separadas: 0,534 antes, 0,444, **0,439** e 0,442. Exportada a 2ª época. No Ollama: `stud-ai-rascunho-2b-q8`
    - [x] Treinado com rascunho nas 65: **38/65 (58%)**, 13 cortadas, 139 s por questão. O 46/65 do original na Fase 1 foi com
      outro prompt e serve só de referência (ganhou 2, perdeu 10)
    - [x] **Original com o mesmo prompt: parou em 35 das 65**, com o desligamento das 8h30. Nessas 35: original **28**, treinado
      **24** (ganhou 3, perdeu 7, p = 0,34), 3 cortadas cada um, 141 s contra 114 s por questão
    - **Encerrado sem as 30 que faltam, por decisão do Heitor (25/12/2026).** Elas não mudariam a regra: mesmo se o original
      errasse todas, o treinado ficaria com 17 a 7 e p = 0,064, acima de 0,05
    - **Conclusão: o treino com rascunho não mostrou ganho de acerto.** Também não está provado que piorou
  - ~~Se o treino com rascunho melhorar bem o acerto, trabalhar nas respostas cortadas~~ (não melhorou, então não se aplica).
    O modelo às vezes entra em loop no rascunho e bate nos 16.384 tokens sem responder. Nesta ordem, sempre
    com os dois modelos e só depois de fechar a medição atual:
    1. Refazer só as cortadas (`explicar.py --refazer-cortadas`), como o tutor faria sozinho
    2. Fechar o rascunho à força depois de uns 8 mil tokens e pedir a resposta
    3. Treinar de novo só com rascunhos curtos e sem repetição
  - Depois, em qualquer caso: medir em questões novas (PPL 2022 a 2024)

## Fase 3: Apresentação ⬜

Decidido pelo Heitor em 25/12/2026: parar de treinar e fechar o projeto. O tutor é o **4B original com rascunho**.

- [x] README com os resultados, o critério e as limitações
- [ ] Medir o 4B com o prompt V10 e com rascunho nas 65. Os 60/65 são do prompt da Fase 1, e a V10 é o prompt do tutor
- [ ] Usar o prompt do professor no `quiz.py`, que ainda usa um mais simples e recebe o gabarito
- [ ] Alguém de Matemática revisar umas 10 explicações
- [ ] Apresentação para o professor

## O que ficou da avaliação dos treinados

- [ ] Rodar o `avaliar.py` e o `explicar.py` nos modelos treinados
- [ ] Montar a tabela 2×2 (antes e depois do treino, 2B e 4B), com comparação pareada nas mesmas questões
- [ ] Conferência com uma segunda tentativa: o tutor resolve duas vezes; se as letras baterem, explica; se
  não baterem, pensa com rascunho; se a dúvida continuar, avisa o aluno em vez de explicar errado
  - Indício nas 65 de Matemática (4B sem treino): quando as duas rodadas com rascunho deram a mesma letra,
    59 de 60 estavam certas. Nas outras 5, as letras não bateram ou uma resposta foi cortada
  - Falta medir com o modelo treinado, sem rascunho, e em questões novas

## Depois ⬜

- [ ] Teste final: ENEM 2026 e PPL 2025/2026, extraídos dos PDFs do INEP
- [ ] Trocar o ENEM 2022 e 2023 da validação pela PPL 2022 a 2024 e devolver esses anos ao treino
- [ ] Questões com imagem (`maritaca-ai/enem`, BLUEX)
- [ ] `quiz.py` com o modelo treinado, como demonstração

## Decisões em aberto

- Qual é o aviso para o aluno quando as tentativas não batem: mostrar a explicação com ressalva ou só dizer que não tem certeza?
