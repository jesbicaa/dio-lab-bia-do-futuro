# Código da Aplicação

Esta pasta contém o código do seu agente financeiro.

## Estrutura Sugerida

```
src/
├── app.py              # Aplicação principal (Streamlit/Gradio)
├── agente.py           # Lógica do agente
├── config.py           # Configurações (API keys, etc.)
└── requirements.txt    # Dependências
```

## requirements.txt

```
streamlit>=1.38.0
openai>=1.50.0
python-dotenv>=1.0.1
pandas>=2.2.0
```

## Como Rodar

```bash
pip install -r src/requirements.txt
streamlit run src/app.py
```
