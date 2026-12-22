import json
from pathlib import Path
import pandas as pd
from openai import OpenAI

from config import (
    CATALOGO_PATH,
    HISTORICO_PATH,
    OPENAI_API_KEY,
    OPENAI_MODEL,
    PERFIL_PATH,
    SYSTEM_PROMPT,
    TRANSACOES_PATH,
)


def carregar_dados(
    transacoes_path: Path = TRANSACOES_PATH,
    historico_path: Path = HISTORICO_PATH,
    perfil_path: Path = PERFIL_PATH,
    catalogo_path: Path = CATALOGO_PATH,
) -> dict:
    df_tx = pd.read_csv(transacoes_path)
    df_tx["data_dt"] = pd.to_datetime(df_tx["data"])
    df_tx["mes"] = df_tx["data_dt"].dt.to_period("M").astype(str)
    df_tx["valor_abs"] = df_tx["valor"].abs()

    df_hist = pd.read_csv(historico_path) if historico_path.exists() else pd.DataFrame()

    perfil = {}
    if perfil_path.exists():
        perfil = json.loads(perfil_path.read_text(encoding="utf-8"))

    catalogo = {}
    if catalogo_path.exists():
        catalogo = json.loads(catalogo_path.read_text(encoding="utf-8"))

    return {
        "transacoes": df_tx,
        "historico": df_hist,
        "perfil": perfil,
        "catalogo": catalogo,
    }


def detectar_alertas(df_tx: pd.DataFrame) -> dict:
    alertas = {
        "reajustes": [],
        "duplicidades_mes": [],
        "recorrencias": [],
        "tarifas": [],
        "ambiguos": [],
    }

    # 1. Reajustes entre meses consecutivos para mesma descrição
    for desc, grupo in df_tx.groupby("descricao"):
        mensal = grupo.groupby("mes")["valor_abs"].max().sort_index()
        if len(mensal) >= 2:
            valores = list(mensal.items())
            for i in range(1, len(valores)):
                mes_ant, val_ant = valores[i - 1]
                mes_atual, val_atual = valores[i]
                if val_atual > val_ant:
                    diff = round(val_atual - val_ant, 2)
                    pct = round((diff / val_ant) * 100, 2) if val_ant else 0.0
                    alertas["reajustes"].append({
                        "descricao": desc,
                        "de_mes": mes_ant,
                        "de_valor": val_ant,
                        "para_mes": mes_atual,
                        "para_valor": val_atual,
                        "diferenca_mensal": diff,
                        "variacao_pct": pct,
                        "impacto_anual": round(diff * 12, 2),
                    })

        # 2. Recorrências (presente em 2+ meses)
        if grupo["mes"].nunique() >= 2:
            datas = sorted(grupo["data"].tolist())
            alertas["recorrencias"].append({
                "descricao": desc,
                "meses": int(grupo["mes"].nunique()),
                "valor_ultimo": float(grupo.sort_values("data_dt")["valor_abs"].iloc[-1]),
                "datas": datas,
            })

        # 3. Cobranças duplicadas no mesmo mês
        for mes, sub in grupo.groupby("mes"):
            if len(sub) >= 2:
                alertas["duplicidades_mes"].append({
                    "descricao": desc,
                    "mes": mes,
                    "ocorrencias": int(len(sub)),
                    "valor_unitario": float(sub["valor_abs"].iloc[0]),
                    "datas": sorted(sub["data"].tolist()),
                })

        # 4. Tarifas bancárias
        if (grupo["categoria"].str.lower() == "tarifa bancaria").any():
            alertas["tarifas"].append({
                "descricao": desc,
                "valor_mensal": float(grupo["valor_abs"].iloc[-1]),
                "ocorrencias": int(len(grupo)),
                "impacto_anual_estimado": round(float(grupo["valor_abs"].iloc[-1]) * 12, 2),
            })

        # 5. Descrições ambíguas
        if str(desc).startswith("PAG*"):
            alertas["ambiguos"].append({
                "descricao": desc,
                "ocorrencias": int(len(grupo)),
                "valor": float(grupo["valor_abs"].iloc[-1]),
                "datas": sorted(grupo["data"].tolist()),
            })

    return alertas


def montar_contexto(dados: dict, alertas: dict) -> str:
    perfil = dados["perfil"]
    df_tx = dados["transacoes"]
    df_hist = dados["historico"]

    periodo = f"{df_tx['mes'].min()} a {df_tx['mes'].max()}" if not df_tx.empty else "Sem dados"
    historico_txt = (
        df_hist.to_string(index=False) if not df_hist.empty else "Nenhum histórico anterior."
    )

    return (
        f"Dados do Usuário:\n"
        f"- Nome: {perfil.get('nome', 'Usuário')}\n"
        f"- Meta de economia mensal: R$ {perfil.get('meta_economia_mensal_brl', 0):.2f}\n"
        f"- Período analisado: {periodo}\n\n"
        f"Alertas Pré-processados (JSON):\n{json.dumps(alertas, ensure_ascii=False, indent=2)}\n\n"
        f"Histórico de Atendimento:\n{historico_txt}\n"
    )


def responder_agente(pergunta: str, historico_chat: list[dict], contexto_dados: str) -> str:
    if not OPENAI_API_KEY:
        return (
            "A variável `OPENAI_API_KEY` não está configurada. "
            "Adicione sua chave no arquivo `.env` para ativar as respostas do Faro."
        )

    client = OpenAI(api_key=OPENAI_API_KEY)

    mensagens = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": f"CONTEXTO ATUAL DO CLIENTE:\n{contexto_dados}"},
    ]

    for msg in historico_chat[-8:]:
        mensagens.append({"role": msg["role"], "content": msg["content"]})

    mensagens.append({"role": "user", "content": pergunta})

    resposta = client.chat.completions.create(
        model=OPENAI_MODEL,
        temperature=0.2,
        messages=mensagens,
    )
    return resposta.choices[0].message.content or "Não consegui gerar uma resposta agora."