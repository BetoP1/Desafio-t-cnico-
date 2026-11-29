"""
Testes para a lógica de atalhos contextuais (quick links) do agente.
Execute: pytest tests/test_agent.py -v
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.agent import detect_quick_link


def test_quick_link_comissao():
    """Pergunta sobre comissão deve apontar para o painel de comissões."""
    result = detect_quick_link("como funciona minha comissão")
    assert result is not None
    assert result["path"] == "/painel/financeiro/comissoes"


def test_quick_link_pagamento():
    """Pergunta sobre pagamento deve apontar para o extrato financeiro."""
    result = detect_quick_link("quando recebo meu pagamento")
    assert result is not None
    assert result["path"] == "/painel/financeiro/extrato"


def test_quick_link_none():
    """Mensagem sem palavra-chave reconhecida não deve gerar atalho."""
    result = detect_quick_link("olá tudo bem")
    assert result is None
