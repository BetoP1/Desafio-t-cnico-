/**
 * YouShop Creator Bot — Frontend Script
 *
 * URL da API em produção (Render.com). Para testar localmente contra o
 * backend local, defina `window.YOUSHOP_API_URL = "http://localhost:8000"`
 * antes deste script (ex: numa tag <script> inline no index.html).
 */

const API_URL = window.YOUSHOP_API_URL || "https://youshop-creator-bot.onrender.com";

// Estado da conversa
let conversationHistory = [];
let isOpen = false;
let isTyping = false;

// Detectar username do creator (simulado — em produção viria do login)
let currentUsername = null;

// ===== Toggle do widget =====

function toggleChat() {
  isOpen = !isOpen;
  const widget = document.getElementById("chatWidget");
  const fabIconOpen = document.getElementById("fabIconOpen");
  const fabIconClose = document.getElementById("fabIconClose");
  const pulse = document.querySelector(".fab-pulse");

  if (isOpen) {
    widget.classList.add("open");
    widget.setAttribute("aria-hidden", "false");
    fabIconOpen.style.display = "none";
    fabIconClose.style.display = "block";
    if (pulse) pulse.style.display = "none"; // Remove pulso ao abrir
    document.getElementById("chatInput").focus();
  } else {
    widget.classList.remove("open");
    widget.setAttribute("aria-hidden", "true");
    fabIconOpen.style.display = "block";
    fabIconClose.style.display = "none";
  }
}

// ===== Enviar mensagem =====

async function sendMessage() {
  const input = document.getElementById("chatInput");
  const message = input.value.trim();

  if (!message || isTyping) return;

  input.value = "";
  hideQuickReplies();
  appendMessage("user", message);

  conversationHistory.push({ role: "user", content: message });

  const typingId = showTyping();
  isTyping = true;

  try {
    const response = await fetch(`${API_URL}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: message,
        conversation_history: conversationHistory.slice(-10), // Envia últimas 10 mensagens
        username: currentUsername,
      }),
    });

    if (!response.ok) {
      const err = await response.json().catch(() => ({}));
      throw new Error(err.detail || `Erro ${response.status}`);
    }

    const data = await response.json();
    removeTyping(typingId);

    appendMessage("bot", data.answer, data.escalated, data.quick_link);
    conversationHistory.push({ role: "assistant", content: data.answer });

    // Personalização: se usou dados do creator, mostra badge
    if (data.creator_data_used) {
      showCreatorDataBadge();
    }

  } catch (error) {
    removeTyping(typingId);
    const errorMsg = error.message.includes("Failed to fetch")
      ? "Não consegui me conectar ao servidor. Tente novamente em instantes. 🔌"
      : `Algo deu errado: ${error.message}`;
    appendMessage("bot", errorMsg, false);
  } finally {
    isTyping = false;
  }
}

function sendQuickReply(text) {
  document.getElementById("chatInput").value = text;
  sendMessage();
}

// ===== Renderização de mensagens =====

function appendMessage(role, content, escalated = false, quickLink = null) {
  const container = document.getElementById("chatMessages");

  const msgDiv = document.createElement("div");
  msgDiv.className = `msg ${role}${escalated ? " escalated" : ""}`;

  const bubble = document.createElement("div");
  bubble.className = "msg-bubble";
  bubble.innerHTML = formatMessage(content);

  const time = document.createElement("div");
  time.className = "msg-time";
  time.textContent = getTime();

  msgDiv.appendChild(bubble);

  if (role === "bot" && quickLink) {
    msgDiv.insertAdjacentHTML("beforeend", renderQuickLink(quickLink));
  }

  msgDiv.appendChild(time);
  container.appendChild(msgDiv);

  scrollToBottom();
}

function renderQuickLink(ql) {
  return `
    <div class="quick-link-card" style="margin-top:8px; background:rgba(200,241,53,0.06);
      border:1px solid rgba(200,241,53,0.2); border-radius:14px; padding:12px 14px;
      display:flex; align-items:center; justify-content:space-between; gap:10px;">
      <div>
        <div style="font-size:13px;font-weight:600;color:#fff;">${ql.label}</div>
        <div style="font-size:11px;color:rgba(255,255,255,0.4);margin-top:2px;">${ql.hint}</div>
      </div>
      <a href="${ql.path}" style="background:#c8f135;color:#0a0a0f;font-size:12px;
        font-weight:700;padding:8px 14px;border-radius:8px;text-decoration:none;
        white-space:nowrap;">Acessar →</a>
    </div>`;
}

function formatMessage(text) {
  // Converte markdown básico para HTML
  return text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
    .replace(/\*(.*?)\*/g, "<em>$1</em>")
    .replace(/`(.*?)`/g, "<code>$1</code>")
    .replace(/\n- (.*)/g, "<li>$1</li>")
    .replace(/(<li>.*<\/li>)/gs, "<ul>$1</ul>")
    .replace(/\n\n/g, "<br/><br/>")
    .replace(/\n/g, "<br/>");
}

function showTyping() {
  const container = document.getElementById("chatMessages");
  const id = "typing-" + Date.now();

  const msgDiv = document.createElement("div");
  msgDiv.className = "msg bot typing";
  msgDiv.id = id;

  const bubble = document.createElement("div");
  bubble.className = "msg-bubble";
  bubble.innerHTML = `
    <span class="typing-dot"></span>
    <span class="typing-dot"></span>
    <span class="typing-dot"></span>
  `;

  msgDiv.appendChild(bubble);
  container.appendChild(msgDiv);
  scrollToBottom();

  return id;
}

function removeTyping(id) {
  const el = document.getElementById(id);
  if (el) el.remove();
}

function hideQuickReplies() {
  const qr = document.getElementById("quickReplies");
  if (qr) {
    qr.style.display = "none";
  }
}

function showCreatorDataBadge() {
  // Adiciona mensagem sutil que usou dados personalizados
  const container = document.getElementById("chatMessages");
  const badge = document.createElement("div");
  badge.style.cssText = "text-align:center; font-size:11px; color:rgba(200,241,53,0.5); padding:4px 0;";
  badge.textContent = "✦ Resposta personalizada com seus dados";
  container.appendChild(badge);
}

function scrollToBottom() {
  const container = document.getElementById("chatMessages");
  container.scrollTop = container.scrollHeight;
}

function getTime() {
  const now = new Date();
  return now.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });
}

// ===== Username do creator (simulação de login) =====

function setCreatorUsername(username) {
  currentUsername = username;
  if (username) {
    console.log(`[YouShop Bot] Creator identificado: @${username}`);
  }
}

// Simulação: detecta username na URL (?creator=anasilva)
(function detectUsernameFromURL() {
  const params = new URLSearchParams(window.location.search);
  const username = params.get("creator");
  if (username) {
    setCreatorUsername(username);
  }
})();

// ===== Teclas de atalho =====
document.addEventListener("keydown", (e) => {
  // ESC fecha o widget
  if (e.key === "Escape" && isOpen) {
    toggleChat();
  }
});
