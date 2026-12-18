"""
Modo Quiz do stud-ai.

Mostra questões do ENEM, lê a resposta do estudante, confere com o gabarito
e pede para o modelo explicar a resposta certa.

Uso:
    python quiz.py                              # thinking desligado (mais rápido)
    python quiz.py --pensar                     # thinking ligado
    python quiz.py --arquivo questoes/outro.json
"""

import argparse
import json
import random
from pathlib import Path

import ollama

MODELO = "qwen3.5:4b"
LETRAS = "ABCDE"


def carregar_questoes(caminho):
    """Lê o arquivo JSON e devolve uma lista de questões (cada uma é um dict)."""
    with open(caminho, encoding="utf-8") as arquivo:
        return json.load(arquivo)


def mostrar_questao(numero, total, questao):
    print(f"\n=== Questão {numero}/{total} | {questao['area']} | ENEM {questao['ano']} ===\n")
    print(questao["enunciado"])
    if questao.get("imagem"):
        print(f"\n[a questão tem imagem: {questao['imagem']}]")
    print()
    for letra in LETRAS:
        print(f"{letra}) {questao['alternativas'][letra]}")


def ler_resposta():
    """Pede uma letra até o estudante digitar algo válido."""
    while True:
        resposta = input("\nSua resposta (A-E, ou S para sair): ").strip().upper()
        if resposta in LETRAS or resposta == "S":
            return resposta
        print("Digite só uma letra de A a E.")


def montar_prompt(questao, resposta_aluno):
    alternativas = "\n".join(f"{letra}) {questao['alternativas'][letra]}" for letra in LETRAS)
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
        # O caminho da imagem no JSON é relativo à pasta do arquivo de questões.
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
    parser.add_argument("--arquivo", default="questoes/exemplo.json", help="arquivo JSON com as questões")
    parser.add_argument("--pensar", action="store_true", help="liga o thinking do modelo")
    args = parser.parse_args()

    caminho = Path(args.arquivo)
    questoes = carregar_questoes(caminho)
    random.shuffle(questoes)

    acertos = 0
    respondidas = 0
    for numero, questao in enumerate(questoes, start=1):
        mostrar_questao(numero, len(questoes), questao)
        resposta = ler_resposta()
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
