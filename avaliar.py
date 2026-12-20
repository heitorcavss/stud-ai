"""
Avaliação do modelo nas questões do stud-ai.

Roda o modelo em todas as questões de um conjunto, extrai a letra da resposta,
compara com o gabarito e mostra a taxa de acerto e o tempo médio.

Uso:
    python avaliar.py                                  # qwen3.5:4b, Matemática, validação
    python avaliar.py --pensar                         # thinking ligado
    python avaliar.py --modelo qwen3.5:2b
    python avaliar.py --area todas --limite 50
    python avaliar.py --arquivo dados/processado/treino.jsonl --fonte enem

Cada execução salva o resultado de cada questão em dados/resultados/,
para dar para conferir depois onde o modelo errou.
"""

import argparse
import json
import math
import re
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

import ollama

PASTA_RESULTADOS = Path("dados/resultados")

INSTRUCAO = (
    "Você vai resolver uma questão de múltipla escolha do ENEM ou de um vestibular.\n"
    "Responda apenas com a letra da alternativa correta, no formato:\n"
    "Resposta: X"
)

# "Resposta: C", "resposta: (C)", "**Resposta:** C" ...
PADRAO_RESPOSTA = re.compile(r"resposta\W*\(?([A-E])\b", re.IGNORECASE)
# Plano B: o modelo respondeu só a letra ("C", "C)", "(C).").
PADRAO_SO_LETRA = re.compile(r"^\W*([A-E])\W*$")


def carregar_jsonl(caminho):
    with open(caminho, encoding="utf-8") as arquivo:
        return [json.loads(linha) for linha in arquivo if linha.strip()]


def filtrar(questoes, area, fonte, incluir_figura):
    selecionadas = []
    for questao in questoes:
        if area != "todas" and questao["area"] != area:
            continue
        if fonte and questao["fonte"] != fonte:
            continue
        if not incluir_figura and questao["cita_figura"]:
            continue
        selecionadas.append(questao)
    return selecionadas


def montar_prompt(questao):
    alternativas = "\n".join(
        f"{letra}) {texto}" for letra, texto in questao["alternativas"].items() if texto
    )
    return f"{INSTRUCAO}\n\nQuestão:\n{questao['enunciado']}\n\nAlternativas:\n{alternativas}"


def extrair_letra(texto):
    """Devolve a letra respondida pelo modelo, ou None se não der para saber."""
    achados = PADRAO_RESPOSTA.findall(texto)
    if achados:
        return achados[-1].upper()  # a última ocorrência é a resposta final
    so_letra = PADRAO_SO_LETRA.match(texto)
    if so_letra:
        return so_letra.group(1).upper()
    return None


# Limite de tokens gerados (thinking + resposta) e tamanho do contexto.
# O contexto precisa caber a questão inteira mais tudo o que o modelo gerar.
LIMITE_TOKENS_PENSANDO = 16384
LIMITE_TOKENS_DIRETO = 256
TAMANHO_CONTEXTO = 20480


def perguntar(modelo, questao, pensar):
    """Manda a questão para o modelo e devolve um dicionário com a resposta e as medidas."""
    opcoes = {
        # Sem thinking: resposta determinística e curta.
        # Com thinking: a Qwen recomenda temperatura 0,6 (com 0 o raciocínio pode entrar em loop).
        "temperature": 0.6 if pensar else 0.0,
        "num_predict": LIMITE_TOKENS_PENSANDO if pensar else LIMITE_TOKENS_DIRETO,
        "num_ctx": TAMANHO_CONTEXTO,
    }
    inicio = time.perf_counter()
    resposta = ollama.chat(
        model=modelo,
        messages=[{"role": "user", "content": montar_prompt(questao)}],
        think=pensar,
        options=opcoes,
    )
    segundos = time.perf_counter() - inicio
    return {
        "texto": resposta.message.content or "",
        "tamanho_thinking": len(resposta.message.thinking or ""),
        "tokens_gerados": resposta.eval_count or 0,
        # "length" quer dizer que o modelo bateu no limite antes de terminar.
        "cortada": resposta.done_reason == "length",
        "segundos": segundos,
    }


def margem_de_erro(acertos, total):
    """Margem de erro aproximada (95%) da taxa de acerto, em pontos percentuais."""
    if total == 0:
        return 0.0
    p = acertos / total
    return 1.96 * math.sqrt(p * (1 - p) / total) * 100


def main():
    parser = argparse.ArgumentParser(description="Avaliação do modelo nas questões do stud-ai")
    parser.add_argument("--arquivo", default="dados/processado/validacao.jsonl")
    parser.add_argument("--modelo", default="qwen3.5:4b")
    parser.add_argument("--area", default="Matemática",
                        help="Matemática, Ciências da Natureza, Ciências Humanas, Linguagens ou todas")
    parser.add_argument("--fonte", help="enem, fuvest, unicamp, ita ou ime")
    parser.add_argument("--com-figura", action="store_true", help="inclui questões que citam figura")
    parser.add_argument("--pensar", action="store_true", help="liga o thinking do modelo")
    parser.add_argument("--limite", type=int, help="avalia só as N primeiras questões")
    args = parser.parse_args()

    questoes = filtrar(carregar_jsonl(args.arquivo), args.area, args.fonte, args.com_figura)
    if args.limite:
        questoes = questoes[:args.limite]
    if not questoes:
        print("Nenhuma questão com esses filtros.")
        return

    modo = "com thinking" if args.pensar else "sem thinking"
    print(f"Avaliando {args.modelo} ({modo}) em {len(questoes)} questões | área: {args.area}\n")

    PASTA_RESULTADOS.mkdir(parents=True, exist_ok=True)
    carimbo = datetime.now().strftime("%Y%m%d-%H%M%S")
    nome_modelo = args.modelo.replace(":", "-").replace("/", "-")
    caminho_saida = PASTA_RESULTADOS / f"{nome_modelo}_{'pensar' if args.pensar else 'direto'}_{carimbo}.jsonl"

    acertos = 0
    sem_resposta = 0
    cortadas = 0
    tempo_total = 0.0
    acertos_por_area = Counter()
    total_por_area = Counter()

    with open(caminho_saida, "w", encoding="utf-8") as saida:
        for numero, questao in enumerate(questoes, start=1):
            r = perguntar(args.modelo, questao, args.pensar)
            letra = extrair_letra(r["texto"])
            acertou = letra == questao["gabarito"]

            acertos += acertou
            sem_resposta += letra is None
            cortadas += r["cortada"]
            tempo_total += r["segundos"]
            total_por_area[questao["area"]] += 1
            acertos_por_area[questao["area"]] += acertou

            if acertou:
                marca = "ok    "
            elif r["cortada"]:
                marca = "cortou"
            elif letra is None:
                marca = "??    "
            else:
                marca = "erro  "
            print(f"[{numero:3}/{len(questoes)}] {marca} {questao['id']:28} "
                  f"modelo={letra or '-'} gabarito={questao['gabarito']} "
                  f"({r['segundos']:.1f}s, {r['tokens_gerados']} tokens)", flush=True)

            saida.write(json.dumps({
                "id": questao["id"],
                "area": questao["area"],
                "gabarito": questao["gabarito"],
                "resposta": letra,
                "acertou": acertou,
                "cortada": r["cortada"],
                "segundos": round(r["segundos"], 2),
                "tokens_gerados": r["tokens_gerados"],
                "tamanho_thinking": r["tamanho_thinking"],
                "texto": r["texto"],
            }, ensure_ascii=False) + "\n")
            saida.flush()  # grava na hora, para dar para acompanhar o progresso

    total = len(questoes)
    print(f"\nModelo: {args.modelo} ({modo})")
    print(f"Acerto: {acertos}/{total} = {acertos / total:.1%} "
          f"(margem de erro: ± {margem_de_erro(acertos, total):.0f} pontos)")
    print(f"Sem resposta reconhecida: {sem_resposta} (cortadas no limite de tokens: {cortadas})")
    if 0 < cortadas < total:
        terminou = total - cortadas
        print(f"Acerto nas que terminaram: {acertos}/{terminou} = {acertos / terminou:.1%}")
    print(f"Tempo médio por questão: {tempo_total / total:.1f}s (total {tempo_total / 60:.1f} min)")
    if len(total_por_area) > 1:
        for area, n in sorted(total_por_area.items()):
            print(f"  {area:22} {acertos_por_area[area]}/{n} = {acertos_por_area[area] / n:.0%}")
    print(f"Resultados por questão: {caminho_saida}")


if __name__ == "__main__":
    main()
