"""
knowledge.py — Carrega e busca na base de conhecimento (FAQ).
Implementação RAG simplificada: busca por palavras-chave ponderadas.
"""

import os
import re
from typing import Optional

# Carrega o FAQ uma vez ao iniciar
_FAQ_PATH = os.path.join(os.path.dirname(__file__), "..", "knowledge", "youshop_faq.md")
_faq_content: Optional[str] = None
_faq_sections: Optional[list[dict]] = None


def _load_faq() -> str:
    global _faq_content
    if _faq_content is None:
        with open(_FAQ_PATH, "r", encoding="utf-8") as f:
            _faq_content = f.read()
    return _faq_content


def _parse_sections(content: str) -> list[dict]:
    """Divide o FAQ em seções por cabeçalho ## para busca granular."""
    sections = []
    current_section = {"title": "Intro", "content": ""}

    for line in content.split("\n"):
        if line.startswith("## "):
            if current_section["content"].strip():
                sections.append(current_section)
            current_section = {"title": line[3:].strip(), "content": line + "\n"}
        else:
            current_section["content"] += line + "\n"

    if current_section["content"].strip():
        sections.append(current_section)

    return sections


def _get_sections() -> list[dict]:
    global _faq_sections
    if _faq_sections is None:
        _faq_sections = _parse_sections(_load_faq())
    return _faq_sections


def search_knowledge(query: str, top_k: int = 3) -> str:
    """
    Busca as seções mais relevantes do FAQ para a pergunta do usuário.
    Retorna texto concatenado das top_k seções mais relevantes.
    """
    query_lower = query.lower()
    query_words = set(re.findall(r'\w+', query_lower))

    # Palavras de parada (stopwords PT-BR)
    stopwords = {
        "o", "a", "os", "as", "um", "uma", "de", "do", "da", "dos", "das",
        "em", "no", "na", "nos", "nas", "e", "é", "eu", "meu", "minha",
        "que", "para", "com", "por", "se", "não", "me", "te", "como",
        "quando", "onde", "qual", "quais", "tem", "ter", "pode", "posso",
        "meus", "minhas", "seus", "suas", "isso", "esse", "essa"
    }
    query_words -= stopwords

    # Mapeamento de sinônimos e palavras-chave
    keyword_map = {
        "comissão": ["comissão", "comissões", "ganho", "ganhos", "porcentagem", "percentual", "dinheiro"],
        "link": ["link", "rastreamento", "url", "afiliado", "divulgação"],
        "pagamento": ["pagamento", "pagamentos", "receber", "saque", "pagar", "pix", "banco"],
        "cadastro": ["cadastro", "cadastrar", "conta", "registro", "criar", "entrar"],
        "produto": ["produto", "produtos", "catálogo", "divulgar", "vender"],
        "suporte": ["suporte", "ajuda", "atendimento", "problema", "contato", "dúvida"],
        "regras": ["regras", "divulgação", "publi", "publicidade", "conar", "permitido"],
        "clique": ["clique", "cliques", "visita", "visitas", "tráfego"],
        "venda": ["venda", "vendas", "conversão", "compra", "compras"]
    }

    scores = []
    sections = _get_sections()

    for section in sections:
        score = 0
        section_text = section["content"].lower()

        # Pontuação por palavras da query
        for word in query_words:
            if len(word) > 2:
                count = section_text.count(word)
                score += count * 2

        # Pontuação por grupos de palavras-chave
        for group, synonyms in keyword_map.items():
            query_has = any(s in query_lower for s in synonyms)
            section_has = any(s in section_text for s in synonyms)
            if query_has and section_has:
                score += 10

        scores.append((score, section))

    # Ordena por score e pega top_k
    scores.sort(key=lambda x: x[0], reverse=True)
    top_sections = [s for score, s in scores[:top_k] if score > 0]

    if not top_sections:
        # Retorna FAQ completo se nenhuma seção relevante encontrada
        return _load_faq()

    return "\n\n---\n\n".join(s["content"] for s in top_sections)


def get_full_faq() -> str:
    """Retorna o FAQ completo."""
    return _load_faq()
