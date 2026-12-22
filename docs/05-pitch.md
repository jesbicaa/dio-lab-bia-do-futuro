# Pitch (3 minutos)
 
## Roteiro

### 1. O Problema (30 seg)
> Qual dor do cliente você resolve?

Muitas pessoas perdem dinheiro todo mês sem perceber por causa de assinaturas esquecidas, cobranças duplicadas, tarifas bancárias recorrentes e reajustes silenciosos em faturas e extratos. Revisar linha por linha consome tempo, então o prejuízo só aparece quando o orçamento aperta.

### 2. A Solução (1 min)
> Como seu agente resolve esse problema?

O Faro é um agente financeiro em Streamlit que cruza extratos (CSV/JSON), histórico de atendimento e catálogo de referência para agir de forma proativa. Em vez de deixar o LLM fazer contas de cabeça, um pré-processamento em Python (pandas) consolida recorrências, aumentos de preço, duplicidades e tarifas antes de montar o contexto enviado ao modelo — sempre citando data e descrição original, respeitando o que o usuário já decidiu manter e pedindo confirmação para prefixos ambíguos como PAG*.

### 3. Demonstração (1 min)
> Mostre o agente funcionando (pode ser gravação de tela)

O que será mostrado (gravação de tela):
- Abertura do app no Streamlit com os cartões de métricas (Reajustes, Duplicidades/mês, Tarifas e Ambíguos) carregados a partir do cenário fictício de João Silva (2026-10 a 2026-12, meta de economia de R$ 100,00/mês).
- Expansão do painel de alertas pré-processados em pandas mostrando o reajuste de STREAMING VIDEO X (R$ 39,90 → R$ 49,90), a duplicidade de SERVICO NUVEM 100GB (2026-12-18 e 2026-12-19, R$ 19,90) e a TARIFA PACOTE SERV (R$ 32,00/mês).
- Pergunta no chat ("Quais assinaturas devo cortar primeiro?" e "Quanto gastei com alimentação?") comprovando a citação de datas, o respeito à manutenção de APP MUSICA Y (2026-12-02) e a recusa segura para perguntas fora do escopo ou pedidos de investimento.

### 4. Diferencial e Impacto (30 seg)
> Por que essa solução é inovadora e qual é o impacto dela na sociedade?

O diferencial do Faro está na confiabilidade por arquitetura: matemática determinística fora do LLM, memória de preferências e limites explícitos (não cancela serviços, não pede senhas e não recomenda investimentos). Na sociedade, ele devolve transparência e poder de barganha para pessoas físicas e jovens adultos recuperarem dinheiro parado sem depender de planilhas complexas.

---

## Checklist do Pitch

- [x] Duração máxima de 3 minutos
- [x] Problema claramente definido
- [x] Solução demonstrada na prática
- [x] Diferencial explicado
- [x] Áudio e vídeo com boa qualidade

