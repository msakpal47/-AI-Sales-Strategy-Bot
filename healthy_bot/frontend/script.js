let currentSessionId = null;

function escapeHtml(str) {
  return String(str).replace(/[&<>"']/g, (m) => ({
    "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#039;"
  }[m]));
}

async function send() {
  const input = document.getElementById("input");
  const chat = document.getElementById("chat");
  const btn = document.getElementById("sendBtn");
  const text = input.value.trim();
  if (!text) return;

  chat.innerHTML += `<div class="user">${escapeHtml(text)}</div>`;
  input.value = "";
  btn.disabled = true;
  chat.scrollTop = chat.scrollHeight;

  try {
    const res = await fetch("/chat", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({
        message: text,
        session_id: currentSessionId
      })
    });

    if (!res.ok) {
      const errText = await res.text();
      chat.innerHTML += `<div class="bot">Server error (${res.status}). ${escapeHtml(errText)}</div>`;
      chat.scrollTop = chat.scrollHeight;
      btn.disabled = false;
      return;
    }

    const data = await res.json();

    // Save session ID for follow-up questions
    if (data.session_id) {
      currentSessionId = data.session_id;
    }

    let meta = "";
    if (data.matched_condition && data.condition_url) {
      meta = `<div class="meta">
                Matched: <b>${escapeHtml(data.matched_condition)}</b> —
                <a href="${escapeHtml(data.condition_url)}" target="_blank" rel="noreferrer">source</a>
              </div>`;
    } else if (data.type === "medicine" && data.url) {
      meta = `<div class="meta">
                <a href="${escapeHtml(data.url)}" target="_blank" rel="noreferrer">medicine source</a>
              </div>`;
    }

    chat.innerHTML += `<div class="bot">${escapeHtml(data.reply)}${meta}</div>`;
    chat.scrollTop = chat.scrollHeight;
  } catch (e) {
    chat.innerHTML += `<div class="bot">Network error: ${escapeHtml(String(e))}</div>`;
    chat.scrollTop = chat.scrollHeight;
  } finally {
    btn.disabled = false;
    input.focus();
  }
}

// Enter-to-send
document.addEventListener("DOMContentLoaded", () => {
  const input = document.getElementById("input");
  if (input) {
    input.addEventListener("keydown", (e) => {
      if (e.key === "Enter") send();
    });
  }
});
