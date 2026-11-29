# YouShop Creator Bot 🤖

Assistente de IA para responder dúvidas de creators da plataforma YouShop.

## Stack
- **Backend**: Python + FastAPI + RAG simplificado
- **LLM**: OpenAI GPT-4o-mini ou Groq (gratuito)
- **Frontend**: HTML/CSS/JS (clone da identidade YouShop)
- **Deploy**: Cloudflare Pages (frontend) + Render.com (backend)

## Rodando localmente

### 1. Backend
```bash
cd youshop-creator-bot

# Instalar dependências
pip install -r requirements.txt

# Configurar variáveis de ambiente
cp .env.example .env
# Edite .env e adicione sua OPENAI_API_KEY ou GROQ_API_KEY

# Gerar dados de teste
python tests/generate_data.py

# Iniciar a API
uvicorn app.main:app --reload --port 8000
```

API disponível em: http://localhost:8000
Documentação: http://localhost:8000/docs

### 2. Frontend
```bash
# Opção 1: extensão Live Server no VSCode
# Opção 2: Python
cd frontend
python -m http.server 5500
```

Acesse: http://localhost:5500

> Para testar com dados personalizados de um creator, acesse:  
> `http://localhost:5500/?creator=anasilva`

### 3. Rodando testes
```bash
pytest tests/ -v
```

## Deploy

### Frontend (Cloudflare Pages)
1. Faça push do repositório para o GitHub
2. Acesse [pages.cloudflare.com](https://pages.cloudflare.com)
3. Conecte seu repositório
4. Build output directory: `frontend`
5. Sem build command necessário

Após o deploy, edite `frontend/script.js` e atualize a variável `API_URL` para a URL do backend no Render.

### Backend (Render.com)
1. Acesse [render.com](https://render.com) e crie um novo **Web Service**
2. Conecte o repositório GitHub
3. Configurações:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Adicione as variáveis de ambiente (LLM_PROVIDER, OPENAI_API_KEY ou GROQ_API_KEY)

> ⚠️ **Free tier do Render.com** entra em modo sleep após 15 minutos de inatividade.  
> Acesse a URL do backend antes da apresentação para "acordar" o servidor.

## Estrutura
```
youshop-creator-bot/
├── app/
│   ├── main.py        # FastAPI endpoints
│   ├── agent.py       # Orquestra LLM + contexto
│   ├── knowledge.py   # Busca na base de conhecimento
│   └── data.py        # Dados simulados dos creators
├── knowledge/
│   └── youshop_faq.md # FAQ com regras e informações da YouShop
├── data/
│   └── creators.json  # Creators simulados (gerado pelo generate_data.py)
├── tests/
│   ├── generate_data.py
│   ├── test_knowledge.py
│   └── test_data.py
└── frontend/
    ├── index.html
    ├── style.css
    ├── chat-widget.css
    └── script.js
```

## Diferenciais
- **Respostas grounded**: o bot só responde com base no FAQ oficial, nunca inventa regras
- **Dados personalizados**: quando o creator identifica seu usuário, o bot consulta seus stats reais (cliques, vendas, comissão) e personaliza a resposta
- **Escalação automática**: quando não sabe a resposta, encaminha para suporte humano
- **Identidade YouShop**: frontend clona a identidade visual da plataforma
