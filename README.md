# personal-assistant

Long-term memory for a personal assistant, and the agent that acts on it. Built on the Tipstat
Memory Hack 2026 participant kit. The problem is in [PROBLEM.md](PROBLEM.md), the API in
[SPEC.md](SPEC.md), the rules in [RULES.md](RULES.md) and the design in [MEMORY.md](MEMORY.md).

## What it does

All of it is in [memory.py](memory.py).

- **Stores** a map of topics (health, work, people, personal, appointments), plus deadlines in
  `events`, standing instructions, and a priority and a non-priority queue. Each stored entry keeps
  its source message and `createdAt` / `updatedAt`.
- **Chats** are split by one model call; code resolves dates, reads forget and cancel requests, and
  reads 1 / 2 replies.
- **App events** (calendar, tickets, docs, deadline messages) are sorted by code.
- **Answers** come only from stored entries, with evidence; otherwise it says it does not know.
- **Jobs** run as a tool loop against the mock world, guided by memory and the agent rules.

### Known limits

- Most Slack and email messages are set aside unsorted, because topic and noise rules are not
  settled. Deadlines, casual invites in direct messages and ticket mentions are the exceptions.
- Pasted text is summarised into numbered items; only chosen ones are stored. The summary is shown
  when you ask about the pasted text. Spotting a paste relies on the model.
- RSVPs, reminders and new people from app events are not stored (a person's job title is read).
- Several design points are still marked `OPEN` in [MEMORY.md](MEMORY.md) and in the code.
- Memory is held in process memory and starts empty on each run.

## Run it

```bash
cp .env.example .env            # once; paste your key after OPENAI_API_KEY=
docker compose up --build       # serves on port 8000
```

Without Docker (Python 3.10+):

```bash
python3 server.py               # terminal 1: serves memory.py on :8000
python3 -m harness.run --system http://localhost:8000 --data data/dev/persona_a \
    --world auto --judge offline --out runs/try1      # terminal 2
```

On macOS, if model calls fail with `CERTIFICATE_VERIFY_FAILED`, start the server with
`SSL_CERT_FILE=/etc/ssl/cert.pem`.

Results are in `runs/try1/summary.md`. `--judge offline` is a rough keyword judge. To enforce the
token budgets, run `python3 -m harness.proxy` and add `--proxy` (see the top of
[harness/proxy.py](harness/proxy.py)).

Chat page for demos : with `server.py` running, start
`python3 chat_ui.py` and open http://localhost:8080. Choose **Tell**, **Ask** or **Do**; **Do** also
needs the mock world (the command is at the top of [chat_ui.py](chat_ui.py)).

Check a submission:

```bash
python3 scripts/smoke_test.py                                   # no key needed
python3 scripts/check_submission.py . --live http://localhost:8000
```

## Layout

| Path | What |
|---|---|
| `memory.py` | The memory system and agent |
| `server.py` | HTTP wrapper around `memory.py` |
| `chat_ui.py` | Chat page for the live demo |
| `data/dev/persona_a/` | Practice persona: message stream, questions, actions, world state |
| `world/` | Mock world (MCP and HTTP), from the kit |
| `harness/` | Evaluation harness, judge and LLM gateway, from the kit |
| `scripts/` | Smoke test and submission checker, from the kit |
| `requirements.txt`, `apt-packages.txt` | Dependencies (none needed) |
| `prompt_history/` | Coding-assistant sessions |

`Dockerfile`, `docker-compose.yml`, `AGENTS.md` and `CLAUDE.md` come from the organizers and must
not be edited.

## Libraries, APIs and models

- Libraries: Python standard library only. No databases, embedding models or agent frameworks.
- APIs: an OpenAI-compatible Chat Completions endpoint set by `OPENAI_BASE_URL` /
  `OPENAI_API_KEY`, and the mock world's HTTP tools during `/act`.
- Runtime model: `deepseek/deepseek-v4.1-flash`.
- Coding assistant: Claude Code with Claude Sonnet 5.5. The author also used Claude chat to
  critique the design.
