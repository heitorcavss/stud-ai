"""
Monta o HISTORICO_RESULTADOS.md com todas as rodadas salvas em dados/.

Os números saem sempre dos arquivos originais, então o histórico não depende de copiar nada à mão.
Rodar depois de cada medição:

    python historico.py
"""

import json
import re
import statistics
from collections import Counter
from datetime import datetime
from pathlib import Path

from avaliar import margem_de_erro

SAIDA = Path("HISTORICO_RESULTADOS.md")
DADOS = Path("dados")
AREAS_CURTAS = {"Ciências da Natureza": "Natureza", "Ciências Humanas": "Humanas"}

# Rodadas de antes de o explicar.py salvar o texto do prompt.
PROMPT_SEM_REGISTRO = {"20261221-165314": "V2", "20261221-183247": "V3"}

OBSERVACOES = {
    "20261221-014142": "Limite de 4.096 tokens. Com as 9 cortadas refeitas (rodada das 04:11), fica 53/65 (82%)",
    "20261221-041151": "Só as 9 cortadas da rodada das 01:41, com limite de 12.000 tokens",
    "20261221-191751": "Letras certas, mas 5 explicações ensinavam algo errado",
    "20261221-202325": "As 5 questões com erro da rodada das 19:17",
    "20261223-121814": "Interrompida depois da primeira questão, para trocar a regra de arredondamento",
    "20261223-180008": "Interrompida depois da primeira questão, porque o PC ia ser usado para outra coisa",
    "20261224-124152": "As 9 questões do treino piloto que faltavam quando a GPU do Colab acabou",
    "20261224-151351": "4B treinado com as 67 explicações do piloto (3 épocas), sem rascunho",
    "20261224-165431": "2B treinado com as mesmas 67 explicações (3 épocas, Q8_0), sem rascunho",
    "20261224-222400": "As 246 do Kaggle. Relidas pelo Claude: saíram 52, e 24 delas o conferidor tinha aprovado",
    "20261225-003844": "2B treinado do zero com 261 explicações (3 épocas, Q8_0), sem rascunho",
    "20261225-005707": "Repetição 1 do 2B treinado com 261",
    "20261225-011340": "Repetição 1 do 2B sem treino",
    "20261225-014106": "Repetição 2 do 2B treinado com 261",
    "20261225-015457": "Repetição 2 do 2B sem treino",
    "20261225-043709": "2B treinado com o rascunho do 4B (243 questões, 2ª época, Q8_0)",
    "20261225-070752": "2B sem treino, com o mesmo prompt. Parou em 35 das 65; nessas 35 o treinado fez 24",
    "20261221-200636": "Teste interrompido, com thinking ligado",
}


def carregar_jsonl(caminho):
    with open(caminho, encoding="utf-8") as arquivo:
        return [json.loads(linha) for linha in arquivo if linha.strip()]


def versoes_do_prompt():
    """Lê os textos do HISTORICO_PROMPTS.md e devolve {texto: versão}."""
    texto = Path("HISTORICO_PROMPTS.md").read_text(encoding="utf-8")
    return {prompt: versao for versao, prompt
            in re.findall(r"^## (V\d+).*?^```text\n(.*?)\n```", texto, re.MULTILINE | re.DOTALL)}


def ler_nome(caminho):
    """qwen3.5-4b_professor_pensar_20261221-165314 -> (qwen3.5:4b, [professor, pensar], carimbo)"""
    partes = caminho.stem.split("_")
    return re.sub(r"^(qwen.*)-(\d+b)$", r"\1:\2", partes[0]), partes[1:-1], partes[-1]


def quando(carimbo):
    if carimbo.startswith("tentativas"):  # arquivo que veio do Colab, sem data no nome
        return "Colab, 24/12/2026"
    if carimbo.endswith("_kaggle"):
        return "Kaggle, 24/12/2026"
    return datetime.strptime(carimbo, "%Y%m%d-%H%M%S").strftime("%d/%m/%Y %H:%M")


def nome_do_prompt(linhas, modos, carimbo, versoes):
    if "professor" not in modos:
        return "Fase 1"
    if carimbo in PROMPT_SEM_REGISTRO:
        return PROMPT_SEM_REGISTRO[carimbo]
    return versoes.get(linhas[0].get("instrucao"), "**fora do histórico**")


def medir(linhas):
    acertos, total = sum(r["acertou"] for r in linhas), len(linhas)
    tokens = [r["tokens_gerados"] for r in linhas if "tokens_gerados" in r]
    return (f"{acertos}/{total}", f"{acertos / total:.0%} ± {margem_de_erro(acertos, total):.0f}" if total >= 50 else "–",
            # As primeiras rodadas ainda não registravam os cortes.
            str(sum(r["cortada"] for r in linhas)) if "cortada" in linhas[0] else "–",
            f"{statistics.median(tokens):.0f}" if tokens else "–",
            f"{statistics.median(r['segundos'] for r in linhas):.0f} s")


def tabela(cabecalho, linhas):
    return "\n".join(["| " + " | ".join(linha) + " |" for linha in [cabecalho, ["---"] * len(cabecalho), *linhas]])


def rodadas(pasta, validacao, versoes):
    """Uma linha por rodada, ou uma por área nas rodadas grandes com várias áreas."""
    saida = []
    for caminho in sorted((DADOS / pasta).glob("*_20*-*.jsonl"), key=lambda c: ler_nome(c)[2]):
        modelo, modos, carimbo = ler_nome(caminho)
        linhas = carregar_jsonl(caminho)
        if not linhas:
            continue
        areas = list(Counter(r["area"] for r in linhas))
        grupos = [[a] for a in areas] if len(linhas) > 20 else [areas]
        for grupo in grupos:
            do_grupo = [r for r in linhas if r["area"] in grupo]
            linha = [quando(carimbo), modelo, "sim" if "pensar" in modos else "não"]
            if pasta == "explicacoes":
                linha.append(nome_do_prompt(linhas, modos, carimbo, versoes))
            linha += [" e ".join(AREAS_CURTAS.get(a, a) for a in grupo),
                      "validação" if linhas[0]["id"] in validacao else "treino",
                      *medir(do_grupo), OBSERVACOES.get(carimbo, "")]
            saida.append(linha)
    return saida


def conferencias():
    saida = []
    for caminho in sorted((DADOS / "conferencias").glob("*.jsonl"), key=lambda c: c.stem[-15:]):
        linhas, carimbo = carregar_jsonl(caminho), caminho.stem[-15:]
        origem = caminho.stem.split("_por_")[0][-15:]
        aprovadas = sum(r["veredito"] == "aprovada" for r in linhas)
        saida.append([quando(carimbo), linhas[0]["conferidor"], quando(origem),
                      f"{aprovadas}/{len(linhas)}", OBSERVACOES.get(carimbo, "")])
    return saida


def main():
    validacao = {q["id"] for q in carregar_jsonl(DADOS / "processado/validacao.jsonl")}
    versoes = versoes_do_prompt()
    colunas = ["Área", "Conjunto", "Acertos", "Taxa", "Cortadas", "Tokens", "Tempo", "Observação"]
    professores = [[ler_nome_colab(c), "V1", *medir(carregar_jsonl(c))]
                   for c in sorted((DADOS / "professores/professores").glob("qwen*.jsonl"))]

    SAIDA.write_text("\n\n".join([
        "# Histórico de resultados",
        "Gerado pelo [historico.py](historico.py) a partir dos arquivos em `dados/`. Não editar à mão.",
        "Tokens e tempo são a mediana por questão. A taxa só aparece com 50 questões ou mais, com a margem de "
        "erro de 95% em pontos. As versões do prompt estão no [HISTORICO_PROMPTS.md](HISTORICO_PROMPTS.md).",
        "## Só a letra (`avaliar.py`)",
        tabela(["Quando", "Modelo", "Rascunho", *colunas], rodadas("resultados", validacao, versoes)),
        "## Com explicação (`explicar.py`)",
        tabela(["Quando", "Modelo", "Rascunho", "Prompt", *colunas], rodadas("explicacoes", validacao, versoes)),
        "## Escolha do professor (Colab, com rascunho, 10 questões de validação)",
        tabela(["Modelo", "Prompt", "Acertos", "Taxa", "Cortadas", "Tokens", "Tempo"], professores),
        "Nota média do Heitor na revisão cega: 4B 9,04 e 9B 8,75.",
        "## Conferidor (`conferir.py`)",
        tabela(["Quando", "Conferidor", "Rodada conferida", "Aprovadas", "Observação"], conferencias()),
    ]) + "\n", encoding="utf-8")
    print(f"Salvo em {SAIDA}")


def ler_nome_colab(caminho):
    return re.sub(r"-(\d+b)$", r":\1", caminho.stem)


if __name__ == "__main__":
    main()
