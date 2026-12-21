"""
Gera explicações do modelo para uma amostra de questões, para avaliar a qualidade.

Dois modos, porque são duas situações diferentes para o estudante:
    resolver: o modelo NÃO vê o gabarito. É o caso de um estudante que traz uma
              questão nova e pede ajuda. A letra final é comparada com o gabarito.
    gabarito: o modelo vê o gabarito e explica por que ele está certo, como no quiz.py.

Uso:
    python explicar.py                                   # 5 de Matemática + 5 de Natureza
    python explicar.py --modo gabarito
    python explicar.py --por-area 3 --areas Matemática Linguagens
    python explicar.py --modelo qwen3.5:2b --pensar
    python explicar.py --professor --pensar             # prompt do professor da Fase 2
    python explicar.py --professor --pensar --arquivo dados/processado/treino.jsonl --fontes enem fuvest unicamp
    python explicar.py --professor --pensar --arquivo dados/processado/treino.jsonl --ids enem_2011-2_q_160
    python explicar.py --refazer-cortadas dados/explicacoes/<arquivo>.jsonl --limite-tokens 12000

Salva cada explicação em dados/explicacoes/ (um .jsonl para análise e um .md para ler).
"""

import argparse
import json
import random
import re
import time
from datetime import datetime
from pathlib import Path

import ollama

from prompts import INSTRUCAO_GABARITO, INSTRUCAO_PROFESSOR, INSTRUCAO_RESOLVER

PASTA_SAIDA = Path("dados/explicacoes")

# "Resposta: C", "**Resposta:** C" ... (a última ocorrência é a resposta final)
PADRAO_RESPOSTA = re.compile(r"resposta\W*\(?([A-E])\b", re.IGNORECASE)


def carregar_jsonl(caminho):
    with open(caminho, encoding="utf-8") as arquivo:
        return [json.loads(linha) for linha in arquivo if linha.strip()]


def sortear(questoes, areas, por_area, semente):
    """Sorteia por_area questões sem figura de cada área, sempre as mesmas para a mesma semente."""
    sorteio = random.Random(semente)
    escolhidas = []
    for area in areas:
        candidatas = [q for q in questoes if q["area"] == area and not q["cita_figura"]]
        escolhidas += sorteio.sample(candidatas, min(por_area, len(candidatas)))
    return escolhidas


def escolher_instrucao(modo, professor=False):
    if modo == "gabarito":
        return INSTRUCAO_GABARITO
    return INSTRUCAO_PROFESSOR if professor else INSTRUCAO_RESOLVER


def montar_prompt(questao, modo, professor=False):
    alternativas = "\n".join(
        f"{letra}) {texto}" for letra, texto in questao["alternativas"].items() if texto
    )
    instrucao = escolher_instrucao(modo, professor)
    prompt = f"{instrucao}\n\nQuestão:\n{questao['enunciado']}\n\nAlternativas:\n{alternativas}"
    if modo == "gabarito":
        prompt += f"\n\nGabarito oficial: {questao['gabarito']}"
    return prompt


def questoes_cortadas(caminho, questoes):
    """Devolve as questões que foram cortadas no limite de tokens numa rodada anterior."""
    cortadas = {r["id"] for r in carregar_jsonl(caminho) if r["cortada"]}
    return [q for q in questoes if q["id"] in cortadas]


def explicar(modelo, questao, modo, pensar, limite_tokens, professor=False):
    inicio = time.perf_counter()
    resposta = ollama.chat(
        model=modelo,
        messages=[{"role": "user", "content": montar_prompt(questao, modo, professor)}],
        think=pensar,
        options={
            # Valores recomendados pela Qwen: 0,6 com thinking e 0,7 sem.
            "temperature": 0.6 if pensar else 0.7,
            "num_predict": limite_tokens or (16384 if pensar else 4096),
            "num_ctx": 20480,
        },
    )
    texto = resposta.message.content or ""
    achados = PADRAO_RESPOSTA.findall(texto)
    return {
        "texto": texto,
        "rascunho": resposta.message.thinking or "",
        "letra": achados[-1].upper() if achados else None,
        "tokens_gerados": resposta.eval_count or 0,
        "cortada": resposta.done_reason == "length",
        "segundos": time.perf_counter() - inicio,
    }


def main():
    parser = argparse.ArgumentParser(description="Gera explicações do modelo para avaliar a qualidade")
    parser.add_argument("--arquivo", default="dados/processado/validacao.jsonl")
    parser.add_argument("--modelo", default="qwen3.5:4b")
    parser.add_argument("--modo", choices=["resolver", "gabarito"], default="resolver")
    parser.add_argument("--professor", action="store_true",
                        help="no modo resolver, usa o prompt do professor da Fase 2 (prompts.py)")
    parser.add_argument("--areas", nargs="+", default=["Matemática", "Ciências da Natureza"])
    parser.add_argument("--fontes", nargs="+", help="enem, fuvest, unicamp, ita, ime (padrão: todas)")
    parser.add_argument("--por-area", type=int, default=5)
    parser.add_argument("--semente", type=int, default=42, help="mesma semente = mesmas questões")
    parser.add_argument("--ids", nargs="+", help="explica só essas questões, em vez de sortear")
    parser.add_argument("--pensar", action="store_true", help="liga o thinking do modelo")
    parser.add_argument("--limite-tokens", type=int,
                        help="máximo de tokens gerados (padrão: 4096 sem thinking, 16384 com)")
    parser.add_argument("--refazer-cortadas", metavar="ARQUIVO",
                        help="refaz só as questões cortadas no limite nesse .jsonl de uma rodada anterior")
    args = parser.parse_args()

    todas = carregar_jsonl(args.arquivo)
    if args.refazer_cortadas:
        questoes = questoes_cortadas(args.refazer_cortadas, todas)
    elif args.ids:
        questoes = [q for q in todas if q["id"] in args.ids]
        faltando = set(args.ids) - {q["id"] for q in questoes}
        if faltando:
            parser.error(f"questões que não estão em {args.arquivo}: {', '.join(sorted(faltando))}")
    else:
        if args.fontes:
            todas = [q for q in todas if q["fonte"] in args.fontes]
        questoes = sortear(todas, args.areas, args.por_area, args.semente)
    if not questoes:
        print("Nenhuma questão para explicar.")
        return
    modo = "professor" if args.professor and args.modo == "resolver" else args.modo
    print(f"{args.modelo} | modo {modo} | {'com' if args.pensar else 'sem'} thinking "
          f"| {len(questoes)} questões\n")

    PASTA_SAIDA.mkdir(parents=True, exist_ok=True)
    carimbo = datetime.now().strftime("%Y%m%d-%H%M%S")
    nome = (f"{args.modelo.replace(':', '-').replace('/', '-')}_{modo}_"
            f"{'pensar' if args.pensar else 'direto'}_{carimbo}")
    caminho_jsonl = PASTA_SAIDA / f"{nome}.jsonl"
    caminho_md = PASTA_SAIDA / f"{nome}.md"

    with open(caminho_jsonl, "w", encoding="utf-8") as jsonl, open(caminho_md, "w", encoding="utf-8") as md:
        md.write(f"# Explicações: {args.modelo}, modo {modo}\n\n")
        for numero, questao in enumerate(questoes, start=1):
            r = explicar(args.modelo, questao, args.modo, args.pensar, args.limite_tokens, args.professor)
            acertou = r["letra"] == questao["gabarito"] if args.modo == "resolver" else None
            situacao = "cortou" if r["cortada"] else {True: "acertou", False: "errou", None: "-"}[acertou]
            print(f"[{numero:2}/{len(questoes)}] {questao['id']:24} {questao['area']:22} "
                  f"letra={r['letra'] or '-'} gabarito={questao['gabarito']} {situacao} "
                  f"({r['segundos']:.0f}s, {r['tokens_gerados']} tokens)", flush=True)

            jsonl.write(json.dumps({
                "id": questao["id"], "area": questao["area"], "gabarito": questao["gabarito"],
                "modo": args.modo, "letra": r["letra"], "acertou": acertou, "cortada": r["cortada"],
                "tokens_gerados": r["tokens_gerados"], "segundos": round(r["segundos"], 1),
                # O texto do prompt vai junto para saber qual versão gerou cada explicação.
                "instrucao": escolher_instrucao(args.modo, args.professor),
                "rascunho": r["rascunho"], "texto": r["texto"],
            }, ensure_ascii=False) + "\n")
            jsonl.flush()

            alternativas = "\n".join(f"- {l}) {t}" for l, t in questao["alternativas"].items() if t)
            md.write(f"## {numero}. {questao['id']} ({questao['area']})\n\n"
                     f"**Gabarito:** {questao['gabarito']} | **Letra do modelo:** {r['letra'] or '-'} "
                     f"| {r['tokens_gerados']} tokens\n\n"
                     f"### Questão\n\n{questao['enunciado']}\n\n{alternativas}\n\n"
                     f"### Explicação do modelo\n\n{r['texto']}\n\n---\n\n")
            md.flush()

    print(f"\nExplicações salvas em {caminho_md}")


if __name__ == "__main__":
    main()
