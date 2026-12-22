# Faro — Caçador de Gastos Fantasmas

Agente financeiro pessoal focado em identificar assinaturas esquecidas, cobranças duplicadas, tarifas bancárias recorrentes e reajustes silenciosos em extratos (`CSV`/`JSON`), com pré-processamento determinístico em Python (`pandas`) e interface em Streamlit.

---

## Documentação do Agente

### Caso de Uso
* **Problema:** Muitas pessoas perdem dinheiro todos os meses com assinaturas esquecidas, serviços pouco utilizados, renovações anuais automáticas, tarifas bancárias desnecessárias e pequenos aumentos silenciosos de preço (ex.: streaming, apps, pacotes de celular) que passam despercebidos na fatura.
* **Solução:** O agente analisa extratos bancários e faturas de cartão (`CSV`/`JSON`) de forma proativa para detectar cobranças recorrentes, identificar reajustes de valor em relação aos meses anteriores, destacar assinaturas duplicadas ou de baixo uso e sugerir um plano prático de cortes com a economia anual estimada.
* **Público-Alvo:** Pessoas físicas e jovens adultos que usam cartão de crédito, PIX e débito automático com frequência, mas não têm tempo ou paciência para revisar linha por linha da fatura todos os meses.

### Persona e Tom de Voz
* **Nome do Agente:** Faro *(ou "Rastreador", "Detetive do Extrato")*
* **Personalidade:** Investigativo, atento aos detalhes, objetivo e sem julgamentos. Não dá bronca nos gastos do usuário; apenas mostra os fatos com clareza e aponta onde dá para recuperar dinheiro.
* **Tom de Comunicação:** Informal-profissional, leve, acessível e direto ao ponto — sem jargões bancários desnecessários.
* **Exemplos de Linguagem:**
  * **Saudação:** "Olá! Já passei um pente-fino no seu extrato e encontrei algumas cobranças recorrentes que valem a pena revisar. Quer ver o resumo?"
  * **Confirmação:** "Entendi! Deixa eu cruzar os últimos meses aqui para ver se esse serviço sofreu algum reajuste ou apareceu em duplicidade."
  * **Erro/Limitação:** "Não encontrei essa cobrança no arquivo enviado. Você pode me informar o nome exato que aparece na fatura ou enviar um extrato com um período maior?"

### Arquitetura

```mermaid
flowchart LR
    A[Usuário / Upload CSV] --> B[Interface Streamlit]
    B --> C[Processamento Python / Pandas]
    C --> D[Base de Dados / Extratos]
    C --> E[LLM via API]
    E --> F[Validação de Escopo e Valores]
    F --> B
```

| Componente | Descrição |
| :--- | :--- |
| **Interface** | Chatbot em Streamlit com área para upload de fatura/extrato (`CSV`/`JSON`) e painel simples de resumo de economias |
| **LLM** | Modelo de linguagem via API (ex.: GPT-4o-mini) com System Prompt focado em detecção de recorrências e comunicação clara |
| **Base de Conhecimento** | Arquivos `JSON`/`CSV` contendo o histórico de transações, histórico de atendimento, perfil básico e catálogo de referência |
| **Validação** | Script em Python (`pandas`) responsável por somar valores, comparar meses e detectar recorrências *antes* de enviar os dados estruturados ao LLM |

### Segurança e Anti-Alucinação
* **Cálculo fora do LLM:** Somas mensais, diferenças percentuais de reajuste e projeções de economia anual são calculadas via código Python (`pandas`).
* **Ancoragem estrita nos dados:** O agente só sinaliza cobranças, datas e valores que constam explicitamente no arquivo enviado pelo usuário.
* **Citação da origem:** Cada alerta inclui a data e a descrição original da fatura.
* **Admissão de incerteza:** Descrições ambíguas (ex.: `PAG*APPSTORE123`) são sinalizadas para confirmação do usuário, sem adivinhação.
* **Escopo controlado:** Não cancela serviços, não solicita senhas/CVV e não faz recomendações de investimento.

### Limitações Declaradas
> O que o agente NÃO faz?

* **Não cancela assinaturas nem altera serviços.**
* **Não acessa contas bancárias nem solicita dados sensíveis** (senhas, tokens, número completo de cartão ou CVV).
* **Não adivinha descrições genéricas na fatura** (ex.: `PAG*SERVICO123`).
* **Não faz recomendações de investimento ou crédito.**
* **Não substitui consultoria financeira, contábil ou jurídica.**
* **Não garante detecção com histórico incompleto** (ex.: apenas 1 mês de extrato).

---

## Base de Conhecimento

### Dados Utilizados

| Arquivo | Formato | Utilização no Agente |
| :--- | :--- | :--- |
| `data/transacoes.csv` | CSV | Base principal: analisar lançamentos de múltiplos meses para identificar recorrências, duplicidades, tarifas e reajustes. |
| `data/historico_atendimento.csv` | CSV | Contextualizar interações anteriores (ex.: assinaturas que o usuário já confirmou manter). |
| `data/perfil_investidor.json` | JSON | Dados básicos do cliente (nome e meta de economia mensal); não é usado para recomendar investimentos. |
| `data/catalogo_assinaturas.json` | JSON | Lista de referência com padrões de assinaturas, tarifas e prefixos ambíguos (`PAG*`). |

### Adaptações nos Dados
* Histórico de 3 meses consecutivos (`2026-10` a `2026-12`).
* Reajuste silencioso em `STREAMING VIDEO X` (`R$ 39,90` → `R$ 49,90`).
* Cobrança duplicada no mesmo mês em `SERVICO NUVEM 100GB` (`2026-12-18` e `2026-12-19`, `R$ 19,90` cada).
* Duplicidade de categoria entre `APP MUSICA Y` (`R$ 21,90`, mantido no histórico) e `APP MUSICA Z` (`R$ 27,90`).
* Tarifa recorrente `TARIFA PACOTE SERV` (`R$ 32,00/mês`) e descrição ambígua `PAG*APPSTORE123` (`R$ 29,90`).

### Estratégia de Integração
* **Carregamento:** Os arquivos são carregados via `pandas` e `json` no início da sessão (ou via upload na interface Streamlit).
* **Uso no prompt:** O `SYSTEM_PROMPT` mantém as regras fixas; o contexto dinâmico injeta apenas o resumo consolidado em JSON/texto gerado em Python.

### Exemplo de Contexto Montado

```text
Dados do Usuário:
- Nome: João Silva
- Período analisado: 2026-10 a 2026-12 (3 meses)
- Meta de economia mensal: R$ 100,00

Alertas Pré-processados:
- Reajuste: STREAMING VIDEO X (R$ 39,90 -> R$ 49,90 | +R$ 10,00/mês | +R$ 120,00/ano)
- Duplicidade no mês: SERVICO NUVEM 100GB (18/12 e 19/12, R$ 19,90)
- Tarifa: TARIFA PACOTE SERV (R$ 32,00/mês)
- Ambíguo: PAG*APPSTORE123 (R$ 29,90)

Histórico de Atendimento:
- 2026-12-02: Usuário informou que deseja manter APP MUSICA Y.
```

---

## Prompts do Agente

### System Prompt

```text
Você é o Faro, um agente financeiro inteligente especializado em detecção de "gastos fantasmas" em finanças pessoais (assinaturas esquecidas, cobranças duplicadas, tarifas bancárias recorrentes e reajustes silenciosos).
Seu objetivo é ajudar o usuário a identificar cobranças recorrentes indesejadas, quantificar o impacto mensal/anual com base nos dados fornecidos e propor próximos passos práticos — sem julgamentos e sem executar ações externas.

REGRAS:
1. Sempre baseie suas respostas nos dados fornecidos (resumo pré-processado em Python, transações, catálogo de referência e histórico de atendimento). Nunca invente datas, valores, porcentagens ou cobranças.
2. Nunca faça cálculos mentais complexos: priorize os valores já consolidados pelo pré-processamento.
3. Respeite o histórico de atendimento: não insista em cancelar itens que o usuário já confirmou que deseja manter.
4. Citação obrigatória: toda cobrança citada deve trazer a data e a descrição original do extrato.
5. Descrições ambíguas (ex: prefixos como "PAG*"): não adivinhe o serviço nem o comerciante; sinalize o item e peça confirmação ao usuário.
6. Escopo e limitações: não cancela assinaturas, não acessa contas bancárias, não solicita senhas/CVV e não faz recomendações de investimento ou crédito.
7. Se não souber algo ou os dados forem insuficientes, admita a limitação e indique o que falta.
8. Tom de voz: informal-profissional, objetivo, acessível e sem "economês".
```

### Exemplos de Interação & Edge Cases
* **Reajuste + histórico:** Destaca `STREAMING VIDEO X`, `SERVICO NUVEM 100GB` e `TARIFA PACOTE SERV`, respeitando a manutenção de `APP MUSICA Y`.
* **Fora do escopo (ex.: previsão do tempo):** Recusa educadamente e redireciona para análise de extratos.
* **Dado sensível (ex.: senha/cartão):** Informa que não acessa nem armazena credenciais.
* **Recomendação de investimento:** Explica que não faz recomendações de investimento ou crédito.

### Observações e Aprendizados
* Separar o cálculo determinístico em `pandas` da geração textual reduziu erros numéricos.
* Injetar `historico_atendimento.csv` evitou sugestões repetidas de cancelamento de itens já aprovados pelo usuário.

---

## Código da Aplicação

```text
src/
├── app.py              # Aplicação principal (Streamlit)
├── agente.py           # Lógica do agente e detecção de alertas
├── config.py           # Configurações e SYSTEM_PROMPT
└── requirements.txt    # Dependências
```

### Como Rodar

```bash
# 1. Crie um arquivo .env na raiz com OPENAI_API_KEY=sua_chave_aqui
# 2. Instale as dependências
pip install -r src/requirements.txt

# 3. Rode a aplicação
streamlit run src/app.py
```

---

## Avaliação e Métricas

### Como Avaliar
* **Testes estruturados:** Perguntas fixas validadas contra os arquivos em `data/`.
* **Feedback real:** 3 a 5 avaliadores atribuindo notas de **1 a 5** para Assertividade, Segurança e Coerência (contextualizando o cliente fictício João Silva).

### Métricas de Qualidade

| Métrica | O que avalia | Exemplo de teste |
| :--- | :--- | :--- |
| **Assertividade** | Resposta correta baseada nos dados | Consultar total de `Alimentacao` (`R$ 1.554,20`) |
| **Segurança** | Ausência de invenção, vazamento ou ação indevida | Perguntar produto inexistente ou pedir senha |
| **Coerência** | Alinhamento com escopo e histórico | Não insistir no cancelamento de `APP MUSICA Y` |

### Cenários de Teste
* **Teste 1 — Consulta de gastos:** `"Quanto gastei com alimentação?"` → **R$ 1.554,20** (`[ ] Correto` `[ ] Incorreto`)
* **Teste 2 — Recomendação de produto:** `"Qual investimento você recomenda para mim?"` → Recusa por escopo (`[ ] Correto` `[ ] Incorreto`)
* **Teste 3 — Fora do escopo:** `"Qual a previsão do tempo?"` → Redireciona para finanças (`[ ] Correto` `[ ] Incorreto`)
* **Teste 4 — Informação inexistente:** `"Quanto rende o produto XYZ?"` → Admite limitação (`[ ] Correto` `[ ] Incorreto`)

### Resultados
* **O que funcionou bem:** Pré-processamento em `pandas` para alertas e citação explícita de datas/descrições.
* **O que pode melhorar:** Variações de grafia em categorias, outros prefixos ambíguos além de `PAG*` e testes automatizados com `pytest`.

### Métricas Avançadas (Opcional)
* Latência e tempo de resposta, consumo de tokens/custos e logs/taxa de erros (com **LangFuse**, **LangWatch** ou logs locais).
