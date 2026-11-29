"""
Testes para o módulo de knowledge base.
Execute: pytest tests/test_knowledge.py -v
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.knowledge import search_knowledge, get_full_faq


def test_faq_carrega():
    """FAQ deve carregar sem erros."""
    faq = get_full_faq()
    assert len(faq) > 100, "FAQ deve ter conteúdo"
    assert "YouShop" in faq, "FAQ deve mencionar YouShop"


def test_busca_comissao():
    """Busca sobre comissão deve retornar seção relevante."""
    result = search_knowledge("como funciona minha comissão")
    assert result
    assert "comissão" in result.lower() or "comiss" in result.lower()


def test_busca_pagamento():
    """Busca sobre pagamento deve retornar seção relevante."""
    result = search_knowledge("quando recebo meu pagamento")
    assert result
    assert "pagamento" in result.lower() or "pagar" in result.lower()


def test_busca_link():
    """Busca sobre link deve retornar seção relevante."""
    result = search_knowledge("como rastrear meu link de afiliado")
    assert result
    assert "link" in result.lower()


def test_busca_cadastro():
    """Busca sobre cadastro deve retornar seção relevante."""
    result = search_knowledge("como me cadastrar na youshop")
    assert result
    assert len(result) > 50


def test_busca_retorna_string():
    """Busca sempre deve retornar string não-vazia."""
    result = search_knowledge("pergunta aleatória que não existe no FAQ")
    assert isinstance(result, str)
    assert len(result) > 0
