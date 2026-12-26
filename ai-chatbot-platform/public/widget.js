/* Digital Quick Solution AI Chatbot widget — Phase 1
 * Usage (one script tag on any website):
 *   <script src="https://YOUR-PANEL-DOMAIN/widget.js" data-bot-id="bot_xxxx" defer></script>
 * Optional: data-color="#6d28d9"
 */
(function () {
  'use strict';
  var script = document.currentScript;
  if (!script) return;
  var botId = script.getAttribute('data-bot-id');
  if (!botId) { console.warn('[DQS Chat] data-bot-id missing'); return; }
  var color = script.getAttribute('data-color') || '#6d28d9';
  var apiBase = new URL(script.src).origin;
  var sessionId = 'web-' + Math.random().toString(36).slice(2, 10);

  var style = document.createElement('style');
  style.textContent =
    '.dqs-chat-btn{position:fixed;right:20px;bottom:20px;z-index:99999;width:58px;height:58px;border-radius:50%;border:0;background:' + color + ';color:#fff;font-size:26px;cursor:pointer;box-shadow:0 8px 24px rgba(0,0,0,.25)}' +
    '.dqs-chat-box{position:fixed;right:20px;bottom:90px;z-index:99999;width:min(360px,calc(100vw - 32px));height:min(520px,calc(100vh - 120px));background:#fff;border-radius:16px;box-shadow:0 16px 48px rgba(0,0,0,.28);display:none;flex-direction:column;overflow:hidden;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif}' +
    '.dqs-chat-box.open{display:flex}' +
    '.dqs-chat-head{background:' + color + ';color:#fff;padding:14px 16px;font-weight:700;font-size:15px}' +
    '.dqs-chat-msgs{flex:1;overflow-y:auto;padding:14px;background:#faf9fc;display:flex;flex-direction:column;gap:8px}' +
    '.dqs-msg{max-width:85%;padding:9px 12px;border-radius:14px;font-size:14px;line-height:1.45;white-space:pre-wrap;word-wrap:break-word}' +
    '.dqs-msg.bot{background:#fff;border:1px solid #e7e2f2;align-self:flex-start;border-bottom-left-radius:4px}' +
    '.dqs-msg.user{background:' + color + ';color:#fff;align-self:flex-end;border-bottom-right-radius:4px}' +
    '.dqs-chat-form{display:flex;gap:8px;padding:10px;border-top:1px solid #eee;background:#fff}' +
    '.dqs-chat-form input{flex:1;border:1px solid #ddd;border-radius:10px;padding:10px;font-size:14px;outline:none}' +
    '.dqs-chat-form button{background:' + color + ';color:#fff;border:0;border-radius:10px;padding:0 16px;font-weight:600;cursor:pointer}';
  document.head.appendChild(style);

  var btn = document.createElement('button');
  btn.className = 'dqs-chat-btn';
  btn.setAttribute('aria-label', 'Open chat');
  btn.textContent = '💬';

  var box = document.createElement('div');
  box.className = 'dqs-chat-box';
  box.innerHTML =
    '<div class="dqs-chat-head">Chat with us</div>' +
    '<div class="dqs-chat-msgs"></div>' +
    '<form class="dqs-chat-form"><input type="text" placeholder="Type your message..." maxlength="2000" autocomplete="off"><button type="submit">Send</button></form>';

  document.body.appendChild(btn);
  document.body.appendChild(box);

  var msgs = box.querySelector('.dqs-chat-msgs');
  var head = box.querySelector('.dqs-chat-head');
  var form = box.querySelector('.dqs-chat-form');
  var input = form.querySelector('input');
  var welcomed = false;

  function addMsg(text, who) {
    var d = document.createElement('div');
    d.className = 'dqs-msg ' + who;
    d.textContent = text;
    msgs.appendChild(d);
    msgs.scrollTop = msgs.scrollHeight;
    return d;
  }

  btn.addEventListener('click', function () {
    box.classList.toggle('open');
    if (box.classList.contains('open')) {
      input.focus();
      if (!welcomed) {
        welcomed = true;
        fetch(apiBase + '/api/public/bots/' + encodeURIComponent(botId))
          .then(function (r) { return r.json(); })
          .then(function (d) {
            if (d.botName) head.textContent = d.botName;
            addMsg(d.welcomeMessage || 'Hello! How can I help you?', 'bot');
          })
          .catch(function () { addMsg('Hello! How can I help you?', 'bot'); });
      }
    }
  });

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var text = input.value.trim();
    if (!text) return;
    input.value = '';
    addMsg(text, 'user');
    var typing = addMsg('...', 'bot');
    fetch(apiBase + '/api/public/bots/' + encodeURIComponent(botId) + '/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: text, sessionId: sessionId })
    })
      .then(function (r) { return r.json(); })
      .then(function (d) { typing.textContent = d.reply || d.error || 'Sorry, something went wrong.'; msgs.scrollTop = msgs.scrollHeight; })
      .catch(function () { typing.textContent = 'Sorry, connection problem. Please try again.'; });
  });
})();
