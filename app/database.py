"""
database.py — Persistência em SQLite (biblioteca nativa, sem ORM).

Tabelas:
  conversas              — histórico de todas as mensagens trocadas.
  perguntas_sem_resposta  — perguntas em que o bot escalou para suporte humano.
"""

import os
import sqlite3
from contextlib import contextmanager
from typing import Iterator, Optional

_DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "youshop.db")


@contextmanager
def _get_connection() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(_DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    """Cria o diretório de dados (se necessário) e as tabelas do banco."""
    os.makedirs(os.path.dirname(_DB_PATH), exist_ok=True)

    with _get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS conversas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS perguntas_sem_resposta (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pergunta TEXT NOT NULL,
                resposta_do_bot TEXT NOT NULL,
                timestamp TEXT NOT NULL DEFAULT (datetime('now')),
                resolvida BOOLEAN NOT NULL DEFAULT 0
            )
            """
        )


def save_message(session_id: Optional[str], role: str, content: str) -> None:
    """Salva uma mensagem (do usuário ou do bot) na tabela conversas."""
    with _get_connection() as conn:
        conn.execute(
            "INSERT INTO conversas (session_id, role, content) VALUES (?, ?, ?)",
            (session_id, role, content),
        )


def save_unanswered_question(pergunta: str, resposta_do_bot: str) -> None:
    """Salva uma pergunta que foi escalada para suporte humano."""
    with _get_connection() as conn:
        conn.execute(
            "INSERT INTO perguntas_sem_resposta (pergunta, resposta_do_bot) VALUES (?, ?)",
            (pergunta, resposta_do_bot),
        )


def list_unanswered_questions() -> list[dict]:
    """Lista perguntas não resolvidas, mais recentes primeiro."""
    with _get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, pergunta, resposta_do_bot, timestamp, resolvida
            FROM perguntas_sem_resposta
            WHERE resolvida = 0
            ORDER BY timestamp DESC
            """
        ).fetchall()
        return [dict(row) for row in rows]


def resolve_unanswered_question(question_id: int) -> bool:
    """Marca uma pergunta como resolvida. Retorna False se o id não existir."""
    with _get_connection() as conn:
        cursor = conn.execute(
            "UPDATE perguntas_sem_resposta SET resolvida = 1 WHERE id = ?",
            (question_id,),
        )
        return cursor.rowcount > 0
