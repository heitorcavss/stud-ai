"""
Confere explicações prontas e reprova as que ensinam algo errado.

A letra certa não garante uma explicação certa: o modelo pode acertar a questão e errar um
fato, uma unidade ou um exemplo no caminho. Aqui um modelo relê cada explicação que acertou
a letra e lista os erros de conteúdo.

Uso:
    python conferir.py dados/explicacoes/<arquivo>.jsonl
    python conferir.py dados/explicacoes/<arquivo>.jsonl --modelo qwen3.5:9b
    python conferir.py dados/explicacoes/<arquivo>.jsonl --ids enem_2011-2_q_160

Salva o resultado em dados/conferencias/.
"""

import argparse
import json
import re
import time
from datetime import datetime
from pathlib import Path

import ollama

from explicar import carregar_jsonl
from prompts import INSTRUCAO_CONFERIR

PASTA_SAIDA = Path("dados/conferencias")
ARQUIVOS_QUESTOES = ["dados/processado/treino.jsonl", "dados/processado/validacao.jsonl"]

PADRAO_VEREDITO = re.compile(r"veredito\W*(aprovada|reprovada)", re.IGNORECASE)
PADRAO_ERRO = re.compile(r"^\W*ERRO\W*:\s*(.+)$", re.MULTILINE)


def montar_prompt(questao, explicacao):
    alternativas = "\n".join(
        f"{letra}) {texto}" for letra, texto in questao["alternativas"].items() if texto
    )
    return (f"{INSTRUCAO_CONFERIR}\n\nQuestão:\n{questao['enunciado']}\n\nAlternativas:\n{alternativas}"
            f"\n\nGabarito oficial: {questao['gabarito']}\n\nExplicação do professor:\n{explicacao}")


def ler_veredito(texto):
    """Devolve (veredito, erros). Sem veredito claro, a explicação não é aprovada."""
    achados = PADRAO_VEREDITO.findall(texto)
    veredito = achados[-1].lower() if achados else "sem veredito"
    # Aprovada não tem erro: às vezes o modelo escreve "ERRO: nenhum".
    erros = [] if veredito == "aprovada" else [erro.strip() for erro in PADRAO_ERRO.findall(texto)]
    return veredito, erros


def conferir(modelo, questao, explicacao, pensar=False):
    inicio = time.perf_counter()
    resposta = ollama.chat(
        model=modelo,
        messages=[{"role": "user", "content": montar_prompt(questao, explicacao)}],
        think=pensar,
        options={"temperature": 0.6 if pensar else 0.0, "num_predict": 16384 if pensar else 3000,
                 "num_ctx": 20480},
    )
    texto = resposta.message.content or ""
    veredito, erros = ler_veredito(texto)
    return {
        "veredito": veredito, "erros": erros, "texto": texto,
        "rascunho": resposta.message.thinking or "",
        "tokens_gerados": resposta.eval_count or 0,
        "cortada": resposta.done_reason == "length",
        "segundos": round(time.perf_counter() - inicio, 1),
    }


def main():
    parser = argparse.ArgumentParser(description="Confere explicações e aponta erros de conteúdo")
    parser.add_argument("arquivo", help=".jsonl gerado pelo explicar.py")
    parser.add_argument("--modelo", default="qwen3.5:4b")
    parser.add_argument("--ids", nargs="+", help="confere só essas questões")
    parser.add_argument("--pensar", action="store_true",
                        help="liga o thinking do conferidor (muito mais lento)")
    args = parser.parse_args()

    questoes = {q["id"]: q for caminho in ARQUIVOS_QUESTOES for q in carregar_jsonl(caminho)}
    explicacoes = [e for e in carregar_jsonl(args.arquivo)
                   if e["letra"] == e["gabarito"] and (not args.ids or e["id"] in args.ids)]
    if not explicacoes:
        print("Nenhuma explicação com a letra certa para conferir.")
        return
    print(f"{args.modelo} | {len(explicacoes)} explicações com a letra certa\n")

    PASTA_SAIDA.mkdir(parents=True, exist_ok=True)
    carimbo = datetime.now().strftime("%Y%m%d-%H%M%S")
    modelo = args.modelo.replace(":", "-").replace("/", "-")
    caminho = PASTA_SAIDA / f"{Path(args.arquivo).stem}_por_{modelo}_{carimbo}.jsonl"
    aprovadas = 0
    with open(caminho, "w", encoding="utf-8") as saida:
        for numero, e in enumerate(explicacoes, start=1):
            r = conferir(args.modelo, questoes[e["id"]], e["texto"], args.pensar)
            aprovadas += r["veredito"] == "aprovada"
            print(f"[{numero:2}/{len(explicacoes)}] {e['id']:28} {r['veredito']} "
                  f"({r['segundos']:.0f}s, {r['tokens_gerados']} tokens)", flush=True)
            for erro in r["erros"]:
                print(f"      - {erro}", flush=True)
            saida.write(json.dumps({"id": e["id"], "area": e["area"], "conferidor": args.modelo, **r},
                                   ensure_ascii=False) + "\n")
            saida.flush()

    print(f"\nAprovadas: {aprovadas}/{len(explicacoes)}\nResultado salvo em {caminho}")


if __name__ == "__main__":
    main()
