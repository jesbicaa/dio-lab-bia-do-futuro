# Base de Conhecimento

## Dados Utilizados

Descreva se usou os arquivos da pasta `data`, por exemplo:

| Arquivo | Formato | Utilização do Faro |
|---------|---------|---------------------|
| `transacoes.csv` | CSV | **Base principal.** Analisar lançamentos de múltiplos meses para identificar cobranças recorrentes, duplicadas, tarifas bancárias e reajustes de valor. |
| `historico_atendimento.csv` | CSV | Contextualizar interações anteriores (ex: assinaturas que o usuário já disse que quer manter ou que confirmou não reconhecer). |
| `perfil_investidor.json` | JSON | Reaproveitado apenas para identificar dados básicos do cliente (nome e perfil de alerta/meta de economia mensal); não é usado para recomendar investimentos. |
| `produtos_financeiros.json` | JSON | **Não utilizado** no escopo principal (o Faro não indica produtos financeiros nem investimentos). |
| `catalogo_assinaturas.json` | JSON | Lista de referência com nomes comerciais comuns em faturas (streamings, apps, serviços de nuvem, tarifas) para ajudar a categorizar cobranças. |

---

## Adaptações nos Dados


Para que o agente consiga detectar "gastos fantasmas" de forma realista durante os testes, os dados mockados em transacoes.csv foram expandidos com:

- Histórico de pelo menos 3 meses consecutivos, permitindo comparar valores de um mesmo serviço ao longo do tempo e confirmar recorrências.

- Reajustes silenciosos propositais, como uma assinatura que subiu de R$ 39,90 para R$ 49,90 sem aviso prévio.

- Cobranças duplicadas ou parecidas, simulando dois planos de streaming ou cobrança dupla no mesmo mês.

- Tarifas bancárias e renovações esquecidas, como "Pacote de Serviços Essenciais / Tarifa Mensal" e anuidades.

- Descrições ambíguas (ex: PAG*SERVICO123), para testar a regra de segurança do agente de não adivinhar gastos sem confirmação do usuário.
 
---

## Estratégia de Integração

### Como os dados são carregados?
Os arquivos CSV e JSON são carregados no início da sessão (ou via upload manual do usuário na interface em Streamlit) utilizando Python (pandas e json). Antes de acionar o LLM, um script realiza o pré-processamento: agrupa lançamentos por descrição, identifica recorrências mensais, compara preços entre meses, soma tarifas e calcula a projeção de economia anual.

### Como os dados são usados no prompt?
- **No System Prompt:** Vão apenas as regras fixas de comportamento, persona do Faro, limitações declaradas e diretrizes anti-alucinação.

- **No contexto dinâmico (consulta/injeção por sessão):** Em vez de enviar o CSV bruto inteiro (o que gastaria mais tokens e aumentaria o risco de erro matemático), o sistema injeta um resumo estruturado em texto/JSON gerado pelo Python contendo os achados consolidados, mantendo a data, a linha e a descrição original de cada lançamento suspeito para citação.

---

## Exemplo de Contexto Montado

```
Dados do Usuário:
- Nome: João Silva
- Período analisado: Outubro/2026 a Dezembro/2026 (3 meses)
- Total gasto em recorrentes no último mês: R$ 278,60

Alertas Pré-processados (Python/Pandas):
1. REAJUSTE DETECTADO:
   - Descrição na fatura: "STREAMING VIDEO X"
   - Histórico: R$ 39,90 (10/10) -> R$ 39,90 (10/11) -> R$ 49,90 (10/12)
   - Diferença: +R$ 10,00/mês (+25,06%) | Impacto anual: +R$ 120,00

2. RECORRÊNCIA / POSSÍVEL DUPLICIDADE:
   - "APP MUSICA Y" — R$ 21,90 (recorrente em out, nov e dez)
   - "APP MUSICA Z" — R$ 27,90 (recorrente em out, nov e dez)

3. TARIFA BANCÁRIA IDENTIFICADA:
   - "TARIFA PACOTE SERV" — R$ 32,00/mês (05/10, 05/11, 05/12)
   - Impacto anual: R$ 384,00

4. DESCRIÇÃO AMBÍGUA (NÃO IDENTIFICADA):
   - "PAG*APPSTORE123" — R$ 29,90 (14/10, 14/11, 14/12)

Histórico de Atendimento:
- 02/12: Usuário informou que não quer cancelar "APP MUSICA Y".
```
