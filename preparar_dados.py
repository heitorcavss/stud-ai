"""
Converte o Alvorada-bench para o formato do stud-ai e separa treino e validação.

Entrada:  dados/alvorada/questions_data.csv   (baixado do Hugging Face)
          dados/alvorada/responses_data.csv   (respostas de 20 modelos, opcional)
Saída:    dados/processado/treino.jsonl
          dados/processado/validacao.jsonl
          dados/processado/removidas.jsonl   (questões descartadas, com o motivo)

Filtro de questões quebradas (fórmulas perdidas na conversão do PDF):
    - alternativas repetidas;
    - sinais de fórmula quebrada (operador sobrando, LaTeX corrompido, caractere estranho);
    - os 6 modelos mais fortes do dataset acertam 1/3 das vezes ou menos;
    - lista manual (EXCLUIR_MANUAL), com questões revisadas à mão.

Na validação, o critério dos modelos fortes não remove sozinho: só sinaliza a
questão (dados/processado/sinalizadas.jsonl) para revisão manual. As confirmadas
como quebradas entram em EXCLUIR_MANUAL. Assim nenhuma questão sai da avaliação
só por ser difícil.

Cada linha da saída é uma questão em JSON:
    id, fonte, prova, ano, area, enunciado,
    alternativas {"A": ..., "E": ...}, gabarito, cita_figura

Área: no ENEM sai da posição da questão na prova (exceções em AREA_MANUAL); nos outros
vestibulares sai do rótulo de matéria do dataset, agrupado nas 4 áreas do ENEM.

Divisão:
    validação = ENEM 2022, 2023 e 2024 (provas inteiras, todas as matérias)
    treino    = todo o resto
    A ideia é trocar o ENEM 2022 e 2023 por provas PPL quando elas forem
    extraídas; aí essas duas voltam para o treino.
    teste     = fica de fora (ENEM 2026 + PPL, extraídos depois)

Uso:
    python preparar_dados.py
"""

import csv
import json
import re
from collections import Counter
from pathlib import Path

ENTRADA = Path("dados/alvorada/questions_data.csv")
RESPOSTAS = Path("dados/alvorada/responses_data.csv")
SAIDA = Path("dados/processado")
# Provas inteiras, para não ter questões da mesma prova no treino e na validação.
ANOS_VALIDACAO = {2022, 2023, 2024}
LETRAS = "ABCDE"

# Modelos de raciocínio do responses_data.csv. Se nem eles acertam, a questão é suspeita.
MODELOS_FORTES = {"o3", "o3-pro", "o1", "o4-mini", "deepseek-reasoner", "claude-opus-4-20250514"}
ACERTO_MINIMO_FORTES = 1 / 3

# Questões revisadas à mão e descartadas.
EXCLUIR_MANUAL = {
    "enem_2024-2_q_149": "alternativa E igual à B, com '× ×' sobrando",
    "enem_2024-2_q_180": "raízes cúbicas perdidas nas alternativas ('6 63', '3 12 3')",
    "enem_2024-1_q_26": "falta a pergunta (frase de comando): o enunciado termina na citação",
    "enem_2022-2_q_111": "tabela da ducha embaralhada: com os valores do texto nenhuma alternativa bate",
}

SINAIS_FORMULA_QUEBRADA = {
    "operador duplo": re.compile(r"[×÷=]\s*[×÷=]"),
    "LaTeX corrompido": re.compile(r"\x0c|(?<!\\f)\brac\{"),
    "caractere estranho": re.compile(r"[\ue000-\uf8ff\ufffd]"),
}
OPERADOR_NO_FIM = re.compile(r"[×÷=+]\s*$")

# O dataset mistura matérias ("Física") com áreas do ENEM ("Ciências da Natureza").
# Aqui tudo vira uma das 4 áreas do ENEM.
AREA_POR_MATERIA = {
    "Matemática": "Matemática",
    "Física": "Ciências da Natureza",
    "Química": "Ciências da Natureza",
    "Biologia": "Ciências da Natureza",
    "Ciências da Natureza": "Ciências da Natureza",
    "Ciências da Natureza e suas Tecnologias": "Ciências da Natureza",
    "História": "Ciências Humanas",
    "Geografia": "Ciências Humanas",
    "Filosofia": "Ciências Humanas",
    "Sociologia": "Ciências Humanas",
    "Ciências Humanas": "Ciências Humanas",
    "CIÊNCIAS HUMANAS E SUAS TECNOLOGIAS": "Ciências Humanas",
    "Português": "Linguagens",
    "Inglês": "Linguagens",
    "Espanhol": "Linguagens",
    "Linguagens, Códigos e suas Tecnologias": "Linguagens",
    "Tecnologias": "Linguagens",
    "Tecnologias da Informação": "Linguagens",
}

# Palavras que indicam que a questão depende de uma imagem que não veio no dataset.
# A questão não é descartada aqui: só fica marcada para a gente decidir depois.
PADRAO_FIGURA = re.compile(
    r"\b(figura|gráfico|grafico|tabela|esquema|imagem|mapa|charge|tirinha|ilustração|desenho)s?\b",
    re.IGNORECASE,
)

# Questões que dependem de imagem mas que o PADRAO_FIGURA não pega (revisadas à mão).
FIGURA_MANUAL = {
    "enem_2022-1_q_39": "o Texto I é uma obra de arte (Donald Judd) que só aparece como legenda",
}

# A numeração do ENEM 2018 veio trocada no dataset: estas são de Natureza, mas têm número de Matemática (136-180).
AREA_MANUAL = {f"enem_2018-2_q_{numero}": "Ciências da Natureza" for numero in (161, 163, 164, 165, 167, 169)}


def area_enem(ano, prova, numero):
    """
    No ENEM a área sai do número da questão, que é mais confiável que o rótulo do dataset.
    Até 2016: dia 1 = Humanas (1-45) e Natureza (46-90); dia 2 = Linguagens (91-135) e Matemática (136-180).
    De 2017 em diante: dia 1 = Linguagens (1-45) e Humanas (46-90); dia 2 = Natureza (91-135) e Matemática (136-180).
    """
    dia = prova.rsplit("-", 1)[-1]
    primeira_metade = numero <= 45 if dia == "1" else numero <= 135
    if ano <= 2016:
        areas = ("Ciências Humanas", "Ciências da Natureza") if dia == "1" else ("Linguagens", "Matemática")
    else:
        areas = ("Linguagens", "Ciências Humanas") if dia == "1" else ("Ciências da Natureza", "Matemática")
    return areas[0] if primeira_metade else areas[1]


def limpar(texto):
    """O CSV às vezes traz a palavra 'null' no lugar de uma alternativa vazia."""
    texto = (texto or "").strip()
    return None if texto in ("", "null") else texto


def converter(linha):
    """Transforma uma linha do CSV em uma questão no nosso formato (ou None se não servir)."""
    alternativas = {letra: limpar(linha[f"alternative_{letra.lower()}"]) for letra in LETRAS}
    gabarito = linha["correct_answer"].strip().upper()
    enunciado = limpar(linha["question_statement"])

    if not enunciado or gabarito not in LETRAS or alternativas[gabarito] is None:
        return None

    ano = int(linha["exam_year"])
    if linha["exam_type"] == "enem":
        area = area_enem(ano, linha["exam_name"], int(linha["question_number"]))
    else:
        area = AREA_POR_MATERIA.get(linha["subject"], "Outra")
    area = AREA_MANUAL.get(linha["question_id"], area)

    return {
        "id": linha["question_id"],
        "fonte": linha["exam_type"],
        "prova": linha["exam_name"],
        "ano": ano,
        "area": area,
        "enunciado": enunciado,
        "alternativas": alternativas,
        "gabarito": gabarito,
        "cita_figura": bool(PADRAO_FIGURA.search(enunciado)) or linha["question_id"] in FIGURA_MANUAL,
    }


def acerto_dos_fortes():
    """
    Lê as respostas dos modelos e devolve {id da questão: fração de acertos dos modelos fortes}.
    No CSV de respostas o id vem sem a prova ("q_12"), por isso juntamos com exam_name.
    """
    if not RESPOSTAS.exists():
        print(f"Aviso: {RESPOSTAS} não encontrado, o filtro pelos modelos fortes fica desligado.")
        return {}
    acertos = Counter()
    total = Counter()
    with open(RESPOSTAS, encoding="utf-8") as arquivo:
        for linha in csv.DictReader(arquivo):
            if linha["model"] not in MODELOS_FORTES:
                continue
            id_questao = f"{linha['exam_name']}_{linha['question_id']}"
            total[id_questao] += 1
            acertos[id_questao] += linha["is_correct"] == "True"
    return {id_questao: acertos[id_questao] / total[id_questao] for id_questao in total}


def e_validacao(questao):
    return questao["fonte"] == "enem" and questao["ano"] in ANOS_VALIDACAO


def suspeita_pelos_fortes(questao, acerto_fortes):
    """Devolve o motivo se os modelos fortes quase não acertam a questão, senão None."""
    acerto = acerto_fortes.get(questao["id"])
    if acerto is not None and acerto <= ACERTO_MINIMO_FORTES:
        return f"modelos fortes acertam só {acerto:.0%}"
    return None


def motivos_para_remover(questao, acerto_fortes):
    """
    Devolve a lista de motivos para descartar a questão (vazia se ela estiver boa).
    O critério dos modelos fortes só conta no treino; na validação ele apenas sinaliza.
    """
    motivos = []
    if questao["id"] in EXCLUIR_MANUAL:
        motivos.append("revisão manual: " + EXCLUIR_MANUAL[questao["id"]])

    alternativas = [texto for texto in questao["alternativas"].values() if texto]
    normalizadas = [re.sub(r"[\s.]", "", texto.lower()) for texto in alternativas]
    if len(set(normalizadas)) < len(normalizadas):
        motivos.append("alternativas repetidas")

    textos = [questao["enunciado"]] + alternativas
    for nome, padrao in SINAIS_FORMULA_QUEBRADA.items():
        if any(padrao.search(texto) for texto in textos):
            motivos.append(nome)
    if any(OPERADOR_NO_FIM.search(texto) for texto in alternativas):
        motivos.append("operador no fim da alternativa")

    suspeita = suspeita_pelos_fortes(questao, acerto_fortes)
    if suspeita and not e_validacao(questao):
        motivos.append(suspeita)
    return motivos


def chave_duplicata(questao):
    """Mesma questão em provas diferentes: compara o enunciado sem espaços e maiúsculas."""
    return re.sub(r"\W+", "", questao["enunciado"].lower())


def salvar_jsonl(questoes, caminho):
    with open(caminho, "w", encoding="utf-8") as arquivo:
        for questao in questoes:
            arquivo.write(json.dumps(questao, ensure_ascii=False) + "\n")


def main():
    with open(ENTRADA, encoding="utf-8") as arquivo:
        linhas = list(csv.DictReader(arquivo))

    acerto_fortes = acerto_dos_fortes()

    questoes = []
    removidas = []
    sinalizadas = []
    vistas = set()
    descartadas = Counter()
    for linha in linhas:
        questao = converter(linha)
        if questao is None:
            descartadas["incompleta"] += 1
            continue
        chave = chave_duplicata(questao)
        if chave in vistas:
            descartadas["duplicada"] += 1
            continue
        vistas.add(chave)

        motivos = motivos_para_remover(questao, acerto_fortes)
        if motivos:
            descartadas["quebrada"] += 1
            removidas.append({**questao, "motivos": motivos})
            continue
        questoes.append(questao)

        # Na validação, questão suspeita fica no conjunto, mas vai para revisão manual.
        suspeita = suspeita_pelos_fortes(questao, acerto_fortes)
        if suspeita and e_validacao(questao):
            sinalizadas.append({**questao, "motivos": [suspeita]})

    validacao = [q for q in questoes if e_validacao(q)]
    treino = [q for q in questoes if not e_validacao(q)]

    SAIDA.mkdir(parents=True, exist_ok=True)
    salvar_jsonl(treino, SAIDA / "treino.jsonl")
    salvar_jsonl(validacao, SAIDA / "validacao.jsonl")
    salvar_jsonl(removidas, SAIDA / "removidas.jsonl")
    salvar_jsonl(sinalizadas, SAIDA / "sinalizadas.jsonl")

    print(f"Lidas: {len(linhas)} | aproveitadas: {len(questoes)} | descartadas: {dict(descartadas)}")
    print("\nMotivos das quebradas (uma questão pode ter mais de um):")
    por_motivo = Counter(motivo.split(":")[0] if motivo.startswith("revisão") else
                         ("modelos fortes" if motivo.startswith("modelos fortes") else motivo)
                         for questao in removidas for motivo in questao["motivos"])
    for motivo, total in por_motivo.most_common():
        print(f"  {motivo:32} {total:4}")
    print("Quebradas por área:", dict(Counter(q["area"] for q in removidas)))
    if sinalizadas:
        print(f"\nAtenção: {len(sinalizadas)} questões da validação sinalizadas para revisão manual "
              f"(ver {SAIDA / 'sinalizadas.jsonl'}):")
        for questao in sinalizadas:
            print(f"  {questao['id']}: {questao['motivos'][0]}")
    for nome, conjunto in (("Treino", treino), ("Validação", validacao)):
        print(f"\n{nome}: {len(conjunto)} questões")
        por_area = Counter(q["area"] for q in conjunto)
        com_figura = Counter(q["area"] for q in conjunto if q["cita_figura"])
        for area, total in sorted(por_area.items()):
            print(f"  {area:22} {total:5}  (citam figura: {com_figura[area]})")


if __name__ == "__main__":
    main()
