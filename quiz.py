"""
Modo Quiz do stud-ai.

Mostra questões do ENEM e de vestibulares, lê a resposta do estudante, confere
com o gabarito e pede para o modelo explicar a resposta certa.

Uso:
    python quiz.py                                   # 10 questões do ENEM 2024
    python quiz.py --area Matemática                 # só uma área
    python quiz.py --quantidade 5 --pensar           # thinking ligado
    python quiz.py --arquivo dados/processado/treino.jsonl --fonte fuvest
    python quiz.py --arquivo questoes/exemplo.json   # as questões de exemplo

Áreas: Matemática, Ciências da Natureza, Ciências Humanas, Linguagens.
"""

import argparse
import json
import random
from pathlib import Path

import ollama

MODELO = "qwen3.5:4b"


def carregar_questoes(caminho):
    """
    Lê as questões de um arquivo .jsonl (uma questão por linha)
    ou .json (uma lista de questões) e devolve uma lista de dicts.
    """
    with open(caminho, encoding="utf-8") as arquivo:
        if caminho.suffix == ".jsonl":
            return [json.loads(linha) for linha in arquivo if linha.strip()]
        return json.load(arquivo)


def filtrar(questoes, area, fonte, incluir_figura):
    selecionadas = []
    for questao in questoes:
        if area and questao.get("area") != area:
            continue
        if fonte and questao.get("fonte") != fonte:
            continue
        # O dataset não tem as imagens, então por padrão pulamos questões que citam figura.
        if not incluir_figura and questao.get("cita_figura"):
            continue
        selecionadas.append(questao)
    return selecionadas


def letras_validas(questao):
    """Algumas provas têm só 4 alternativas: devolve as letras que existem."""
    return [letra for letra, texto in questao["alternativas"].items() if texto]


def mostrar_questao(numero, total, questao):
    prova = f"{questao.get('fonte', '').upper()} {questao['ano']}".strip()
    print(f"\n=== Questão {numero}/{total} | {questao['area']} | {prova} ===\n")
    print(questao["enunciado"])
    if questao.get("imagem"):
        print(f"\n[a questão tem imagem: {questao['imagem']}]")
    print()
    for letra in letras_validas(questao):
        print(f"{letra}) {questao['alternativas'][letra]}")


def ler_resposta(letras):
    """Pede uma letra até o estudante digitar uma das alternativas da questão."""
    opcoes = "/".join(letras)
    while True:
        resposta = input(f"\nSua resposta ({opcoes}, ou S para sair): ").strip().upper()
        if resposta in letras or resposta == "S":
            return resposta
        print(f"Digite só uma destas letras: {opcoes}.")


def montar_prompt(questao, resposta_aluno):
    alternativas = "\n".join(
        f"{letra}) {questao['alternativas'][letra]}" for letra in letras_validas(questao)
    )
    return (
        "Você é um professor que ajuda estudantes a se prepararem para o ENEM.\n"
        "Responda sempre em português do Brasil, de forma curta e didática.\n\n"
        f"Questão:\n{questao['enunciado']}\n\n"
        f"Alternativas:\n{alternativas}\n\n"
        f"Gabarito oficial: {questao['gabarito']}\n"
        f"O estudante marcou: {resposta_aluno}\n\n"
        "Explique em poucos parágrafos por que o gabarito está certo. "
        "Se o estudante errou, explique também o erro da alternativa que ele marcou."
    )


def explicar(questao, resposta_aluno, pensar, pasta_questoes):
    """Manda a questão para o modelo e imprime a explicação conforme ela chega."""
    mensagem = {"role": "user", "content": montar_prompt(questao, resposta_aluno)}
    if questao.get("imagem"):
        # O caminho da imagem é relativo à pasta do arquivo de questões.
        mensagem["images"] = [str(pasta_questoes / questao["imagem"])]

    print("\nExplicação do modelo:\n")
    # stream=True devolve a resposta aos pedaços, então o texto aparece aos poucos.
    resposta = ollama.chat(model=MODELO, messages=[mensagem], think=pensar, stream=True)

    avisou_que_pensa = False
    for pedaco in resposta:
        if pedaco.message.thinking and not avisou_que_pensa:
            print("(pensando...)\n", flush=True)
            avisou_que_pensa = True
        if pedaco.message.content:
            print(pedaco.message.content, end="", flush=True)
    print()


def main():
    parser = argparse.ArgumentParser(description="Modo Quiz do stud-ai")
    parser.add_argument("--arquivo", default="dados/processado/validacao.jsonl",
                        help="arquivo .jsonl ou .json com as questões (padrão: ENEM 2024)")
    parser.add_argument("--area", help="filtra por área, ex.: Matemática")
    parser.add_argument("--fonte", help="filtra por prova: enem, fuvest, unicamp, ita, ime")
    parser.add_argument("--quantidade", type=int, default=10, help="quantas questões (padrão: 10)")
    parser.add_argument("--com-figura", action="store_true",
                        help="inclui questões que citam figura (a figura não aparece)")
    parser.add_argument("--pensar", action="store_true", help="liga o thinking do modelo")
    args = parser.parse_args()

    caminho = Path(args.arquivo)
    if not caminho.exists():
        print(f"Arquivo não encontrado: {caminho}")
        if caminho.parts[:1] == ("dados",):
            print("Rode antes: python preparar_dados.py")
        return

    questoes = filtrar(carregar_questoes(caminho), args.area, args.fonte, args.com_figura)
    if not questoes:
        print("Nenhuma questão com esses filtros.")
        return

    random.shuffle(questoes)
    questoes = questoes[:args.quantidade]

    acertos = 0
    respondidas = 0
    for numero, questao in enumerate(questoes, start=1):
        mostrar_questao(numero, len(questoes), questao)
        resposta = ler_resposta(letras_validas(questao))
        if resposta == "S":
            break

        respondidas += 1
        if resposta == questao["gabarito"]:
            acertos += 1
            print("\nAcertou!")
        else:
            print(f"\nErrou. A resposta certa é {questao['gabarito']}.")

        explicar(questao, resposta, args.pensar, caminho.parent)

    print(f"\nPlacar: {acertos} de {respondidas} questões.")


if __name__ == "__main__":
    main()
