# 🤖 Faro — Caçador de Gastos Fantasmas (Agente Financeiro Inteligente com IA Generativa)

Este repositório contém a implementação e a documentação do **Faro**, um agente financeiro pessoal focado em detectar **assinaturas esquecidas, cobranças duplicadas, tarifas bancárias recorrentes e reajustes silenciosos** em extratos (`CSV`/`JSON`).

Em vez de apenas responder perguntas de forma reativa, o Faro combina **pré-processamento determinístico em Python (`pandas`)** com **IA Generativa** para antecipar alertas, respeitar preferências anteriores do usuário e manter respostas rastreáveis e anti-alucinação.

---

## Contexto e Objetivo

Assistentes financeiros estão evoluindo de chatbots reativos para agentes proativos. Neste projeto, o Faro foi prototipado para:
- **Antecipar necessidades:** Sinalizar reajustes silenciosos, duplicidades no mesmo mês e tarifas recorrentes antes que virem prejuízo acumulado.
- **Personalizar com contexto:** Cruzar transações com `historico_atendimento.csv` (ex.: manter serviços já aprovados pelo usuário) e `perfil_investidor.json`.
- **Atuar de forma consultiva e segura:** Propor próximos passos práticos sem executar ações externas, sem pedir credenciais e sem invadir escopos fora da detecção de gastos.
- **Garantir anti-alucinação:** Calcular somas, variações e projeções fora do LLM e exigir citação de data e descrição original.

---

## Entregas do Projeto

1. **Documentação do Agente** ([`docs/01-documentacao-agente.md`](./docs/1-documentacao-agente.md))
   - **Caso de Uso:** Identificação de gastos fantasmas em finanças pessoais (ex.: `STREAMING VIDEO X` subindo de `R$ 39,90` para `R$ 49,90`, `SERVICO NUVEM 100GB` duplicado em dezembro e `TARIFA PACOTE SERV`).
   - **Persona e Tom de Voz:** Investigativo, objetivo, sem julgamentos e informal-profissional.
   - **Arquitetura:** Interface em Streamlit + processamento em `pandas` + LLM via API + validação de escopo.
   - **Segurança e Limitações:** Não cancela assinaturas, não acessa contas/senhas, não adivinha descrições ambíguas (`PAG*`) e não recomenda investimentos.

2. **Base de Conhecimento** ([`docs/02-base-conhecimento.md`](./docs/02-base-conhecimento.md))
   | Arquivo | Formato | Descrição no Faro |
   | :--- | :--- | :--- |
   | `transacoes.csv` | CSV | Histórico de 3 meses (`2026-10` a `2026-12`) com cenários de reajuste, duplicidade, tarifa e ambiguidade. |
   | `historico_atendimento.csv` | CSV | Preferências anteriores (ex.: usuário confirmou manter `APP MUSICA Y` em `2026-12-02`). |
   | `perfil_investidor.json` | JSON | Dados básicos e meta de economia mensal (não usado para recomendar investimentos). |
   | `catalogo_assinaturas.json` | JSON | Referência de assinaturas, tarifas e prefixos ambíguos (`PAG*`). |
   | `produtos_financeiros.json` | JSON | Presente na base mockada; não utilizado no escopo principal do Faro. |

3. **Prompts do Agente** ([`docs/03-prompts.md`](./docs/03-prompts.md))
   - **System Prompt:** Regras de ancoragem nos dados, proibição de cálculos mentais complexos, citação obrigatória e respeito ao histórico.
   - **Exemplos de Interação:** Cenários com reajuste + histórico, duplicidade e descrição ambígua (`PAG*APPSTORE123`).
   - **Tratamento de Edge Cases:** Perguntas fora do escopo, solicitação de dados sensíveis e pedidos de recomendação de investimento.

4. **Aplicação Funcional** (`src/`)
   - Chatbot interativo em **Streamlit** com upload opcional de CSV e cartões de métricas (`Reajustes`, `Duplicidades/mês`, `Tarifas`, `Ambíguos`).
   - Pré-processamento em `pandas` (`detectar_alertas` e `montar_contexto`) + integração com LLM via API.

5. **Avaliação e Métricas** ([`docs/04-metricas.md`](./docs/04-metricas.md))
   - **Testes estruturados:** Ex.: `"Quanto gastei com alimentação?"` → **R$ 1.554,20** (`Alimentacao` entre `2026-10` e `2026-12`).
   - **Feedback real:** 3 a 5 avaliadores com notas de 1 a 5 para **Assertividade**, **Segurança** e **Coerência**.
   - **Observabilidade (opcional):** Latência, consumo de tokens, logs de erro e ferramentas como LangFuse/LangWatch.

6. **Pitch** ([`docs/05-pitch.md`](./docs/05-pitch.md))
   - Roteiro de **3 minutos** (Problema, Solução, Demonstração com o caso João Silva e Diferencial/Impacto) + checklist e espaço para link do vídeo.

---

## Estrutura do Repositório

```text
lab-agente-financeiro/
├── README.md
├── data/
│   ├── historico_atendimento.csv
│   ├── perfil_investidor.json
│   ├── produtos_financeiros.json
│   ├── catalogo_assinaturas.json
│   └── transacoes.csv
├── docs/
│   ├── 01-documentacao-agente.md
│   ├── 02-base-conhecimento.md
│   ├── 03-prompts.md
│   ├── 04-metricas.md
│   └── 05-pitch.md
├── src/
│   ├── app.py
│   ├── agente.py
│   ├── config.py
│   └── requirements.txt
├── assets/
│   └── ...
└── examples/
    └── README.md
```

---

## Como Executar

1. Crie um arquivo `.env` na raiz com:
   ```env
   OPENAI_API_KEY=sua_chave_aqui
   OPENAI_MODEL=gpt-4o-mini
   ```
2. Instale as dependências:
   ```bash
   pip install -r src/requirements.txt
   ```
3. Inicie a aplicação:
   ```bash
   streamlit run src/app.py
   ```

---

## Ferramentas Utilizadas / Sugeridas

| Categoria | Ferramentas |
| :--- | :--- |
| **LLMs** | OpenAI API (`gpt-4o-mini`), ChatGPT, Copilot, Gemini, Claude, Ollama |
| **Desenvolvimento** | Python, `pandas`, Streamlit, Gradio, Google Colab |
| **Orquestração** | Pipeline próprio em Python (opcional: LangChain, LangFlow, CrewAI) |
| **Diagramas** | Mermaid, Draw.io, Excalidraw |

---

## Dicas Finais

1. **Comece pelo prompt:** Mantenha regras explícitas de escopo, citação e anti-alucinação.
2. **Use os dados mockados:** Garanta reprodutibilidade nos testes sem expor dados reais.
3. **Foque na segurança:** Separe cálculos determinísticos da geração textual.
4. **Teste cenários reais:** Valide duplicidades, reajustes, histórico e perguntas fora do escopo.
5. **Seja direto no pitch:** Mostre os alertas pré-processados e uma consulta ao vivo em até 3 minutos.
