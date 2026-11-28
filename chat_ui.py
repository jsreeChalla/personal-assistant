"""A small chat page for the live demo. Not part of the scored service.

  python3 server.py                                   # the memory service on :8000
  python3 chat_ui.py                                  # then open http://localhost:8080

For jobs ("Do"), also run the mock world. Messages typed here are stamped with the real
time, so give the world today's date:
  python3 -m world.server --port 8800 --persona data/dev/persona_a --date $(date +%F) \
      --clock $(date +%FT%T)+05:30
If the memory service runs in Docker, start this page with
WORLD_URL=http://host.docker.internal:8800 so the container can reach the world.

It only forwards to the service's HTTP endpoints. The user picks Tell, Ask or Do, so the
page makes no model call of its own.
"""
import json
import os
import urllib.request
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MEMORY_URL = os.environ.get("MEMORY_URL", "http://localhost:8000").rstrip("/")
WORLD_URL = os.environ.get("WORLD_URL", "http://localhost:8800").rstrip("/")
IST = timezone(timedelta(hours=5, minutes=30))

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Personal assistant</title>
<style>
:root { color-scheme: light dark; }
body { font: 16px/1.45 system-ui, sans-serif; margin: 0; height: 100vh; display: flex;
       flex-direction: column; max-width: 760px; margin-inline: auto; }
header { padding: 12px 16px; display: flex; justify-content: space-between; align-items: center; }
#log { flex: 1; overflow-y: auto; padding: 0 16px; display: flex; flex-direction: column; gap: 10px; }
.msg { padding: 10px 14px; border-radius: 14px; max-width: 85%; white-space: pre-wrap; }
.user { align-self: flex-end; background: #2563eb; color: #fff; }
.bot { align-self: flex-start; background: #8883; }
details { font-size: 13px; opacity: .75; margin-top: 6px; }
form { display: flex; gap: 8px; padding: 12px 16px; }
input { flex: 1; padding: 10px; font: inherit; }
select, button { padding: 10px; font: inherit; }
</style></head><body>
<header><strong>Personal assistant</strong><button id="reset" type="button">Clear memory</button></header>
<div id="log" aria-live="polite"></div>
<form id="form">
  <select id="mode" aria-label="Kind of message">
    <option value="tell">Tell</option><option value="ask">Ask</option><option value="do">Do</option>
  </select>
  <input id="text" placeholder="Tell it something, ask, or give it a job" autocomplete="off" required>
  <button id="send">Send</button>
</form>
<script>
const log = document.getElementById('log'), text = document.getElementById('text');
const send = document.getElementById('send'), mode = document.getElementById('mode');
function add(kind, body, notes) {
  const box = document.createElement('div');
  box.className = 'msg ' + kind;
  box.textContent = body;
  if (notes && notes.length) {
    const more = document.createElement('details');
    const head = document.createElement('summary');
    head.textContent = 'Sources and steps (' + notes.length + ')';
    more.append(head);
    for (const note of notes) { const line = document.createElement('div'); line.textContent = note; more.append(line); }
    box.append(more);
  }
  log.append(box); log.scrollTop = log.scrollHeight;
  return box;
}
async function call(path, body) {
  const r = await fetch(path, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)});
  return r.json();
}
document.getElementById('form').onsubmit = async (e) => {
  e.preventDefault();
  const value = text.value.trim(); if (!value) return;
  add('user', value); text.value = ''; send.disabled = true;
  const wait = add('bot', '…');
  try {
    const out = await call('/chat', {mode: mode.value, text: value});
    wait.remove(); add('bot', out.reply, out.notes);
  } catch (err) { wait.textContent = 'Could not reach the assistant.'; }
  send.disabled = false; text.focus();
};
document.getElementById('reset').onclick = async () => {
  if (!confirm('Clear everything the assistant remembers?')) return;
  await call('/chat', {mode: 'reset'}); log.replaceChildren();
};
</script></body></html>"""

count = 0


def service(path: str, body: dict) -> dict:
    req = urllib.request.Request(MEMORY_URL + path, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=100) as r:
        return json.loads(r.read())


def chat(mode: str, text: str) -> dict:
    global count
    if mode == "reset":
        service("/reset", {})
        return {"reply": "Memory cleared.", "notes": []}
    if mode == "ask":
        out = service("/answer", {"question": text})
        return {"reply": out["answer"] or "I don't know",
                "notes": [f"{e['message_id']}: {e['text']}" for e in out["evidence"]]}
    if mode == "do":
        out = service("/act", {"request": text, "mcp_url": f"{WORLD_URL}/mcp",
                               "tools_url": f"{WORLD_URL}/tools"})
        return {"reply": out["reply"],
                "notes": [json.dumps(step, ensure_ascii=False) for step in out["trace"]]}
    count += 1
    now = datetime.now(IST).replace(microsecond=0)
    service("/message", {"message": {
        "id": f"ui-{now:%H%M%S}-{count}", "ts": now.isoformat(), "type": "chat",
        "turns": [{"role": "user", "content": text}]}})
    if len(text) > 200 or "paste" in text.lower() or "forward" in text.lower():
        out = service("/answer", {"question": "Show the pasted text summary"})
        if out["answer"].startswith(("Pasted text:", "The pasted text")):
            return {"reply": out["answer"], "notes": []}
    return {"reply": "Noted.", "notes": []}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _send(self, code: int, body: bytes, kind: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            return self._send(200, PAGE.encode(), "text/html")
        self._send(404, b"not found", "text/plain")

    def do_POST(self):
        # JSON only, so another web page cannot post here with a plain form.
        if self.path != "/chat" or self.headers.get("Content-Type") != "application/json":
            return self._send(404, b"not found", "text/plain")
        try:
            req = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)))
            out = chat(req.get("mode", "tell"), str(req.get("text", "")))
        except Exception as error:
            out = {"reply": "Something went wrong. Is the memory service running?",
                   "notes": [f"{type(error).__name__}: {error}"]}
        self._send(200, json.dumps(out, ensure_ascii=False).encode(), "application/json")


if __name__ == "__main__":
    port = int(os.environ.get("UI_PORT", "8080"))
    print(f"Chat page on http://localhost:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
