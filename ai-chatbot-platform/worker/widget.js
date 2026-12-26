/* Digital Quick Solution AI Chatbot widget
 * Usage (one script tag on any website):
 *   <script src="https://YOUR-PANEL-DOMAIN/widget.js" data-bot-id="bot_xxxx" defer></script>
 * Optional: data-color="#6d28d9" (the bot's saved brand color, when set in
 * the panel, takes over once the bot info loads).
 * One customer's whole chat = 1 conversation: the session id is kept in
 * sessionStorage per bot and rotated after 30 minutes of inactivity.
 */
(function () {
  'use strict';
  var script = document.currentScript;
  if (!script) return;
  var botId = script.getAttribute('data-bot-id');
  if (!botId) { console.warn('[DQS Chat] data-bot-id missing'); return; }
  var apiBase = new URL(script.src).origin;
  var HEX = /^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$/;
  var initialColor = script.getAttribute('data-color');
  if (!initialColor || !HEX.test(initialColor)) initialColor = '#6d28d9';

  /* ---------- session (per bot, 30-minute inactivity rotation) ---------- */
  var SESSION_KEY = 'dqs-chat-' + botId;
  var IDLE_MS = 30 * 60 * 1000;
  var memorySession = null;
  function newSessionId() {
    return 'web-' + Math.random().toString(36).slice(2, 10) + Math.random().toString(36).slice(2, 6);
  }
  function readSession() {
    try {
      var raw = window.sessionStorage.getItem(SESSION_KEY);
      if (raw) {
        var parsed = JSON.parse(raw);
        if (parsed && typeof parsed.id === 'string' && parsed.id) return parsed;
      }
    } catch (e) { /* sessionStorage unavailable: fall back to memory */ }
    return memorySession;
  }
  function writeSession(s) {
    memorySession = s;
    try { window.sessionStorage.setItem(SESSION_KEY, JSON.stringify(s)); } catch (e) { /* ignore */ }
  }
  function currentSessionId(touch) {
    var now = Date.now();
    var s = readSession();
    if (!s || !s.lastActivity || now - s.lastActivity > IDLE_MS) {
      s = { id: newSessionId(), lastActivity: now };
      writeSession(s);
      return s.id;
    }
    if (touch) { s.lastActivity = now; writeSession(s); }
    return s.id;
  }
  currentSessionId(false);

  /* ---------- styles ---------- */
  var style = document.createElement('style');
  style.textContent =
    '.dqs-chat-btn{position:fixed;right:20px;bottom:20px;z-index:99999;width:58px;height:58px;border-radius:50%;border:0;background:var(--dqs-brand,#6d28d9);color:#fff;font-size:26px;cursor:pointer;box-shadow:0 8px 24px rgba(0,0,0,.25)}' +
    '.dqs-chat-box{position:fixed;right:20px;bottom:90px;z-index:99999;width:min(360px,calc(100vw - 32px));height:min(540px,calc(100vh - 120px));background:#fff;border-radius:16px;box-shadow:0 16px 48px rgba(0,0,0,.28);display:none;flex-direction:column;overflow:hidden;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;box-sizing:border-box}' +
    '.dqs-chat-box.open{display:flex}' +
    '.dqs-chat-box *{box-sizing:border-box}' +
    '.dqs-chat-head{background:var(--dqs-brand,#6d28d9);color:#fff;padding:12px 16px;font-weight:700;font-size:15px;display:flex;align-items:center;gap:10px}' +
    '.dqs-chat-logo{width:32px;height:32px;border-radius:50%;object-fit:cover;background:#fff;display:none;flex:0 0 auto}' +
    '.dqs-chat-msgs{flex:1;overflow-y:auto;padding:14px;background:#faf9fc;display:flex;flex-direction:column;gap:8px}' +
    '.dqs-msg{max-width:85%;padding:9px 12px;border-radius:14px;font-size:14px;line-height:1.45;white-space:pre-wrap;word-wrap:break-word}' +
    '.dqs-msg.bot{background:#fff;border:1px solid #e7e2f2;align-self:flex-start;border-bottom-left-radius:4px}' +
    '.dqs-msg.user{background:var(--dqs-brand,#6d28d9);color:#fff;align-self:flex-end;border-bottom-right-radius:4px}' +
    '.dqs-lead-bar{padding:6px 10px 0;background:#fff}' +
    '.dqs-lead-toggle{width:100%;background:#fff;color:var(--dqs-brand,#6d28d9);border:1px solid var(--dqs-brand,#6d28d9);border-radius:10px;padding:7px 10px;font-size:13px;font-weight:600;cursor:pointer}' +
    '.dqs-lead-form{align-self:stretch;background:#fff;border:1px solid #e7e2f2;border-radius:14px;padding:12px;display:flex;flex-direction:column;gap:8px}' +
    '.dqs-lead-form h4{margin:0;font-size:14px;color:#222}' +
    '.dqs-lead-form label{font-size:12px;font-weight:600;color:#555;display:flex;flex-direction:column;gap:3px}' +
    '.dqs-lead-form input,.dqs-lead-form select,.dqs-lead-form textarea{width:100%;border:1px solid #ddd;border-radius:8px;padding:8px;font-size:14px;font-family:inherit;outline:none;background:#fff;color:#222}' +
    '.dqs-lead-form textarea{resize:vertical;min-height:52px}' +
    '.dqs-lead-submit{background:var(--dqs-brand,#6d28d9);color:#fff;border:0;border-radius:10px;padding:10px;font-weight:600;font-size:14px;cursor:pointer}' +
    '.dqs-lead-submit:disabled{opacity:.6;cursor:default}' +
    '.dqs-lead-error{color:#b91c1c;font-size:13px;display:none}' +
    '.dqs-lead-done{font-size:14px;line-height:1.45;color:#222}' +
    '.dqs-chat-form{display:flex;gap:8px;padding:10px;border-top:1px solid #eee;background:#fff}' +
    '.dqs-chat-form input{flex:1;min-width:0;border:1px solid #ddd;border-radius:10px;padding:10px;font-size:14px;outline:none}' +
    '.dqs-chat-form button{background:var(--dqs-brand,#6d28d9);color:#fff;border:0;border-radius:10px;padding:0 16px;font-weight:600;cursor:pointer}';
  document.head.appendChild(style);

  /* ---------- DOM (textContent only for anything from the server) ---------- */
  var btn = document.createElement('button');
  btn.className = 'dqs-chat-btn';
  btn.setAttribute('aria-label', 'Open chat');
  btn.textContent = '💬';

  var box = document.createElement('div');
  box.className = 'dqs-chat-box';

  var head = document.createElement('div');
  head.className = 'dqs-chat-head';
  var logo = document.createElement('img');
  logo.className = 'dqs-chat-logo';
  logo.alt = '';
  logo.addEventListener('error', function () { logo.style.display = 'none'; });
  var headTitle = document.createElement('span');
  headTitle.textContent = 'Chat with us';
  head.appendChild(logo);
  head.appendChild(headTitle);

  var msgs = document.createElement('div');
  msgs.className = 'dqs-chat-msgs';

  var leadBar = document.createElement('div');
  leadBar.className = 'dqs-lead-bar';
  var leadToggle = document.createElement('button');
  leadToggle.type = 'button';
  leadToggle.className = 'dqs-lead-toggle';
  leadToggle.textContent = 'Leave your number';
  leadBar.appendChild(leadToggle);

  var form = document.createElement('form');
  form.className = 'dqs-chat-form';
  var input = document.createElement('input');
  input.type = 'text';
  input.placeholder = 'Type your message...';
  input.maxLength = 2000;
  input.autocomplete = 'off';
  var sendBtn = document.createElement('button');
  sendBtn.type = 'submit';
  sendBtn.textContent = 'Send';
  form.appendChild(input);
  form.appendChild(sendBtn);

  box.appendChild(head);
  box.appendChild(msgs);
  box.appendChild(leadBar);
  box.appendChild(form);

  function applyBrandColor(color) {
    if (!color || !HEX.test(color)) return;
    btn.style.setProperty('--dqs-brand', color);
    box.style.setProperty('--dqs-brand', color);
  }
  applyBrandColor(initialColor);

  document.body.appendChild(btn);
  document.body.appendChild(box);

  var welcomed = false;
  var welcomeMessage = null;
  var botInfoLoaded = false;

  function addMsg(text, who) {
    var d = document.createElement('div');
    d.className = 'dqs-msg ' + who;
    d.textContent = text;
    msgs.appendChild(d);
    msgs.scrollTop = msgs.scrollHeight;
    return d;
  }
  function showWelcome() {
    if (welcomed) return;
    welcomed = true;
    addMsg(welcomeMessage || 'Hello! How can I help you?', 'bot');
  }

  /* Fetch branding/logo/welcome on load so the button is already branded
   * before the visitor opens the chat. */
  fetch(apiBase + '/api/public/bots/' + encodeURIComponent(botId))
    .then(function (r) { return r.json(); })
    .then(function (d) {
      botInfoLoaded = true;
      if (d && !d.error) {
        if (d.botName) headTitle.textContent = d.botName;
        if (d.brandColor) applyBrandColor(d.brandColor);
        if (d.logoUrl && /^https?:\/\//i.test(d.logoUrl)) {
          logo.src = d.logoUrl;
          logo.style.display = 'block';
        }
        if (d.welcomeMessage) welcomeMessage = d.welcomeMessage;
      }
      if (box.classList.contains('open')) showWelcome();
    })
    .catch(function () {
      botInfoLoaded = true;
      if (box.classList.contains('open')) showWelcome();
    });

  btn.addEventListener('click', function () {
    box.classList.toggle('open');
    if (box.classList.contains('open')) {
      currentSessionId(true);
      input.focus();
      if (botInfoLoaded) showWelcome();
    }
  });

  /* ---------- lead form ---------- */
  var leadFormEl = null;
  var leadFields = null;

  function field(labelText, control) {
    var label = document.createElement('label');
    var span = document.createElement('span');
    span.textContent = labelText;
    label.appendChild(span);
    label.appendChild(control);
    return label;
  }
  function textInput(type, placeholder, maxLength) {
    var el = document.createElement('input');
    el.type = type;
    if (placeholder) el.placeholder = placeholder;
    if (maxLength) el.maxLength = maxLength;
    return el;
  }
  function syncLeadTypeFields() {
    if (!leadFields) return;
    leadFields.dateTimeWrap.style.display = leadFields.type.value === 'booking' ? '' : 'none';
    leadFields.itemsWrap.style.display = leadFields.type.value === 'order' ? '' : 'none';
  }

  function showLeadForm(presetType) {
    if (leadFormEl && leadFields) {
      if (presetType) leadFields.type.value = presetType;
      syncLeadTypeFields();
      leadFormEl.scrollIntoView({ block: 'nearest' });
      msgs.scrollTop = msgs.scrollHeight;
      return;
    }
    var wrap = document.createElement('div');
    wrap.className = 'dqs-lead-form';
    var title = document.createElement('h4');
    title.textContent = 'Leave your number';
    wrap.appendChild(title);

    var name = textInput('text', 'Your name', 100);
    name.autocomplete = 'name';
    var phone = textInput('tel', 'Your WhatsApp number', 40);
    phone.autocomplete = 'tel';
    var email = textInput('email', 'Email (optional)', 160);
    email.autocomplete = 'email';
    var type = document.createElement('select');
    [['enquiry', 'Enquiry'], ['booking', 'Booking'], ['order', 'Order']].forEach(function (pair) {
      var opt = document.createElement('option');
      opt.value = pair[0];
      opt.textContent = pair[1];
      type.appendChild(opt);
    });
    if (presetType) type.value = presetType;
    var dateTime = textInput('datetime-local', '', 100);
    var items = textInput('text', 'What would you like to order?', 1000);
    var message = document.createElement('textarea');
    message.placeholder = 'Message / note (optional)';
    message.maxLength = 1000;

    var dateTimeWrap = field('Date & time', dateTime);
    var itemsWrap = field('Items', items);

    wrap.appendChild(field('Name *', name));
    wrap.appendChild(field('Phone / WhatsApp number *', phone));
    wrap.appendChild(field('Email', email));
    wrap.appendChild(field('Type', type));
    wrap.appendChild(dateTimeWrap);
    wrap.appendChild(itemsWrap);
    wrap.appendChild(field('Message', message));

    var error = document.createElement('div');
    error.className = 'dqs-lead-error';
    wrap.appendChild(error);

    var submit = document.createElement('button');
    submit.type = 'button';
    submit.className = 'dqs-lead-submit';
    submit.textContent = 'Send';
    wrap.appendChild(submit);

    leadFormEl = wrap;
    leadFields = {
      name: name, phone: phone, email: email, type: type,
      dateTime: dateTime, items: items, message: message,
      dateTimeWrap: dateTimeWrap, itemsWrap: itemsWrap,
      error: error, submit: submit
    };
    type.addEventListener('change', syncLeadTypeFields);
    syncLeadTypeFields();

    submit.addEventListener('click', function () {
      var nameVal = name.value.trim();
      var phoneVal = phone.value.trim();
      error.style.display = 'none';
      if (!nameVal) {
        error.textContent = 'Please write your name.';
        error.style.display = 'block';
        return;
      }
      if (phoneVal.replace(/\D/g, '').length < 7) {
        error.textContent = 'Please write a valid phone/WhatsApp number.';
        error.style.display = 'block';
        return;
      }
      submit.disabled = true;
      submit.textContent = 'Sending...';
      fetch(apiBase + '/api/public/bots/' + encodeURIComponent(botId) + '/leads', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: nameVal,
          phone: phoneVal,
          email: email.value.trim(),
          type: type.value,
          dateTime: type.value === 'booking' ? dateTime.value : '',
          items: type.value === 'order' ? items.value.trim() : '',
          message: message.value.trim(),
          sessionId: currentSessionId(true)
        })
      })
        .then(function (r) { return r.json(); })
        .then(function (d) {
          if (d && d.ok) {
            wrap.textContent = '';
            var done = document.createElement('div');
            done.className = 'dqs-lead-done';
            done.textContent = 'Thank you! Your details have been received. The business will contact you soon.';
            wrap.appendChild(done);
            leadFields = null;
            msgs.scrollTop = msgs.scrollHeight;
          } else {
            submit.disabled = false;
            submit.textContent = 'Send';
            error.textContent = (d && d.error) || 'Sorry, something went wrong. Please try again.';
            error.style.display = 'block';
          }
        })
        .catch(function () {
          submit.disabled = false;
          submit.textContent = 'Send';
          error.textContent = 'Sorry, connection problem. Please try again.';
          error.style.display = 'block';
        });
    });

    msgs.appendChild(wrap);
    msgs.scrollTop = msgs.scrollHeight;
    name.focus();
  }

  leadToggle.addEventListener('click', function () { showLeadForm(null); });

  /* ---------- chat ---------- */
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
      body: JSON.stringify({ message: text, sessionId: currentSessionId(true) })
    })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        typing.textContent = d.reply || d.error || 'Sorry, something went wrong.';
        msgs.scrollTop = msgs.scrollHeight;
        if (d.leadPrompt && d.leadPrompt.type) showLeadForm(d.leadPrompt.type);
      })
      .catch(function () { typing.textContent = 'Sorry, connection problem. Please try again.'; });
  });
})();
