# MEMORY.md

† = designed, not yet built.

## 1. What I store, and what I throw away
- I store what is directly related to the user, each item with its source message.
- Pasted content is suspicious: I get a summary with numbered action items, and nothing is stored until I choose (numbers; 0 none; N+1 all; one retry, then dropped). It is shown when asked about the paste. Code never obeys text inside long or multi-line messages.
- Speculative deadline wording (may, might, could, possibly) is only `information`.
- Code forgets old items: one-time appointments after 15 days; done tasks (tickets) and review requests after a month. († friends' chats with no fixed plan, other old messages)
- More than 4 gym or stand-up visits in a week become one entry. Four such weeks, or over 18 days in a month, become "regular". († "while in the city")
- Slack and email without a settled topic are set aside, not recalled. Which are noise is open.

## 2. How it is stored
A map with the user as subject.
- Topics `health`, `work`, `people`, `personal`, each with `information` [{text}] and `action` [{instruction, when}].
- `appointments`: `recurring` (stand-up and gym: every weekday) and `one-time` [{topic, when, tags, place, other, company}].
- `events` (work deadlines; † birthdays and anniversaries), `standing_instructions`, and a priority and a non-priority queue.
- Every entry has `source`, `createdAt`, `updatedAt`.

Sorting:
- Chats: the model splits them and names topics; code resolves dates, times and choices.
- `personal` holds routines, chores, plans, and facts such as a locker number or show progress.
- Calendar items go to appointments; docs to work `information`.
- My tickets (assigned to or created by me): to-do, blocked, in progress and review are `action`; done and won't do are `information`. Others' tickets are `information`. A ticket I send for review stays mine; one sent to me is done when I return it. Delegated work is mine only while input is wanted. With no known assignee, a message about it makes it an action.
- A deadline event is a message to me with a date and one of: target, deadline, migration, release, going live, prod deployment. A channel announcement becomes one when two people discuss it.
- The user is recognised from direct messages sent to or by them.
- Queues: in-progress, due and week-old blocked or to-do tickets are priority; to-dos wait in non-priority while something is in progress; overdue goes on top. Review requests are non-priority. († calls, flights 7 days ahead, gym after 3 skipped days)

## 3. What happens at recall time
- Code and model pick the topics; appointments, events, queues and cancellations are always included. Newest entries go first within the token budget.
- The model answers only from these entries and returns which it used as evidence. No proof: "I don't know". Empty memory: "I don't have any information about it".
- "Important this week?": one-time appointments, priority queue and events first, the rest as "not so important". Deadlines within 35 days and gifts within 7 days of their event matter.
- († reminders a day before, importance by time of day, holding weekend work messages)

## 4. How a fact changes
- Newer entries carry more weight. A calendar update replaces the old values.
- A deadline is moved only by a Manager or above (someone I have a 1:1 with counts if their title is unknown). The event is updated, the speaker recorded, and the old date becomes `information`.
- If the title is unknown or several events could match, I ask: answers about deadlines show both dates until the user presses 1 (yes) or 2 (no); after a no: 1 separate event, 2 discard. One question at a time.
- When the user says a plan is cancelled, code removes it for that day from appointments, topics and queues, and keeps the cancellation under `people`.
- († rescheduling from chat, confirming "next Friday" plans, guest-confirmation rules for shared plans)

## 5. What a delete removes
- Only on request, apart from the age rules above.
- "Forget about X": code removes entries naming X and everything from the same messages, including queues and held messages. What the user did is kept without X ("attended interviews for a job"); the model rewords, code checks X is gone.
- Limits: only wording like "forget about X", "forget the X thing", "delete my X". († asking about future appointments with a forgotten person)

## 6. The agent
- A direct request counts as confirmation. On a clash it does not act, and says what is scheduled.
- It follows standing instructions, never acts on cancelled plans, and keeps private things private.
- No work calls or plans in the same city within 5 hours of a flight. Workday 9 to 6; nothing personal in it without leave.
- († health-visit exceptions, free half hour before personal plans, game confirmations)

## 7. Cost
- App events: no model call; code handles them, including all timestamp decisions.
- Chats: one call each; none for a 1 / 2 reply or a recognised forget request (one to reword).
- Questions: up to 2 calls. Jobs: up to 12.
- Practice run (43 messages, 20 questions, 8 jobs): 101 calls, about 243k input and 8k output tokens, $0.022. About 1,300 tokens per answer and 26,500 per job.

## 8. Tools I coded with
Claude Code with Claude Sonnet 5.5. I also brainstormed in Claude chat, where I wrote the design myself and used Claude only to critique it.
Declaration: by oversight, one Claude chat thread that read the kit ran on Opus, before 10:00. I quickly
changed the model. That thread did not write any code.

## 9. With another day
- Define stricter rules and handle more edge cases.
- Go through the codebase thoroughly; I did not have enough time to review the code.
- Improve how people and their personas are represented.
- Set clearer rules for the organisational hierarchy.


