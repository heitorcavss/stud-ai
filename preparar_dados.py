"""
Converte o Alvorada-bench para o formato do stud-ai e separa treino e validação.

Entrada:  dados/alvorada/questions_data.csv   (baixado do Hugging Face)
Saída:    dados/processado/treino.jsonl
          dados/processado/validacao.jsonl

Cada linha da saída é uma questão em JSON:
    id, fonte, prova, ano, area, enunciado,
    alternativas {"A": ..., "E": ...}, gabarito, cita_figura

Área: no ENEM sai da posição da questão na prova; nos outros vestibulares
sai do rótulo de matéria do dataset, agrupado nas 4 áreas do ENEM.

Divisão:
    validação = ENEM 2024 (todas as matérias)
    treino    = todo o resto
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
SAIDA = Path("dados/processado")
ANO_VALIDACAO = 2024
LETRAS = "ABCDE"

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

    return {
        "id": linha["question_id"],
        "fonte": linha["exam_type"],
        "prova": linha["exam_name"],
        "ano": ano,
        "area": area,
        "enunciado": enunciado,
        "alternativas": alternativas,
        "gabarito": gabarito,
        "cita_figura": bool(PADRAO_FIGURA.search(enunciado)),
    }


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

    questoes = []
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
        questoes.append(questao)

    validacao = [q for q in questoes if q["fonte"] == "enem" and q["ano"] == ANO_VALIDACAO]
    treino = [q for q in questoes if not (q["fonte"] == "enem" and q["ano"] == ANO_VALIDACAO)]

    SAIDA.mkdir(parents=True, exist_ok=True)
    salvar_jsonl(treino, SAIDA / "treino.jsonl")
    salvar_jsonl(validacao, SAIDA / "validacao.jsonl")

    print(f"Lidas: {len(linhas)} | aproveitadas: {len(questoes)} | descartadas: {dict(descartadas)}")
    for nome, conjunto in (("Treino", treino), ("Validação", validacao)):
        print(f"\n{nome}: {len(conjunto)} questões")
        por_area = Counter(q["area"] for q in conjunto)
        com_figura = Counter(q["area"] for q in conjunto if q["cita_figura"])
        for area, total in sorted(por_area.items()):
            print(f"  {area:22} {total:5}  (citam figura: {com_figura[area]})")


if __name__ == "__main__":
    main()
