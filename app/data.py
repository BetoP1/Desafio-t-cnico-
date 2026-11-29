"""
data.py — Consulta dados simulados dos creators.
Em produção, isso se conectaria ao banco de dados real da YouShop.
"""

import json
import os
from typing import Optional

_DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "creators.json")
_creators_cache: Optional[list] = None


def _load_creators() -> list:
    global _creators_cache
    if _creators_cache is None:
        with open(_DATA_PATH, "r", encoding="utf-8") as f:
            _creators_cache = json.load(f)
    return _creators_cache


def get_creator_by_username(username: str) -> Optional[dict]:
    """Busca creator pelo nome de usuário."""
    creators = _load_creators()
    username_clean = username.lower().strip()
    return next(
        (c for c in creators if c["usuario"].lower() == username_clean),
        None
    )


def get_creator_by_id(creator_id: str) -> Optional[dict]:
    """Busca creator pelo ID."""
    creators = _load_creators()
    return next((c for c in creators if c["id"] == creator_id), None)


def format_creator_context(creator: dict) -> str:
    """
    Formata os dados do creator como contexto para o LLM.
    Inclui apenas informações relevantes para responder dúvidas.
    """
    stats = creator.get("stats", {})
    historico = stats.get("historico_30d", {})

    taxa = stats.get("taxa_conversao", 0)
    cliques_30d = historico.get("cliques", 0)
    vendas_30d = historico.get("vendas", 0)
    comissao_30d = historico.get("comissao", 0)

    # Insight automático sobre desempenho
    insight = ""
    if cliques_30d > 0 and vendas_30d == 0:
        insight = f"⚠️ ATENÇÃO: {cliques_30d} cliques nos últimos 30 dias mas ZERO vendas convertidas. Isso pode indicar problema com a página de destino, público desalinhado com o produto ou preço elevado para o nicho."
    elif taxa < 2 and cliques_30d > 50:
        insight = f"📉 Taxa de conversão baixa ({taxa}%) nos últimos 30 dias. A média saudável fica entre 3-7%. Revisar a copy do post e a audiência pode ajudar."
    elif taxa >= 7:
        insight = f"🎯 Excelente taxa de conversão ({taxa}%)! Continue com a estratégia atual."

    context = f"""
=== DADOS DO CREATOR: {creator['nome']} (@{creator['usuario']}) ===
Nicho: {creator['nicho']}
Seguidores: {creator['seguidores']:,}
Produto atual: {creator['produto_atual']} (comissão: {creator['comissao_percentual']}%)
Link: {creator['link_rastreamento']}

DESEMPENHO GERAL:
- Total de cliques: {stats.get('cliques_total', 0):,}
- Total de vendas: {stats.get('vendas_total', 0):,}
- Taxa de conversão geral: {taxa}%
- Comissão total acumulada: R$ {stats.get('comissao_acumulada', 0):,.2f}
- Comissão pendente (a receber): R$ {stats.get('comissao_pendente', 0):,.2f}
- Último pagamento recebido: {stats.get('ultimo_pagamento', 'Não disponível')}

ÚLTIMOS 30 DIAS:
- Cliques: {cliques_30d:,}
- Vendas: {vendas_30d:,}
- Comissão gerada: R$ {comissao_30d:,.2f}

{insight}
""".strip()

    return context


def get_all_creators_summary() -> str:
    """Retorna um resumo de todos os creators (para debug)."""
    creators = _load_creators()
    lines = [f"Total de creators cadastrados: {len(creators)}\n"]
    for c in creators:
        lines.append(f"- @{c['usuario']} ({c['nicho']}) — {c['seguidores']:,} seguidores")
    return "\n".join(lines)
