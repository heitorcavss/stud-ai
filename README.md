# stud-ai

IA de treino para o ENEM rodando localmente, com um modelo open weight.

- Modelo: `qwen3.5:4b` (texto + imagem), executado pelo [Ollama](https://ollama.com)
- Primeiro modo: Quiz com questões reais de provas antigas, corrigidas pelo gabarito oficial do INEP

## Como rodar

```
ollama pull qwen3.5:4b
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
