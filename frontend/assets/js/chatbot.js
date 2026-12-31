import { apiRequest } from './api.js';

const CHAT_SESSION_KEY = 'localfix_chat_session_uuid';

function formatMessageText(text) {
  return String(text || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\n/g, '<br>');
}

export async function initChatbotWidget() {
  if (document.getElementById('lfChatFab')) return;

  const fab = document.createElement('button');
  fab.id = 'lfChatFab';
  fab.className = 'lf-chat-fab';
  fab.title = 'Ask LocalFix AI Assistant';
  fab.innerHTML = '<i class="bi bi-chat-dots-fill"></i>';

  const panel = document.createElement('div');
  panel.id = 'lfChatPanel';
  panel.className = 'lf-chat-panel';
  panel.innerHTML = `
    <div class="lf-chat-header">
      <div class="d-flex align-items-center gap-2">
        <span class="badge bg-light text-primary rounded-circle p-2"><i class="bi bi-robot"></i></span>
        <div>
          <div class="fw-bold small">LocalFix AI Assistant</div>
          <div class="opacity-75" style="font-size: 0.72rem;">Live catalog &amp; booking help</div>
        </div>
      </div>
      <div class="d-flex align-items-center gap-1">
        <button id="lfChatNewBtn" class="btn btn-sm btn-outline-light py-0 px-2" title="New Chat">New</button>
        <button id="lfChatCloseBtn" class="btn btn-sm text-white" aria-label="Close"><i class="bi bi-x-lg"></i></button>
      </div>
    </div>
    <div id="lfChatBody" class="lf-chat-body"></div>
    <div id="lfChatSuggestions" class="lf-chat-suggestions"></div>
    <form id="lfChatForm" class="p-2 bg-white border-top d-flex gap-2">
      <input id="lfChatInput" type="text" class="form-control form-control-sm" placeholder="Ask prices, services, or booking status..." maxlength="1000" required>
      <button id="lfChatSendBtn" type="submit" class="btn btn-primary btn-sm px-3">
        <i class="bi bi-send-fill"></i>
      </button>
    </form>
  `;

  document.body.appendChild(fab);
  document.body.appendChild(panel);

  const bodyEl = panel.querySelector('#lfChatBody');
  const sugEl = panel.querySelector('#lfChatSuggestions');
  const formEl = panel.querySelector('#lfChatForm');
  const inputEl = panel.querySelector('#lfChatInput');

  function appendBubble(role, text, actions = []) {
    const div = document.createElement('div');
    div.className = `lf-msg-bubble ${role === 'user' ? 'lf-msg-user' : 'lf-msg-assistant'}`;
    div.innerHTML = formatMessageText(text);

    if (actions && actions.length) {
      const wrap = document.createElement('div');
      wrap.className = 'd-flex flex-wrap gap-1 mt-2';
      actions.forEach((act) => {
        const a = document.createElement('a');
        a.href = act.url;
        a.className = 'btn btn-outline-primary btn-sm py-0 px-2';
        a.style.fontSize = '0.74rem';
        a.textContent = act.label;
        wrap.appendChild(a);
      });
      div.appendChild(wrap);
    }

    bodyEl.appendChild(div);
    bodyEl.scrollTop = bodyEl.scrollHeight;
  }

  function showWelcome() {
    bodyEl.innerHTML = '';
    appendBubble(
      'assistant',
      "Hi! I'm the **LocalFix AI Assistant**. Ask me about service prices, category recommendations, how booking works, or check your booking status!"
    );
  }

  async function loadHistoryOrWelcome() {
    const savedUuid = localStorage.getItem(CHAT_SESSION_KEY);
    if (!savedUuid) {
      showWelcome();
      return;
    }
    try {
      const session = await apiRequest(`/chatbot/sessions/${encodeURIComponent(savedUuid)}`);
      bodyEl.innerHTML = '';
      if (!session.messages.length) {
        showWelcome();
        return;
      }
      session.messages.forEach((m) => {
        const actions = m.metadata_json?.suggested_actions || [];
        appendBubble(m.sender_role, m.message_text, actions);
      });
    } catch {
      localStorage.removeItem(CHAT_SESSION_KEY);
      showWelcome();
    }
  }

  async function loadSuggestions() {
    try {
      const res = await apiRequest('/chatbot/suggestions');
      sugEl.innerHTML = '';
      (res.questions || []).slice(0, 4).forEach((q) => {
        const chip = document.createElement('button');
        chip.type = 'button';
        chip.className = 'lf-chat-chip';
        chip.textContent = q;
        chip.addEventListener('click', () => sendMessage(q));
        sugEl.appendChild(chip);
      });
    } catch {
      sugEl.innerHTML = '';
    }
  }

  async function sendMessage(text) {
    const clean = text.trim();
    if (!clean) return;
    appendBubble('user', clean);
    inputEl.value = '';

    const typing = document.createElement('div');
    typing.className = 'lf-msg-bubble lf-msg-assistant lf-typing-dots';
    typing.innerHTML = '<span></span><span></span><span></span>';
    bodyEl.appendChild(typing);
    bodyEl.scrollTop = bodyEl.scrollHeight;

    try {
      const sessionUuid = localStorage.getItem(CHAT_SESSION_KEY);
      const res = await apiRequest('/chatbot/message', {
        method: 'POST',
        body: JSON.stringify({ session_uuid: sessionUuid, message: clean }),
      });
      typing.remove();
      localStorage.setItem(CHAT_SESSION_KEY, res.session_uuid);
      appendBubble('assistant', res.assistant_message.message_text, res.suggested_actions || []);
    } catch (err) {
      typing.remove();
      appendBubble('assistant', `Sorry, I ran into an issue: ${err.message}`);
    }
  }

  let initialized = false;
  fab.addEventListener('click', async () => {
    panel.classList.toggle('open');
    if (panel.classList.contains('open') && !initialized) {
      initialized = true;
      await Promise.all([loadHistoryOrWelcome(), loadSuggestions()]);
    }
  });

  panel.querySelector('#lfChatCloseBtn').addEventListener('click', () => {
    panel.classList.remove('open');
  });

  panel.querySelector('#lfChatNewBtn').addEventListener('click', () => {
    localStorage.removeItem(CHAT_SESSION_KEY);
    showWelcome();
  });

  formEl.addEventListener('submit', (e) => {
    e.preventDefault();
    sendMessage(inputEl.value);
  });
}
