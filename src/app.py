import pandas as pd
import streamlit as st

from agente import carregar_dados, detectar_alertas, montar_contexto, responder_agente

st.set_page_config(page_title="Faro — Caçador de Gastos Fantasmas", page_icon="🔎", layout="wide")

st.title("🔎 Faro — Caçador de Gastos Fantasmas")
st.caption("Identificação proativa de reajustes silenciosos, cobranças duplicadas e tarifas recorrentes.")

dados = carregar_dados()
upload_csv = st.file_uploader("Enviar novo extrato (CSV opcional)", type=["csv"])

if upload_csv is not None:
    df_upload = pd.read_csv(upload_csv)
    df_upload["data_dt"] = pd.to_datetime(df_upload["data"])
    df_upload["mes"] = df_upload["data_dt"].dt.to_period("M").astype(str)
    df_upload["valor_abs"] = df_upload["valor"].abs()
    dados["transacoes"] = df_upload

alertas = detectar_alertas(dados["transacoes"])
contexto_dados = montar_contexto(dados, alertas)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Reajustes", len(alertas["reajustes"]))
col2.metric("Duplicidades/mês", len(alertas["duplicidades_mes"]))
col3.metric("Tarifas", len(alertas["tarifas"]))
col4.metric("Ambíguos", len(alertas["ambiguos"]))

with st.expander("Ver alertas pré-processados (Python/Pandas)"):
    st.json(alertas)

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Olá! Já passei um pente-fino no seu extrato e encontrei alertas de reajuste, "
                "duplicidade e tarifas. Quer ver o resumo?"
            ),
        }
    ]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Pergunte sobre assinaturas, reajustes ou tarifas..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Analisando extrato..."):
            resposta = responder_agente(prompt, st.session_state.messages, contexto_dados)
        st.markdown(resposta)

    st.session_state.messages.append({"role": "assistant", "content": resposta})