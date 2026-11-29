"""
Gera dados fictícios de creators para testes.
Execute: python tests/generate_data.py
"""

import json
import random
from datetime import datetime, timedelta

creators = [
    {
        "id": "cr_001",
        "nome": "Ana Silva",
        "usuario": "anasilva",
        "email": "ana@example.com",
        "nicho": "Beleza e Lifestyle",
        "seguidores": 45000,
        "link_rastreamento": "https://youshop.co/r/anasilva",
        "produto_atual": "Curso de Maquiagem Profissional",
        "produto_id": "prod_001",
        "comissao_percentual": 30,
        "stats": {
            "cliques_total": 1240,
            "vendas_total": 87,
            "taxa_conversao": 7.0,
            "comissao_acumulada": 2610.00,
            "comissao_pendente": 870.00,
            "ultimo_pagamento": "2026-11-01",
            "historico_30d": {
                "cliques": 320,
                "vendas": 22,
                "comissao": 660.00
            }
        },
        "dados_bancarios": {
            "tipo": "pix",
            "chave": "ana@example.com",
            "atualizado_em": "2026-09-15"
        }
    },
    {
        "id": "cr_002",
        "nome": "Carlos Mendes",
        "usuario": "carlosmendes",
        "email": "carlos@example.com",
        "nicho": "Finanças e Investimentos",
        "seguidores": 120000,
        "link_rastreamento": "https://youshop.co/r/carlosmendes",
        "produto_atual": "Mentoria de Finanças Pessoais",
        "produto_id": "prod_002",
        "comissao_percentual": 40,
        "stats": {
            "cliques_total": 5890,
            "vendas_total": 310,
            "taxa_conversao": 5.3,
            "comissao_acumulada": 15500.00,
            "comissao_pendente": 3200.00,
            "ultimo_pagamento": "2026-11-01",
            "historico_30d": {
                "cliques": 980,
                "vendas": 51,
                "comissao": 2550.00
            }
        },
        "dados_bancarios": {
            "tipo": "pix",
            "chave": "11999887766",
            "atualizado_em": "2026-10-02"
        }
    },
    {
        "id": "cr_003",
        "nome": "Juliana Costa",
        "usuario": "jucosta",
        "email": "ju@example.com",
        "nicho": "Fitness e Saúde",
        "seguidores": 28000,
        "link_rastreamento": "https://youshop.co/r/jucosta",
        "produto_atual": "Plano de Treino em Casa",
        "produto_id": "prod_003",
        "comissao_percentual": 25,
        "stats": {
            "cliques_total": 430,
            "vendas_total": 18,
            "taxa_conversao": 4.2,
            "comissao_acumulada": 540.00,
            "comissao_pendente": 150.00,
            "ultimo_pagamento": "2026-10-15",
            "historico_30d": {
                "cliques": 95,
                "vendas": 4,
                "comissao": 120.00
            }
        },
        "dados_bancarios": {
            "tipo": "pix",
            "chave": "ju@example.com",
            "atualizado_em": "2026-08-20"
        }
    },
    {
        "id": "cr_004",
        "nome": "Rafael Nunes",
        "usuario": "rafanunes",
        "email": "rafa@example.com",
        "nicho": "Games e Tecnologia",
        "seguidores": 75000,
        "link_rastreamento": "https://youshop.co/r/rafanunes",
        "produto_atual": "Curso de Edição de Vídeo",
        "produto_id": "prod_004",
        "comissao_percentual": 35,
        "stats": {
            "cliques_total": 2100,
            "vendas_total": 95,
            "taxa_conversao": 4.5,
            "comissao_acumulada": 4750.00,
            "comissao_pendente": 700.00,
            "ultimo_pagamento": "2026-11-05",
            "historico_30d": {
                "cliques": 540,
                "vendas": 24,
                "comissao": 1200.00
            }
        },
        "dados_bancarios": {
            "tipo": "pix",
            "chave": "rafa@example.com",
            "atualizado_em": "2026-10-10"
        }
    },
    {
        "id": "cr_005",
        "nome": "Mariana Pires",
        "usuario": "maripires",
        "email": "mari@example.com",
        "nicho": "Culinária e Gastronomia",
        "seguidores": 15000,
        "link_rastreamento": "https://youshop.co/r/maripires",
        "produto_atual": "E-book Receitas Fit",
        "produto_id": "prod_005",
        "comissao_percentual": 50,
        "stats": {
            "cliques_total": 210,
            "vendas_total": 12,
            "taxa_conversao": 5.7,
            "comissao_acumulada": 300.00,
            "comissao_pendente": 50.00,
            "ultimo_pagamento": "2026-10-01",
            "historico_30d": {
                "cliques": 60,
                "vendas": 5,
                "comissao": 125.00
            }
        },
        "dados_bancarios": {
            "tipo": "pix",
            "chave": "12345678901",
            "atualizado_em": "2026-07-30"
        }
    }
]

if __name__ == "__main__":
    output_path = "data/creators.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(creators, f, ensure_ascii=False, indent=2)
    print(f"✅ {len(creators)} creators gerados em {output_path}")
