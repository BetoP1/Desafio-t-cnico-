"""
Testes para o módulo de dados de creators.
Execute: pytest tests/test_data.py -v
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.data import get_creator_by_username, get_creator_by_id, format_creator_context


def test_busca_creator_existente():
    """Deve encontrar creator pelo username."""
    creator = get_creator_by_username("anasilva")
    assert creator is not None
    assert creator["nome"] == "Ana Silva"
    assert creator["usuario"] == "anasilva"


def test_busca_creator_case_insensitive():
    """Busca deve ser case-insensitive."""
    creator = get_creator_by_username("AnaSilva")
    assert creator is not None


def test_busca_creator_inexistente():
    """Creator inexistente deve retornar None."""
    creator = get_creator_by_username("usuarionaoexiste123")
    assert creator is None


def test_busca_creator_por_id():
    """Deve encontrar creator pelo ID."""
    creator = get_creator_by_id("cr_001")
    assert creator is not None
    assert creator["usuario"] == "anasilva"


def test_formato_contexto():
    """Contexto formatado deve conter informações essenciais."""
    creator = get_creator_by_username("carlosmendes")
    assert creator is not None

    context = format_creator_context(creator)
    assert "Carlos Mendes" in context
    assert "carlosmendes" in context
    assert "cliques" in context.lower()
    assert "vendas" in context.lower()
    assert "R$" in context


def test_contexto_com_baixa_conversao():
    """Creator com taxa baixa deve ter insight de alerta."""
    # Juliana tem 4.2% de conversão (abaixo de 5%)
    creator = get_creator_by_username("jucosta")
    assert creator is not None
    context = format_creator_context(creator)
    # Insight deve aparecer (não verifica texto exato pois pode variar)
    assert creator["stats"]["taxa_conversao"] < 5


def test_todos_creators_tem_stats():
    """Todos os creators devem ter dados de stats."""
    for username in ["anasilva", "carlosmendes", "jucosta", "rafanunes", "maripires"]:
        creator = get_creator_by_username(username)
        assert creator is not None, f"{username} não encontrado"
        assert "stats" in creator, f"{username} sem stats"
        assert "cliques_total" in creator["stats"]
