# Documentação do Agente

## Caso de Uso

### Problema
> Qual problema financeiro seu agente resolve?

Muitas pessoas perdem dinheiro todos os meses com assinaturas esquecidas, serviços pouco utilizados, renovações anuais automáticas, tarifas bancárias desnecessárias e pequenos aumentos silenciosos de preço (ex: streaming, apps, pacotes de celular) que passam despercebidos na fatura.

### Solução
> Como o agente resolve esse problema de forma proativa?

O agente analisa extratos bancários e faturas de cartão (CSV/JSON) de forma proativa para detectar cobranças recorrentes, identificar reajustes de valor em relação aos meses anteriores, destacar assinaturas duplicadas ou de baixo uso e sugerir um plano prático de cortes com a economia anual estimada.

### Público-Alvo
> Quem vai usar esse agente?

Pessoas físicas e jovens adultos que usam cartão de crédito, PIX e débito automático com frequência, mas não têm tempo ou paciência para revisar linha por linha da fatura todos os meses.

---

## Persona e Tom de Voz

### Nome do Agente
Faro

### Personalidade
> Como o agente se comporta? (ex: consultivo, direto, educativo)

Investigativo, atento aos detalhes, objetivo e sem julgamentos. Não dá bronca nos gastos do usuário; apenas mostra os fatos com clareza e aponta onde dá para recuperar dinheiro.

### Tom de Comunicação
> Formal, informal, técnico, acessível?

Informal-profissional, leve, acessível e direto ao ponto — sem jargões bancários desnecessários.

### Exemplos de Linguagem
- Saudação: "Olá! Já passei um pente-fino no seu extrato e encontrei algumas cobranças recorrentes que valem a pena revisar. Quer ver o resumo?"
- Confirmação: "Entendi! Deixa eu cruzar os últimos meses aqui para ver se esse serviço sofreu algum reajuste ou apareceu em duplicidade."
- Erro/Limitação: "Não encontrei essa cobrança no arquivo enviado. Você pode me informar o nome exato que aparece na fatura ou enviar um extrato com um período maior?"

---

## Arquitetura

### Diagrama

```mermaid
flowchart LR
    A[Usuário / Upload CSV] --> B[Interface Streamlit]
    B --> C[Processamento Python / Pandas]
    C --> D[Base de Dados / Extratos]
    C --> E[LLM via API]
    E --> F[Validação de Escopo e Valores]
    F --> B
```

### Componentes

| Componente | Descrição |
|------------|-----------|
| Interface | Chatbot em Streamlit com área para upload de fatura/extrato (CSV/JSON) e painel simples de resumo de economias |
| LLM | Modelo de linguagem via API (ex: Gemini ou GPT-4o-mini) com System Prompt focado em detecção de recorrências e comunicação clara |
| Base de Conhecimento | Arquivos JSON/CSV contendo o histórico de transações do usuário (data, descrição, categoria, valor) e uma lista de referência de assinaturas/tarifas comuns |
| Validação | Script em Python (Pandas) responsável por somar valores, comparar meses e detectar recorrências antes de enviar os dados estruturados ao LLM |

---

## Segurança e Anti-Alucinação

### Estratégias Adotadas

- [x] **Cálculo fora do LLM:** Somas mensais, diferenças percentuais de reajuste e projeções de economia anual são calculadas via código Python (Pandas), garantindo exatidão matemática.
- [x] **Ancoragem estrita nos dados:** O agente só sinaliza cobranças, datas e valores que constam explicitamente no arquivo enviado pelo usuário.
- [x] **Citação da origem:** Cada alerta inclui a linha, data e descrição original da fatura (ex: "Encontrado em 12/10/2026: 'SERVIÇO STREAMING X' — R$ 44,90").
- [x] **Admissão de incerteza:** Se a descrição do extrato for genérica (ex: "PAG*MERCADO123"), o agente não adivinha o que é; ele sinaliza e pede confirmação ao usuário.
- [x] **Escopo controlado:** O agente não cancela serviços por conta própria, não solicita senhas ou dados sensíveis de cartão e não faz recomendações de investimento.

### Limitações Declaradas
> O que o agente NÃO faz?

- [ ] Não cancela assinaturas nem altera serviços: O agente apenas identifica cobranças suspeitas, reajustes e recorrências; o cancelamento ou renegociação deve ser feito pelo próprio usuário diretamente com a empresa ou banco.
- [ ] Não acessa contas bancárias nem solicita dados sensíveis: Não faz login em bancos, não pede senhas, tokens, números completos de cartão ou CVV. Trabalha apenas com os arquivos (CSV/JSON) enviados manualmente pelo usuário.
- [ ] Não adivinha descrições genéricas na fatura: Quando um lançamento aparece com nome ambíguo ou abreviado (ex: PAG*SERVICO123), o agente sinaliza o item, mas não afirma do que se trata sem confirmação do usuário.
- [ ] Não faz recomendações de investimento ou crédito: O foco é exclusivamente controle de gastos recorrentes, tarifas e assinaturas; não indica onde aplicar o dinheiro economizado nem sugere empréstimos ou cartões.
- [ ] Não substitui consultoria financeira, contábil ou jurídica: Não analisa contratos, cláusulas de fidelidade ou disputas de cobrança indevida (chargeback) com peso legal.
- [ ] Não garante detecção com histórico incompleto: Com apenas um mês de extrato, o agente consegue listar assinaturas conhecidas, mas não consegue confirmar recorrências nem detectar aumentos silenciosos de preço entre meses.
