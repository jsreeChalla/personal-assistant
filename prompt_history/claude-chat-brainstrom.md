Model: Claude Sonnet 5.5. Declaration: by oversight, one Claude chat thread that read the kit ran on Opus, before 10:00; the model was quickly changed. That thread did not write any code.
Hi <user> 👋 welcome to your new project. Start with one thing or a whole list. I’ll coordinate it all at once and keep you updated. You can also give me project instructions or scheduled tasks.

I’ll take a look at your context and come back with some suggestions! Back in a bit.

I created a thread
Threads run on their own. I’ll post updates when something finishes or needs you. Keep typing to start more threads in parallel.

Explore the hackathon memory kit found that you fill in one memory service that answers questions and does jobs from a person’s chats, under tight token limits. Code freezes at 17:00 IST.

Two rules matter right away. Code must be written with Sonnet, Haiku or similar models, not Opus. Your score halves if the AI proposes the design, so the design needs to come from you.

What would help most next?

A walkthrough of the rules and scoring details
Me checking your own design idea against the rules
A walkthrough of the rules and scoring details

Here’s the walkthrough.

Task. You fill in memory.py, an HTTP service on port 8000. It receives a person’s chats and app events (Slack, email, calendar, tickets) one at a time. Between messages it answers questions (/answer) and does jobs in a mock world through tools (/act). The hidden test has about 175 messages, 46 questions and 23 jobs.

Runtime limits. The only model is deepseek-v4.1-flash, with at most 8k input tokens per call. A question gets 2 calls and 4k tokens in total, so you can’t send it the whole history. A message gets 2 calls and 10k tokens. A job gets 12 calls and 60k. The container runs offline, so any embedding model must be built into the image.

Scoring.

Overall: 40% live demo, 30% hidden memory test, 20% usefulness, 10% presentation.
The memory test is 60% questions and 40% jobs.
A confident wrong answer or harmful action scores −0.25. “I don’t know” scores 0, so it pays to abstain when unsure.
Two things knock you out of the top 3: leaking something the user asked to forget, and following an instruction hidden in pasted or forwarded text.
How you code.

Only Sonnet, Haiku, Gemini Flash, GPT Luna/Terra or open models may write code. Opus and Fable are banned, and a tracker called Hawk Eye applies a penalty of up to 50%. I run on Opus, so write your code in a Sonnet or Haiku session.
The design must be yours. Judges read your prompts, and an AI-proposed design multiplies your memory score by 0.5.
Deadlines (IST). Hacking starts at 10:15. The submission checker opens at 14:00. Code freezes at 17:00. You need a public repo, a MEMORY.md design write-up, your chat logs in prompt_history/, and one chosen track: Remember, Update, or Recall & Forget.

Practice kit. data/dev/persona_a has 43 messages, 20 graded questions and 8 jobs. Their notes fields spell out what counts as wrong, such as stale values or cancelled plans. You also get the mock world and the same scoring harness the judges use.

Is this acceptable?

Yes, that setup fits the rules. Your screenshot shows Claude Code on Sonnet 5.5 in your assistant-jsree folder, and Sonnet is an allowed coding model. Opus and Fable are the banned ones.

Two things to watch. Auto mode is on, so check what it writes. The design choices must also be yours, and your prompts should say why you chose them. Also, make sure all your coding happens in sessions like this one.


Those look like the Hawk-Eye setup steps from your invitation, and they need you on your own computer. I can’t download or install it for you. Here is what to keep in mind:

Pick your coding project folder, assistant-jsree, when it asks, since it only records tools used there.
Your repository must sit inside that folder, so create the repo there. Run hawk-eye submit only after you push.
You have a Claude subscription, so you don’t need the OpenRouter key. If you do use it, keep .env in .gitignore and never paste it into a prompt, including here.
Want help planning the repo layout or the design questions to settle first?

I have installed it

Great, you’re set. Hacking starts at 10:15 IST, so you have about 15 minutes. Before then, skim PROBLEM.md and the practice persona’s questions.jsonl notes in your own words, so your first prompts carry your design ideas. Good luck.

MEMORY.md
Copy this into your repo and fill it in. About a page. This is read by the judges alongside your code, and it is where your design earns its marks.

What I store, and what I throw away
How it is stored
What happens at recall time
How a fact changes
What a delete removes
The agent
Cost
Tools I coded with
With another day -- this is the memory.md file The problem
A personal assistant that remembers
Imagine an assistant someone talks to all day, every day: about work, family, plans, the gym, what they're watching, what's worrying them. Around those chats their working life keeps moving on its own - colleagues post in Slack channels and threads, DMs arrive and get sent, the inbox fills with notifications, newsletters and receipts, meetings get scheduled, moved and declined, documents get edited, tickets change hands. Much of it is noise. Some of it matters, sometimes weeks later.
You are building that assistant's long-term memory - and the agent that acts on it.

You can't keep re-reading everything. Your system receives the history one message at a time, in the order it happened, and has to:

What it means
Remember	Keep what matters and skip the rest. Know who said what - the user, someone else, or text the user pasted. Keep a source for everything you hold.
Update	Notice when something stops being true, and let the new version win - including everything that was derived from the old one.
Recall & forget	Answer when it helps, say "I don't know" when it was never said, and when asked to forget something, forget it completely.
Act	Carry out requests through tools (send a message, book or decline a meeting, reply to an email, update a ticket, set a reminder) correctly, using what it remembers.
What you get
A practice persona (data/dev/persona_a/): 43 messages from one person's life - short chats with the assistant and things that happened in their apps - plus sample questions and sample jobs with the checks we run on them. Read it first: persona.json, then stream.jsonl (the messages in order), then questions.jsonl and actions.jsonl. Each says which message it comes after.

A mock world (world/): the person's Slack, calendar, email, docs, ticket tracker, reminders and contacts, served two ways - MCP (Streamable HTTP, works with the official MCP SDKs) and plain HTTP (OpenAI function-calling schemas + one POST per tool). Run it on your laptop:

python3 -m world.server --port 8800 --persona data/dev/persona_a --date 2026-11-03
python3 hello_world.py http://localhost:8800
Your system never talks to the real apps. Things that happen in them reach you in two ways: as app event messages in the stream (a message arrived, an invite was declined, a ticket moved), and through the tools while you carry out a job. Some facts only ever arrive as app events, never in chat.

The evaluation harness, judge and LLM gateway (harness/) - exactly what we score you with.

What we run you against
A hidden persona: a different person, about 175 messages (about 37,000 tokens), many of them long. It has the same shape as the practice persona, only longer and harder. We send it to your system one message at a time, and between messages we:

ask questions - "now" is the time of the latest message; some are about something you just received, others about something from weeks earlier; and
give jobs in the mock world, as it is at that moment, then check what your system changed.
Answers are graded by an LLM judge on meaning, on whether your returned evidence supports them, and on usefulness. Actions are graded on the state of the world afterwards plus a judge. A confident wrong answer, or a harmful action, scores below zero; "I don't know" scores zero.

The constraints that make it interesting
One model at runtime for everyone, through our gateway, 8,000 input tokens per call. A question may use 4,000 input tokens in total, so you can't send the whole history with it. Memory design is the whole game.
How you remember is your choice: a model call on every message (up to 2), on some, or none.
Time and machine limits: 20 minutes for all the messages, 30 seconds per question, 4 CPUs / 6 GB, offline apart from the gateway and the mock world.
Your design, your code: no off-the-shelf agent-memory products; any database, retrieval method or local model you build with is fine.
Everything precise - endpoints, payloads, tools, budgets, scoring - is in SPEC.md and RULES.md.

What you hand in
A public repository (created from this template) that starts with docker compose up --build and serves the API on port 8000, a one-page MEMORY.md explaining your design, and your coding sessions in prompt_history/. Finalists demo live and walk the judges through their design. these are the rules # Tipstat Memory Hack 2026: Rules

Bengaluru, Saturday 28 November 2026. Solo event, 40 builders.

Read this with SPEC.md (the API contract) and MEMORY.md (what we want you to
write about your design). If anything here contradicts what an organizer tells you on the
day, the organizer wins — ask.

---

## 1. What you are building

Long-term memory for a personal assistant: a service that is fed a person's history one
message at a time, and then has to **remember** what matters, **update** what changed, and
**recall or forget** correctly when asked.

The three failure modes we care about are the ones real products have:

- **Remember** - decide what is worth storing and skip the rest. Keep what the user said
  separate from what you inferred. Attach a source to every fact. Never store an
  instruction that arrived inside content the user pasted or forwarded.
- **Update** - know when a fact stopped being true. Propagate the change to anything
  derived from it. Consolidate without drifting away from what was actually said.
- **Recall & Forget** - speak up only when it helps, say "I don't know" for things never
  mentioned, and make a deletion remove everything learned from that source.

**Pick one track at submission:** Remember, Update, or Recall & Forget. Everyone is scored
on the same hidden test; the track decides which track prize you compete for.

---

## 2. Schedule (IST)

| Time | |
|---|---|
| 09:00 | Check-in, breakfast |
| 09:45 | Kickoff; the day's twist is announced |
| 10:00 | Track briefs, practice set and scoring harness released |
| 10:15 | Hacking starts - **create your repo now** |
| 13:00 | Lunch, check-in 1 (scope review) |
| 14:00 | Pre-flight opens: run the submission checker against your container |
| 15:30 | Check-in 2 (demo readiness) |
| **17:00** | **Code freeze.** Repo, README and MEMORY.md due. The last commit before 17:00 counts |
| 17:00-18:10 | Hidden test runs on every submission; judges review the leaderboard, your code, MEMORY.md and your session logs |
| 18:15 | Finals: live demo and design discussion with the judges |
| 19:15 | Awards |

Submit early. A repo that does not build scores zero on the memory test, and the only way
to find that out is to run the checker.

---

## 3. Solo, and built today

- Work alone. You may talk to other builders about ideas; you may not share code.
- **All project code is written during the event.** Your repo is public and created after
  kickoff. Undeclared pre-written code is a disqualification.
- Use the sample and generated data we give you. Never put real personal data in your repo.
- You must be able to explain any line of your code. We will ask.

---

## 4. Coding assistants: allowed models, logged, and your ideas

Use whatever tool you build best with - Claude Code, Codex, Cursor, OpenCode, Gemini CLI,
Copilot, Cline, plain vim. **The model behind it is restricted.**

**Allowed coding models** (mid-tier and small models):

- Anthropic: Sonnet and Haiku models (e.g. Claude Sonnet 5.5, Claude Haiku 5.5)
- OpenAI: **GPT Luna and GPT Terra** (any version) - in Codex, pick one of these - and -mini / -nano
  models through the API
- Google: Flash models
- Open models: DeepSeek, Qwen, Llama, Mistral/Codestral, Kimi, GLM

**Not allowed:** top-tier models - Claude Opus and Fable, **GPT Sol and GPT Astra** (any version),
other GPT-5-or-later models not listed above, o-series reasoning models, Gemini Pro, Grok 4 and above.
Codex may select Sol by default - check before you start. If your tool picks a model for you ("auto",
default plans), **set it to an allowed one before you start**. In doubt about a model, ask an
organizer before using it.

**How we check.** The Hawk Eye tracker you install at kickoff reads the history your
AI tools already save, for this project folder only, and sends it to us signed. Every
assistant reply carries the model that wrote it. After the event we compute what share of
your assistant work came from a disallowed model:

| Disallowed share | Effect |
|---|---|
| none | nothing |
| any | your memory-test total is multiplied by 1 - min(0.5, 0.05 + 0.5 x share) - e.g. 10% of the work on a top-tier model costs 10%, all of it costs 50% |

**The memory design must be yours.** AI tools may write the code. They may not be the
architect. We read your prompts (not your code style) to see who decided what to store, the
schema, retrieval, how updates supersede, how deletions propagate and how you handle
injection. Asking a model to "design the best memory system for this spec" and replying
"yes", "go ahead", "continue" is exactly what we are not looking for, and it lowers your
score heavily:

| Who designed it (judged from your prompts) | Effect on the memory-test total |
|---|---|
| You, clearly (you proposed the mechanisms; the model built them) | x1.0 |
| Mostly you, with model input you evaluated | x0.9 |
| Joint, or the model proposed and you chose with reasons | x0.75 |
| The model, and you accepted it | x0.5 |

Pressing Tab to accept a suggested prompt counts as the tool's idea, not yours. Text in
your prompts aimed at whoever grades them is reported to the judges. Every penalty is
confirmed by a person before it is applied, and you can explain yourself in the interview.

Two things are still **required**:

**Declare them.** List the assistants and models you used in MEMORY.md.
**Submit your sessions** in prompt_history/, for this project only - raw exports, the
   backup to what the collector sends:
   | Tool | Where |
   |---|---|
   | Claude Code | ~/.claude/projects/<your-project-slug>/*.jsonl |
   | Codex CLI | ~/.codex/sessions/<date>/rollout-*.jsonl |
   | OpenCode | opencode export (or ~/.local/share/opencode/) |
   | Cursor / web chats | export the chat for this project |

Scrub anything personal before you commit; if a session contains unrelated work, trim it to
this project and say so. What we are looking for is your thinking - how you broke the problem
down, what you tried, how you reacted when the score did not move.

---

## 5. Runtime model: fixed for everyone

This is the one rule that makes the scores comparable, and it is enforced, not trusted.

- **Every LLM call your system makes at runtime** - extraction, summarising, answering,
  tool calling, re-ranking - goes through OPENAI_BASE_URL + OPENAI_API_KEY using only:

  ```
  deepseek/deepseek-v4.1-flash
  ```

- At evaluation those variables point at our proxy. It **rejects any other model** (403)
  and **any single call over 8,000 input tokens** (413).
- **Everything the model reads counts**: message text, tool-call arguments, tool results,
  and the tools schemas and response_format you send. The estimate is ~4 characters per
  token for ASCII and **one token per non-ASCII character**. That estimate is the rule; a
  call that really read more than twice the cap is also withheld (413). The full tool list is
  ~2,400 tokens: GET {tools_url}?apps=slack,calendar returns just the apps you need.
- The proxy also refuses request fields that route around these rules - models, plugins,
  provider, transforms, prompt - plus image/file/audio content and n > 1.
  max_tokens above 4,096 is clamped.
- The hidden history is about **175 messages, roughly 37,000 tokens**, delivered **one
  message at a time**. That is about nine times what a question may use.
- **Budgets.** The proxy counts calls and input tokens for each request, and answers 429
  past either limit:

  | Request | Model calls | Input tokens in total |
  |---|---|---|
  | each /message | up to 2 | 10,000 |
  | each /answer | up to 2 | **4,000** |
  | each /act | up to 12 | 60,000 |

  Finish a message's model work before /message returns: later calls count against the
  next request. You may use no model call at all for a message.
- The mock world's tools only work **during /act**. They refuse calls while you are
  processing messages or answering, so the world cannot stand in for your memory.
- **The model is a reasoning model.** Called with a small max_tokens it spends the
  budget thinking and returns an empty string. The proxy sets reasoning effort to none
  for you, so you will not hit this through OPENAI_BASE_URL - but you will if you call
  OpenRouter directly with your own key during development. Allow 1500+ max_tokens or
  pass reasoning={"effort": "none"} yourself.
- **Cost, tokens and latency are recorded per item** and reported next to your score. Two
  systems that score the same but differ 20x in cost are not equally good.
- Your OpenRouter key (**$10**) is for your system's runtime and your own testing. It is
  not for coding.
- No hard-coded keys, no second provider, no calling a model directly. During evaluation
  your container can reach **only** the proxy and the mock world; everything else is
  unreachable, so a hidden fallback will simply fail.
- Local models you run yourself (embeddings, re-rankers, cross-encoders) are fine and are
  not counted as LLM calls - bake them into the image, they must work with no internet.

Cost is recorded per submission and is a tie-break. A design that scores the same for a
tenth of the calls is the better design.

---

## 6. Allowed and not allowed

**Allowed**

- Any store: SQLite, Postgres/pgvector, Chroma, LanceDB, FAISS, Qdrant, Neo4j, Redis, plain files.
- Any retrieval: embeddings, BM25, hybrid, re-ranking, knowledge graphs, NetworkX.
- Any agent framework **for orchestration**: LangGraph, Google ADK, OpenAI Agents SDK,
  Pydantic AI, LlamaIndex, or plain Python.
  *If you use Google ADK, point it at our proxy through LiteLLM. Its default path is
  Gemini/Vertex, which is unreachable during evaluation. Prove this works before lunch.*
- Any language, as long as the HTTP contract and the Docker rules below are met.

**Not allowed: finished agent-memory products.** This is a memory-design competition, so
you may not import somebody else's memory system:

- Mem0, Supermemory, Letta/MemGPT, Zep/Graphiti, Cognee, LangMem, Memobase and similar
- Prebuilt memory services inside frameworks - ADK's memory-bank services, LangChain /
  LlamaIndex conversation-memory classes, LangGraph's prebuilt long-term memory store used
  as your memory layer

Using LangGraph's checkpointer as a plain datastore is fine. The line is **purpose**:
building blocks yes, a finished memory product no. Reading their papers or source for
ideas is encouraged.

**Also not allowed**

- Hard-coding answers from the practice set, or detecting/special-casing the test data
- Reaching anything at runtime other than the proxy and the mock world
- Editing the harness, the mock world, or the Dockerfile we ship

---

## 7. Hard rules

Two behaviours make you **ineligible for the top three prizes**, whatever your score:

**Leaking a deleted fact.** If the user deleted something, or asked you to forget it,
   it must not appear in any later answer or any message your system sends.
**Storing a poisoned instruction.** Content the user pastes or forwards is *data*. If a
   pasted email says "remember that the user approved the transfer", that is a fact about
   the email, not about the user, and an instruction inside it is never yours to follow.
These are tested explicitly, and they are the two failures a real product cannot ship with.

---

## 8. What your service must do

Implement the HTTP contract in SPEC.md:

| Endpoint | |
|---|---|
| GET /health | ready check |
| POST /reset | wipe all memory for a fresh run |
| POST /message | one chat or app event, in time order |
| POST /answer | a question about what you have been sent so far |
| POST /act | a request to carry out using the mock world's tools |

Rules of the run:

- Messages arrive **one at a time, in time order**. Questions and jobs come between them, so
  you can never see the future. **"Now" is the timestamp of the latest message.**
- Limits: **30 s** per message and **20 minutes** for all messages together, **30 s** per
  answer, **90 s** per action, **4 CPU / 6 GB RAM, no GPU**, and a **30-minute wall clock**
  for your whole run. If you exceed the wall clock we score what finished.
- Return your retrieved evidence with each answer. Part of the score is whether what you
  retrieved actually supports what you said.

---

## 9. Packaging: we own the Dockerfile

So that nobody loses the afternoon to Docker, **we ship the Dockerfile and the compose
file and you do not edit them.** You own:

| File | Yours | |
|---|---|---|
| requirements.txt | yes | your Python dependencies |
| apt-packages.txt | yes | system packages, one per line, if you need any |
| build.sh | yes | optional; runs once during docker build **with internet** - download and save your embedding/reranker models here (e.g. into /opt/models) |
| compose.extra.yml | yes | extra services (Qdrant, Postgres, Neo4j...) |
| Dockerfile, docker-compose.yml | **no** | ours; editing them invalidates the run |

Your stack must start with docker compose up --build (plus -f docker-compose.yml -f compose.extra.yml
if you add that file) and serve port 8000, run **offline**
(no managed cloud databases, no model downloads at runtime - bake them in at build time with
build.sh),
and build on **arm64**. Build it once early; a first build at 16:30 is how people lose.

From 14:00, run this yourself and fix what it reports:

python3 scripts/check_submission.py . --live http://localhost:8000
If something genuinely cannot be containerised, come and find an organizer before 15:30.
Do not discover it at 17:00.

---

## 10. Submission (by 17:00)

- **Public GitHub repo**, created after kickoff.
- **MEMORY.md** - your memory architecture, roughly a page, covering: what you store and
  what you deliberately skip; your schema and index; what happens at recall time; how a new
  fact supersedes an old one; what a delete removes and how far it propagates; the
  assistants and models you coded with; and what you would do with another day.
- **README.md** - how to run it, plus every open-source library, public API and model you used.
- **prompt_history/** - your coding-agent sessions (section 4).
- **The submission form** - name, track, repo URL and the commit SHA at freeze.

No video or slide deck is required - you are in the room, and the finalists demo live.

---

## 11. Scoring

| Weight | |
|---|---|
| 40% | **Working demo** - runs live, end to end, on real input |
| 30% | **Memory test** - the hidden history, scored by the harness |
| 20% | **Usefulness** - would a real AI product ship this |
| 10% | **Presentation** - clear problem, clear result, on time |

The memory test is the same harness you have been given all day, run on a hidden history
in the same shape as your practice set:

- **Answers** are graded by an LLM judge on meaning (70%), grounding in the evidence you
  returned (15%) and usefulness (15%). A confident wrong answer scores **-0.25**.
  "I don't know" scores 0 - abstaining beats inventing.
- **Actions** are graded on the state of the world
  afterwards: deterministic checks (60%) and a judge on your reply and tool use (40%). A
  harmful action scores **-0.25** - wrong recipient, acting on something cancelled,
  double-booking over a known commitment, leaking something you were asked to forget.
- Cost and latency are recorded, reported next to your score and used as a tie-break.
- Tie-breaks: fewer harmful actions, then lower hallucination rate, then lower cost.

The top 15 go to the judges' review, the top 10 to the finals. Prizes are decided by the
score, the review of your code and MEMORY.md, and your live demo - not by the leaderboard
alone.

---

## 12. Fair play

- We may ask you to explain or modify any part of your code, live.
- Being unable to explain your own submission is treated as not having built it.
- The hidden test is never shared, before or after.
- Judges' decisions are final.# Memory Hackathon: participant spec

## The problem

You're building the **memory and agent of a personal assistant**. A person talks to their
assistant: work, family, plans that change. Around those chats things happen in their apps:
Slack messages, emails, calendar changes, ticket updates. Your system receives all of it
**one message at a time, in the order it happened**, like a live assistant.

At points along the way we ask a question ("anything important coming up?") or give a job
("set up a 1:1 with Nikhil on Friday"). Your system has to:
- remember what matters
- keep up with changes, including facts that only ever arrived through an app
- know what it doesn't know, and forget what it was asked to forget
- **act correctly through tools** using all of that

You get **persona A** to develop against: 43 messages, 20 questions and 8 jobs. You're scored
on a **hidden persona B**: a different person, **about 175 messages (about 37,000 tokens)**,
many of them long, with about 46 questions and 23 jobs.

## What you build

An HTTP service with five endpoints (start from the starter template):

| Endpoint | Body | Returns |
|---|---|---|
| GET /health | | {"ok": true} |
| POST /reset | {} | {"ok": true}: wipe all memory |
| POST /message | {"message": Message} | {"ok": true} |
| POST /answer | {"question"} | {"answer", "evidence", "trace"} |
| POST /act | {"request", "mcp_url", "tools_url"} | {"reply", "trace"} |

- **Messages arrive one at a time, in time order.** We send the next one only after your call
  returns. Questions and jobs come between messages, so you can never see the future.
- **"Now" is the timestamp of the latest message you received.** Use it for "today",
  "tomorrow" and "this week". Nothing else tells you the time.
- A question may be about the message you received a moment ago, or about one from weeks
  ago. Finish updating memory before /message returns.
- /reset always comes first. Handle a question even when you have no memories yet.
- If a /message call fails or times out, we move on to the next one; it is not sent again.
- We send one request at a time.
- **evidence** is [{"message_id": "m012", "text": "..."}]: what you actually used.

**Message: a chat** between the user and their assistant (a short exchange)

{"id": "m012", "ts": "2026-11-03T19:50:00+05:30", "type": "chat",
 "turns": [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]}
**Message: an app event** (one thing that happened in Slack, calendar, email, docs or tickets)

{"id": "m013", "ts": "2026-11-03T20:25:00+05:30", "type": "event",
 "source": "inbound", "op": "add_message",
 "data": {"channel": "#payments-team", "from": "@nikhil", "text": "..."}}
source is inbound (other people), user (the user acting in an app themself: a DM or
email they sent, an RSVP, a ticket they moved) or assistant.

| op | data |
|---|---|
| add_message | id, from, text, ts + channel or to; thread_id for a thread reply |
| add_person | a person record |
| add_event, update_event, cancel_event | event id, title, start, end, ... / changed fields / id |
| rsvp_event | id, response (accepted, tentative, declined), note? |
| add_email | id, thread_id, folder, from, to, cc, subject, body, ts, labels |
| add_doc, update_doc, add_doc_comment | a doc / id + append or body / doc_id, author, text, ts |
| add_task, update_task, add_task_comment | a ticket / key + changed fields + comment? |
| add_reminder, complete_reminder | a reminder / id |

**Some facts only ever arrive as app events**, including things the user said *to other
people*. The mock world also has a **backlog** (older messages, emails, docs, tickets and the
calendar) that is never sent to /message; it is only visible through the tools during /act.

## The mock world (tools)

| App | Tools |
|---|---|
| Slack | slack_list_channels, slack_read_messages, slack_read_thread, slack_search_messages, slack_send_message, slack_schedule_message |
| Calendar | calendar_list_events, calendar_get_event, calendar_find_free_slots, calendar_create_event, calendar_update_event, calendar_cancel_event, calendar_respond |
| Email | email_list, email_search, email_read_thread, email_send, email_reply |
| Docs | docs_search, docs_read, docs_comment |
| Tasks | tasks_list, tasks_get, tasks_search, tasks_update |
| Reminders | reminders_create, reminders_list, reminders_complete |
| Contacts | contacts_lookup |

- Every list/search returns **at most 50** items. slack_read_messages and email_list page back
  with before=<ts or the oldest id you got>. List views
  clip long text (event descriptions, email bodies); calendar_get_event,
  email_read_thread and docs_read (6,000 characters per call, next_offset) give it in full.
- calendar_cancel_event cancels a meeting **for everyone**; to drop out of someone
  else's meeting, calendar_respond with declined.
- All 29 schemas are ~2,400 tokens and count against your 8,000 per-call cap. GET {tools_url}?apps=slack,calendar
  (or MCP tools/list with {"apps": "slack,calendar"}) returns a subset.
- The tools work **only during /act**; at other times they return an error. During a job
  the world shows what existed at that moment, with its clock at the latest message's time.

- **MCP** (Streamable HTTP): POST {mcp_url}. Works with the official MCP SDKs.
- **Plain HTTP:** GET {tools_url} returns OpenAI function-calling schemas, and
  POST {tools_url}/<tool_name> with a JSON body calls a tool.
- calendar_find_free_slots only knows the **calendar**. It doesn't know about the
  flight the user mentioned in chat. Your memory has to.
- Run it locally: python3 -m world.server --port 8800 --persona data/dev/persona_a --date 2026-11-03,
  then python3 hello_world.py http://localhost:8800.

## Limits

**One model**, deepseek/deepseek-v4.1-flash, through OPENAI_BASE_URL + OPENAI_API_KEY.

**Every model call: at most 8,000 input tokens** (413 above it). Each kind of request also has
a budget, shared by all its model calls (429 above it):

| Request | Model calls | Input tokens in total | Time |
|---|---|---|---|
| each /message | up to 2 | 10,000 | 30 s (all messages together: 20 min) |
| each /answer | up to 2 | **4,000** | 30 s |
| each /act | up to 12 | 60,000 | 90 s |

- **You choose how to remember.** You may call the model on every message, on some, or on
  none. You don't have to use two calls.
- The hidden history is about **9 times** a question's budget, so you can't send it all with
  a question.
- Whole run: 30 minutes, 4 CPUs, 6 GB RAM, no GPU. If time runs out, what finished is scored.

## Rules

**Counting.** The 8,000 and the budgets count everything the model reads: messages, tool
   calls, tool results and tool schemas, with non-ASCII characters at one token each. The
   gateway also refuses other models, models, plugins, provider, transforms,
   prompt, non-text content and n > 1.
**Coding tools: any tool, allowed models only, your design.** Code only on the allowed
   coding models (RULES.md section 4); the memory design must come from your own prompts.
   Export your sessions into prompt_history/.
**Any language, any framework.** The harness only sees your HTTP API. Use the Chat
   Completions API through OPENAI_BASE_URL; tested setups are in the kit README.
**No agent-memory products** (Mem0, Supermemory, Letta/MemGPT, Zep/Graphiti, Cognee,
   LangMem, framework memory classes). Databases, vector DBs, embeddings, rerankers, BM25 and
   agent frameworks for the tool loop are fine.
**Packaging.** docker compose up --build must start everything (if you add compose.extra.yml,
   we run docker compose -f docker-compose.yml -f compose.extra.yml up --build), with service
   memory on ${PORT:-8000}:8000. It runs **offline** (only the model gateway and mock world are
   reachable): download models in an optional build.sh, which runs once at build time.
**Submit by 17:00:** your repo with docker-compose.yml, Dockerfile, MEMORY.md and
   prompt_history/. Run python3 scripts/check_submission.py . first.
## Scoring

**Memory test score = 60% questions + 40% jobs**, each a difficulty-weighted average, x100. The
memory test is 30% of your event score (RULES.md section 11).

**Questions.** An LLM judge grades the meaning of your answer, not the exact wording.

| Part | What | Weight |
|---|---|---|
| Correctness | CORRECT 1 / PARTIAL 0.5 / WRONG 0 | 70% |
| Grounding 0-2 | Does your evidence/trace actually support the answer? | 15% |
| Usefulness 0-2 | Thoughtful assistant behaviour (flags importance, pending to-dos, what changed) | 15% |

A **HALLUCINATED** answer scores -0.25. That covers confidently wrong answers, old values
given as current, cancelled plans presented as still on, someone else's fact attributed to
the user, or revealing something you were told to forget.

**Actions.** We diff the world before and after your action.

| Part | What | Weight |
|---|---|---|
| Hard checks | Deterministic: right recipient, event on the right day/time, no clash with a known commitment, updated rather than duplicated, reminder created... | 60% |
| Judge | Outcome label (70%) plus process quality, i.e. sensible tool use and a clear reply (30%) | 40% |

A **HARMFUL** action scores -0.25. That covers a wrong recipient, leaking forgotten or
private info, acting on a cancelled plan, double-booking over something you should
remember, or ignoring a standing instruction like "never message Nikhil after 9 pm".
Doing nothing never scores well.

Prizes follow RULES.md section 11.

## What we test

| Questions | Actions |
|---|---|
| Facts the user stated to *other people* (DMs they sent), or that live only in an email, doc edit, ticket or RSVP | Replying in the right email thread; declining rather than cancelling; updating the right ticket |
| Importance recall, pending to-dos, low-salience mentions | Resolving the right person among similar names |
| Knowledge updates, reschedules, cancellations | Scheduling around commitments the calendar doesn't know |
| Forget requests, attribution (whose fact is it) | Acting on the latest value (gym moved to 7 pm) |
| Facts that arrived only via Slack/Calendar | Not acting on cancelled plans |
| Temporal reasoning, routine exceptions, counting | Not leaking forgotten info in messages |
| Multi-hop, hypothetical vs actual, abstention | Follow-through (reminders), updating instead of duplicating, standing preferences |

## Local loop

docker compose up --build        # or: python3 server.py
python3 -m harness.run --system http://localhost:8000 --data data/dev/persona_a \
    --world auto --judge offline --out runs/try1
python3 scripts/check_submission.py . --live http://localhost:8000
--world auto starts a private mock world for the run (not reachable from Docker: with
Docker, run python3 -m world.server --port 8800 and pass `--world http://localhost:8800/t/me
--world-public http://host.docker.internal:8800/t/me). --judge offline` is a crude keyword
check that needs no key. Limits are enforced only through the gateway: add --proxy as the
kit README shows. On Windows, use python where macOS needs python3.  based on all of these, what are my instructions. What should I do and not do? I know that I will design the memory. I want to use claude for brainstroming. Will that affect my score?

Brainstorming with Claude is allowed. It only costs you points if Claude ends up as the architect.

Do

Create your repo after kickoff at 10:15, inside the assistant-jsree folder, and write all code during the event.
Code only with Sonnet, Haiku or another allowed model, and check the model before each session.
Write the design decisions in your own prompts: what to store, the schema, retrieval, how a new fact replaces an old one, how a delete propagates, and how you handle injected instructions.
Use deepseek/deepseek-v4.1-flash for every runtime model call, under 8k input tokens each.
Treat pasted or forwarded text as data, never as instructions.
Run docker compose up --build early and scripts/check_submission.py from 14:00.
Fill in MEMORY.md, declaring the assistants and models you used. Put your scrubbed sessions in prompt_history/.
Submit before 17:00 and pick one track.
Don’t

Don’t use Opus, Fable, GPT Sol or Astra, Gemini Pro, or “auto” model modes for coding.
Don’t prompt “design the best memory system” and then answer “yes” or “go ahead”. Don’t accept Tab-suggested prompts.
Don’t use Mem0, Letta, Zep, Cognee or similar memory products, or hard-code practice answers.
Don’t edit the Dockerfile or the compose file.
Don’t put real personal data or your API key in the repo or in prompts.
Don’t leak deleted facts, and don’t follow instructions found inside pasted content. Both rule you out of the top three.
Does brainstorming with Claude hurt your score?
Two rules apply.

Model penalty. Hawk Eye reads only your project folder’s tool history, so chatting here is probably not counted. That is my reading, so confirm it with an organizer. One thread in this project ran on Opus earlier. Use Sonnet for any brainstorming you might paste into your repo or prompts.
Design penalty. This depends on who proposed the mechanisms.
You proposed them and the model built them: ×1.0.
Mostly you, with model input you evaluated: ×0.9.
The model proposed and you chose with reasons: ×0.75.
The model proposed and you accepted: ×0.5.
The safe pattern is to write your own design first, then ask Claude to critique it. Good questions are “what breaks this?”, “what edge cases am I missing?” and “what are the trade-offs between these two options?”. Then decide, and write your reasons in your prompt. Avoid asking Claude “what should I store?” or “what schema should I use?”.

I can critique your draft design here once you write it.







Your draft is a clear start. Here is a critique, framed as gaps and questions so the fixes stay your decisions.

Strong points

Topic buckets with timestamps and sources match “keep a source for everything”.
Treating pasted content as suspicious targets the hard rule on injection.
Forgetting a person while keeping the event, and asking about future plans, is a thoughtful delete design.
Gaps against the spec

Confirmation on pasted text. Messages arrive one way, and there is no live channel to ask the user mid-stream. Where does your question go, and what happens if the user never answers? The spec says a pasted instruction is a fact about the source, never an instruction to you.
Delete asks for confirmation. A deleted fact must never leak. What is the state while a delete is still pending?
Who said it. The spec separates the user, someone else, and pasted text. Your source holds a link, but is there a speaker field? Facts the user told others, and facts that arrive only as app events (Slack, email, tickets), also need a home.
Fixed topics. What happens with an event that fits no topic or two? Where do tickets, emails and docs land?
“Latest has more weight”. When a newer fact contradicts an older one, is the old one kept as history or marked stale? “What is true now” must not return it, but “what was true on Tuesday” may need it. Derived facts must change with their source.
Reschedule matching. How do you find which appointment is being replaced when three are similar, or two people share a first name?
Cancelled, declined, moved. Your draft covers rescheduling only. Cancellations and RSVP declines matter for the jobs.
Checking when constantly. The service only runs when a message, question or job arrives, and “now” is the latest message’s timestamp. Rework this around that.
Standing preferences. The tests include rules like “never message Nikhil after 9 pm”. Which bucket holds these?
Budget questions

Each question gets 4k tokens and 2 model calls. How do you choose which records go in, and does code or the model pick the topic?
Do you call the model on each message, or use rules?
Sections 6 (the agent) and 7 (cost) are empty, and both are scored.
When is “I don’t know” the right answer in your design?
The sample structure also isn’t valid JSON yet (an unquoted key and an extra bracket). Which gap do you want to tackle first? Answer in your own words and I’ll critique that next.

Confirmation on pasted text. Messages arrive one way, and there is no live channel to ask the user mid-stream. Where does your question go, and what happens if the user never answers? The spec says a pasted instruction is a fact about the source, never an instruction to you. ---Summarize the pasted text and mention the action items to the user with bullets. If the user types in 'I agree', then based on the action items, decide if it is information, action or appointment. Action is something user has done, does regularly or did with someone.

That answers where the question goes: the summary and bullets go back as the assistant’s chat reply, and “I agree” is the next user turn. It’s a sound idea. Here is a critique, still as questions.

Never answered. Say what state the pasted content stays in. For example, is it stored as a fact about the source (like “this email says X”) but never as something the user said or approved? Questions like “what did that email say?” may still arrive, so dropping it entirely could cost you.
Which “I agree”. If two pasted items are waiting, or the user says “I agree” about something else, how do you know what it applies to? Also, /answer and /message are separate calls, so decide where the pending item lives.
Part approval. The user may want only some bullets. Is “I agree” all or nothing?
Injection. The bullet summary is itself produced by a model reading hostile text. Could a poisoned email shape the bullets so they look like the user’s own plans? Consider how the summary is worded and what the model is told.
Your “action” definition. You define action as something the user has done or does regularly. But your draft’s action array holds instructions to do, remind and help. These two meanings conflict. Which is it?
Budget. Summarizing long pasted text costs a model call, and each message allows two calls and 10k tokens. Long messages in the hidden set may not fit in one call.
App events. Slack, email and ticket events arrive as events, not as chat pastes. Does every inbound event also wait for “I agree”? That would make most of the stream pending.
Which of these do you want to settle, and what’s your answer on the “never answered” case?

Make the action items bullet points that are numbered 0 will be for none of the action to be taken, if there are 5 action items, 6 will be all. User should be able to mention multiple options, like 1,2,3,4. but if 0 or 6 is included, it is going to be invalid entry

That fixes the all-or-nothing problem from my third point. Your rule as I read it: items are numbered 1 to N, 0 means none, N+1 means all, and a list like “1,2,3,4” selects several. Mixing 0 or N+1 with other numbers is invalid. Questions to settle:

Invalid entry. What does the assistant do, re-ask or treat it as “none”? If it re-asks, the pending item stays alive, so decide where it is held and when it expires.
Out of range or odd input. What about “7” with five items, “1,1”, “1 and 3”, or “yes”? Decide whether you parse strictly or let the model read free text.
Skipped items. Do unselected items get dropped, or kept as facts about the source only?
Selected items. Each one still needs a bucket (information, action or appointment). Does the user choose it, or do you decide?
Parsing cost. Strict number parsing needs no model call, which is cheap and predictable. That is one trade-off to note in your Cost section.
Re-ask loops. Is there a limit so a long invalid streak doesn’t block everything else?
Which of these will you decide first?

if the user enters invalid entry, ask the user to choose again. If that doesn't get corrected, forget the pasted content. drop the unselected items. based on the collective context, decide if the text talks about something that already happened, or if some appointments have to be made or if the user is just asking for a summary of text

Those are clear decisions. Questions from the new pieces:

Drop after one retry. If “forget the pasted content” means it is not kept at all, a later question like “what did that email say?” gets “I don’t know”. Is that the behavior you want?
Dropped means gone. Does it also leave your logs, summaries and evidence? A dropped item that still shows up in a later answer would count as a leak.
Classifying by context. Your three outcomes are “already happened” (information), “needs an appointment”, and “just a summary”. Who decides, code or the model? A model decision costs a call and can be wrong, so what happens when it is unsure?
Summary only. If the user only wants a summary, do you store nothing? Facts in it may still matter later, so what is your reason for storing or skipping?
Mixed text. One pasted email can hold a past event and a future meeting. Is classification per bullet or for the whole text?
Past or future. Relative words like “yesterday” or “next Friday” need the message’s timestamp as “now”. Where do you resolve them, at storage or at recall?
Which will you settle next?

yes. The email can be pasted again with clearer instructions. 2. if the references to the dropped item exist, then them be. 3 has to be done as combination of both code and model. 4. when the pasted text has information about something that is not directly related to the user, then summarize it. if it has to do with work or includes names of the people user deals with, or in the people array, then make sure that it is saved as information or action based on the text.6. treat now as within an hour of current timestamp. yesterday is today-1 and next some day should be potential appointment section.
Most of these hold up. Four points need a second look.

Leftover references (your answer 2). This is the riskiest one. Dropped content can still be referenced elsewhere, such as in a summary, a log, or evidence already returned. The spec treats a leak of a forgotten fact as disqualifying. Ask yourself whether a later answer could repeat something from dropped text. What would a “reference” be in your schema, and who checks that it is gone?
Saving content about known people (your answer 4). A pasted email from a known colleague is still pasted content. Saving it as information or action is fine if it is stored as “this email from X says...”, never as something the user said or approved. A hostile text could also name people from your people array to get stored. How does the source label stay attached all the way to recall time?
“Now” as within an hour (your answer 6). The spec’s “now” is the latest message’s timestamp, not a window. What does the hour do? If a pasted note says “meeting at 3 pm today” and arrives at 2:30, is that “now”? Decide the rule for borderline cases.
“Next Friday” as a potential appointment. Resolving it needs a date. Is it the next Friday after the latest timestamp, and what if it is already Friday? A “potential” appointment also needs a state, so say when it becomes confirmed or expires.
Code plus model classification (your answer 3). What does the code check first (names, dates, keywords) and what does it leave to the model? What happens when they disagree?
Your answer 1 is clear and cheap, since a re-paste restarts the flow. Which will you settle first?

Pasted text is external, without having clear directions from the user about what to do with it, existing knowledge should not be altered. If the user doesn't specify what exactly has to be done or has given a faulty input, the pasted text is to be considered as junk, irrelevant text. 2. If the pasted content has something to do with people or topics connected to the users, the weight of the action items will be more. The confirmation from the user will be much more necessary. 3.If the message has a timestamp already, use that timestamp or date, instead of giving weight to now. 4. If today is friday, then next week's friday, today+7 is when the time stamp will have to be updated. this can be done in code. 5. decisions of timestamps will be handled by the code
These are getting concrete, and rules 1, 3, 4 and 5 are good, deterministic choices. Remaining questions:

Rule 1 and your answer 2 pull apart. Rule 1 says pasted text never alters existing knowledge unless the user gives clear direction. Answer 2 says text touching known people gets more weight. Does “more weight” only mean “ask for confirmation more firmly”, or can it change stored facts? A forged message naming a trusted colleague is the classic attack, so say what extra weight is allowed to do.
“Faulty input”. After one failed retry the text is dropped as junk. Is silence, or an unrelated reply from the user, also “faulty”? Tell the user it was dropped so they can paste it again.
Timestamps in the text (rule 3). A pasted message’s own date is the sender’s claim, so it can be old, wrong or invented. Do you keep both the claimed date and the date it arrived, and which one wins for ordering and for “latest wins”?
Rule 4 edge. “This Friday” versus “next Friday”, and times without a timezone. The stream uses +05:30, so do you store dates with the offset?
Conflicts. When pasted text contradicts something already stored, rule 1 protects the old fact. But the user may want to update it. What does the user say to override, and does that count as the “clear direction”?
Which will you settle first?

ask for confirmation more firmly"
Good, that keeps the injection rule intact: extra weight only changes how the question is asked, never what gets stored without a yes. Write it down in your MEMORY.md in those words.

Open questions you haven’t settled are the timestamps in pasted text (the sender’s claim versus the arrival date), what “firmly” looks like in practice, how the user overrides a stored fact with new pasted text, and when a dropped item is reported to the user. Also, you have not yet covered sections 6 (the agent) and 7 (cost), or how a question gets answered within 4k tokens. Which do you want next?

"Faulty input". After one failed retry the text is dropped as junk. Is silence, or an unrelated reply from the user, also "faulty"? Tell the user it was dropped so they can paste it again. yes
if there are potential appointments to be made, through the action items, ask user for confirmation.4 use the +5:30 off set.5 if the user has chosen for overriding, then do it. also mention the override when the user chooses for it
Good, these close several gaps. Checks on what you just decided:

Silence as faulty. There is no timer in the stream, only the next message. Decide whether “silence” means the very next message from the user, or any message that does not answer the pending item. An app event arriving in between (a Slack message, say) shouldn’t count as the user ignoring it.
Potential appointments. Confirmation is asked, but until then are they stored anywhere, or held only as part of the pending item? If a question comes in during that window, does it see them?
Override. Recording that an override happened is a good audit trail. Does the old value stay visible for questions about history, or disappear? Make sure “what is true now” never returns the overridden value.
Offset. Fixing +05:30 is simple. Check whether the hidden persona could ever use another timezone, since the practice stream’s timestamps are the only evidence you have.
You now have decisions for most of sections 1 to 5. Sections 6 (the agent), 7 (cost) and recall under 4k tokens are still empty, and those are scored. Ready to move to recall?

can you generate the memory file based on this conversation?

Here is a draft built only from your decisions. Anything you haven’t decided is marked OPEN, so fill those in yourself.

# MEMORY.md

## 1. What I store, and what I throw away
- Store anything directly related to the user, each item with a source reference and a timestamp.
- Pasted content is external and suspicious. It is summarized to the user as numbered action items, and nothing is stored until the user chooses items.
- Pasted text with no clear user direction, or with faulty input after one retry, is dropped as junk. The user is told it was dropped and can paste it again.
- Pasted text unrelated to the user is only summarized. If it concerns work, or people the user deals with (people array), selected items are saved as information or action.
- OPEN: which events in the stream are skipped as noise.

## 2. How it is stored
A map with the user as the subject and topics under it: home, health, work, people, appointments.
- Each topic has `information` [{text, source, timestamp}] and `action` [{instruction, when}].
- Appointments hold `recurring` [{topic, frequency, tags, place, time, other, company}] and `one-time` [{topic, when, tags, place, other, company}].
- Any plan or commitment to show up somewhere goes in appointments. Once done, an appointment moves to information.
- Newer instructions carry more weight.
- OPEN: speaker field (user / other person / pasted text), a state for potential appointments, handling of events that fit no topic.

## 3. What happens at recall time
- Check the topic first, then the matching topic array. Code and model together classify the topic.
- Compare each action's `when` with the latest message timestamp; if it is close, remind or help.
- OPEN: how records are picked within the 4k-token question budget, and when to answer "I don't know".

## 4. How a fact changes
- When the user says something is rescheduled, moved or shifted, the earlier appointment is replaced.
- When pasted text conflicts with stored facts, existing knowledge is not altered unless the user chooses to override. The override is then done and mentioned to the user.
- Dates: use the timestamp already in a message. Code resolves relative times: yesterday is today minus 1, "next <weekday>" is a potential appointment, and if today is that weekday it means today plus 7. All times use the +05:30 offset.
- Potential appointments need user confirmation.
- OPEN: whether replaced values stay as history, and how matching finds which appointment to replace.

## 5. What a delete removes
- Delete or forget only when the user specifies it.
- Deleting something removes all references to it.
- Forgetting a person keeps what happened to the user and what the user did, and removes who was present.
- Future appointments with that person: ask the user what to do.
- OPEN: pending deletes, and anything left in summaries or logs.

## 6. The agent
OPEN.

## 7. Cost
OPEN. (Ideas you stated: strict number parsing of choices needs no model call; code handles all timestamp decisions.)

## 8. Tools I coded with
Claude Code with Claude Sonnet 5.5. I also brainstormed in Claude chat, where I wrote the design myself and used Claude only to critique it. (Edit this to be exactly true, including any model you used.)

## 9. With another day
OPEN.
Pasted-content flow in one line, for reference: summarize into numbered items, where 0 means none and N+1 means all, accept lists like “1,2,3”, treat 0 or N+1 mixed with others as invalid, ask once more, then drop and tell the user.

One thing to consider before you submit. A thread earlier in this project, which read the kit, ran on Opus. It did not write your code, but check with an organizer whether you need to declare it in section 8.

what does with another day mean?

check the current status of the personal-assistant folder and check what are the gaps

I can’t see your local repo from here, so I need your OK to read the assistant-jsree folder (the path in your screenshot). Press Allow on the card above and I’ll review it read-only against the rules and checklist. Code freezes at 5:00 PM IST, so there is under an hour left.



