"""
Junta as explicações certas num arquivo pronto para o treino.

Entra uma explicação por questão, só com a letra certa e sem corte. Cada linha tem a pergunta
exatamente como o explicar.py manda para o modelo e a explicação que ele deve aprender a dar.
O rascunho fica de fora, porque o modelo treinado explica direto.

Uso:
    python montar_treino.py dados/treino/piloto_colab/tentativas_0421.jsonl dados/explicacoes/<arquivo>.jsonl
    python montar_treino.py <arquivos> --excluir enem_2011-2_q_160 enem_2014-2_q_176
    python montar_treino.py <arquivos> --saida dados/treino/piloto.jsonl
"""

import argparse
import json
from pathlib import Path

from explicar import carregar_jsonl, montar_prompt
from prompts import INSTRUCAO_PROFESSOR


def escolher_explicacoes(linhas, excluir=()):
    """Uma explicação por questão: a primeira que acertou a letra e terminou."""
    escolhidas = {}
    for linha in linhas:
        if linha["letra"] == linha["gabarito"] and not linha["cortada"] and linha["id"] not in excluir:
            escolhidas.setdefault(linha["id"], linha)
    return escolhidas


def main():
    parser = argparse.ArgumentParser(description="Monta o arquivo de treino com as explicações certas")
    parser.add_argument("arquivos", nargs="+", help=".jsonl do explicar.py ou do notebook de geração")
    parser.add_argument("--excluir", nargs="+", default=[], help="questões reprovadas na revisão")
    parser.add_argument("--saida", type=Path, default=Path("dados/treino/piloto.jsonl"))
    args = parser.parse_args()

    linhas = [linha for caminho in args.arquivos for linha in carregar_jsonl(caminho)]
    if any(linha["instrucao"] != INSTRUCAO_PROFESSOR for linha in linhas):
        parser.error("há explicações feitas com outra versão do prompt do professor")
    desconhecidas = set(args.excluir) - {linha["id"] for linha in linhas}
    if desconhecidas:
        parser.error(f"--excluir com questões que não estão nos arquivos: {', '.join(sorted(desconhecidas))}")

    escolhidas = escolher_explicacoes(linhas, args.excluir)
    # Procurar só no treino garante que nenhuma questão da validação entre aqui.
    questoes = {q["id"]: q for q in carregar_jsonl("dados/processado/treino.jsonl")}
    fora = sorted(escolhidas.keys() - questoes.keys())
    if fora:
        parser.error(f"questões que não são do conjunto de treino: {', '.join(fora)}")

    args.saida.parent.mkdir(parents=True, exist_ok=True)
    with open(args.saida, "w", encoding="utf-8") as saida:
        for id_questao, linha in escolhidas.items():
            saida.write(json.dumps({
                "id": id_questao,
                "pergunta": montar_prompt(questoes[id_questao], "resolver", professor=True),
                "resposta": linha["texto"].strip(),
            }, ensure_ascii=False) + "\n")

    total = len({linha["id"] for linha in linhas})
    print(f"{len(escolhidas)} explicações de {total} questões ({len(args.excluir)} excluídas na revisão)")
    print(f"Salvo em {args.saida}")


if __name__ == "__main__":
    main()
