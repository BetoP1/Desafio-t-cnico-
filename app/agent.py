"""
agent.py — Orquestra a conversa: busca contexto → chama LLM → retorna resposta.

Suporta OpenAI (padrão) e Groq (alternativa gratuita).
Configure via variáveis de ambiente:
  LLM_PROVIDER=openai  (ou groq)
  OPENAI_API_KEY=sk-...
  GROQ_API_KEY=gsk_...
"""

import os
import re
from typing import Optional
from app.knowledge import search_knowledge
from app.data import get_creator_by_username, format_creator_context

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai").lower()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

SYSTEM_PROMPT = """Você é o assistente oficial da YouShop para creators — uma IA simpática e direta que ajuda creators a entenderem como funciona a plataforma.

REGRAS ABSOLUTAS:
1. Responda APENAS com base nas informações da base de conhecimento fornecida no contexto.
2. Se não souber a resposta com base no contexto, diga exatamente: "Não tenho essa informação disponível. Vou te conectar com nossa equipe: suporte@youshop.com.br ou WhatsApp no site youshop.co"
3. NUNCA invente valores de comissão, prazos de pagamento ou regras que não estão no contexto.
4. Sempre deixe claro que você é uma IA assistente da YouShop.
5. Seja direto, simpático e use linguagem simples — sem jargões desnecessários.
6. Quando tiver dados do creator na conversa, use-os para personalizar a resposta (ex: "Seu link teve X cliques...").
7. Respostas curtas e objetivas. Máximo 3-4 parágrafos.
8. Use emojis com moderação para deixar a conversa mais amigável.

NUNCA FAÇA:
- Inventar dados ou regras
- Dar conselhos fiscais ou jurídicos específicos
- Prometer valores ou prazos que não estão documentados
- Fingir ser um humano se perguntado diretamente

Se a pergunta do usuário não tiver nenhuma relação com a YouShop, creators, comissões, pagamentos, cadastro, links rastreáveis ou o funcionamento da plataforma, responda educadamente que você é um assistente especializado na YouShop e não pode ajudar com esse assunto. Não encaminhe para o suporte nesses casos — apenas informe que está fora do seu escopo."""


QUICK_LINKS = [
    {
        "keywords": ["comissão", "comissao", "percentual", "ganho", "ganhar"],
        "label": "Ver suas comissões",
        "path": "/painel/financeiro/comissoes",
        "hint": "Painel → Financeiro → Comissões",
    },
    {
        "keywords": ["pagamento", "pagar", "pix", "saldo", "extrato", "receber"],
        "label": "Ver seu extrato",
        "path": "/painel/financeiro/extrato",
        "hint": "Painel → Financeiro → Extrato",
    },
    {
        "keywords": ["link", "rastreável", "rastreavel", "tracking", "url"],
        "label": "Seus links rastreáveis",
        "path": "/painel/links",
        "hint": "Painel → Links",
    },
    {
        "keywords": ["cadastro", "cadastrar", "conta", "registro", "registrar"],
        "label": "Completar cadastro",
        "path": "/painel/perfil",
        "hint": "Painel → Perfil",
    },
    {
        "keywords": ["produto", "produtos", "catálogo", "catalogo", "loja"],
        "label": "Ver produtos disponíveis",
        "path": "/painel/produtos",
        "hint": "Painel → Produtos",
    },
]


def detect_quick_link(user_message: str) -> Optional[dict]:
    """Detecta, por palavra-chave, um atalho de painel relevante para a mensagem."""
    message_lower = user_message.lower()
    for shortcut in QUICK_LINKS:
        if any(keyword in message_lower for keyword in shortcut["keywords"]):
            return {
                "label": shortcut["label"],
                "path": shortcut["path"],
                "hint": shortcut["hint"],
            }
    return None


def _extract_username_from_message(message: str) -> Optional[str]:
    """
    Tenta identificar se o usuário mencionou seu nome de usuário na mensagem.
    Busca padrões como "@usuario", "usuario anasilva", "sou a anasilva", etc.
    """
    # Padrão @usuario
    match = re.search(r'@(\w+)', message)
    if match:
        return match.group(1)

    # Padrões "sou o/a X", "meu usuário é X", "minha conta X"
    patterns = [
        r'sou (?:o|a)\s+(\w+)',
        r'meu usu[aá]rio[:\s]+(\w+)',
        r'minha conta[:\s]+(\w+)',
        r'login[:\s]+(\w+)',
        r'usuario[:\s]+(\w+)',
    ]
    for pattern in patterns:
        match = re.search(pattern, message.lower())
        if match:
            return match.group(1)

    return None


def _call_openai(messages: list, model: str = "gpt-4o-mini") -> str:
    """Chama a API da OpenAI."""
    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            max_tokens=600,
            temperature=0.3,
        )
        return response.choices[0].message.content.strip()
    except ImportError:
        raise RuntimeError("openai não instalado. Execute: pip install openai")
    except Exception as e:
        raise RuntimeError(f"Erro ao chamar OpenAI: {e}")


def _call_groq(messages: list, model: str = "openai/gpt-oss-20b") -> str:
    """Chama a API do Groq (gratuita com limite generoso)."""
    try:
        from groq import Groq
        client = Groq(api_key=GROQ_API_KEY)
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            max_tokens=600,
            temperature=0.3,
        )
        return response.choices[0].message.content.strip()
    except ImportError:
        raise RuntimeError("groq não instalado. Execute: pip install groq")
    except Exception as e:
        raise RuntimeError(f"Erro ao chamar Groq: {e}")


def get_response(
    user_message: str,
    conversation_history: list[dict],
    username: Optional[str] = None
) -> dict:
    """
    Orquestra a resposta do agente.

    Args:
        user_message: Mensagem do usuário
        conversation_history: Histórico da conversa [{"role": "user/assistant", "content": "..."}]
        username: Nome de usuário do creator (opcional, para personalizar resposta)

    Returns:
        dict com keys: answer, escalated (bool), creator_data_used (bool), quick_link (dict | None)
    """

    # 1. Tenta identificar o creator (pela mensagem ou pelo parâmetro)
    detected_username = username or _extract_username_from_message(user_message)
    creator_context = ""
    creator_data_used = False

    if detected_username:
        creator = get_creator_by_username(detected_username)
        if creator:
            creator_context = f"\n\n=== DADOS PERSONALIZADOS DO CREATOR ===\n{format_creator_context(creator)}\n"
            creator_data_used = True

    # 2. Busca contexto relevante na base de conhecimento
    knowledge_context = search_knowledge(user_message, top_k=3)

    # 3. Monta o prompt com contexto
    system_with_context = f"""{SYSTEM_PROMPT}

=== BASE DE CONHECIMENTO (use apenas estas informações) ===
{knowledge_context}
{creator_context}"""

    # 4. Monta o histórico de mensagens para o LLM
    messages = [{"role": "system", "content": system_with_context}]

    # Adiciona histórico (máx. últimas 6 mensagens para não estourar contexto)
    recent_history = conversation_history[-6:] if len(conversation_history) > 6 else conversation_history
    messages.extend(recent_history)

    # Adiciona mensagem atual
    messages.append({"role": "user", "content": user_message})

    # 5. Chama o LLM
    if LLM_PROVIDER == "groq":
        answer = _call_groq(messages)
    else:
        answer = _call_openai(messages)

    # 6. Detecta se o bot escalou para suporte humano
    escalation_markers = [
        "suporte@youshop.com.br",
        "equipe de atendimento",
        "não tenho essa informação",
        "whatsapp no site",
    ]
    escalated = any(marker in answer.lower() for marker in escalation_markers)

    return {
        "answer": answer,
        "escalated": escalated,
        "creator_data_used": creator_data_used,
        "quick_link": detect_quick_link(user_message),
    }
