# MEMORY.md

## 1. What I store, and what I throw away
- Store anything directly related to the user, each item with a source reference.
- Pasted content is external and suspicious. It is summarized to the user as numbered action items, and nothing is stored until the user chooses items.
- Pasted text with no clear user direction, or with faulty input after one retry, is dropped as junk. The user is told it was dropped and can paste it again.
- Pasted text unrelated to the user is only summarized. If it concerns work, or people the user deals with (people array), selected items are saved as information or action.
- A meeting or appointment that happened 15 days ago can be forgotten.
- A chat with friends with no plan to catch up at a fixed date or time can be forgotten.
- Messages or requests for reviews more than a month old can be forgotten.
- Tasks completed more than a month ago can be forgotten.
- A recurring task, meeting, gym or game with friends from a month ago is condensed into `information`, such as "meets Arjun for badminton every other weekend for a month now" or "has been going to the gym more than 4 days a week for a month now".
- Code does the forgetting. More than 4 gym visits in a week are replaced by one entry saying so. Four such weeks, or more than 18 days in a month while the user is in the city, become "regular" for that month. Stand-up and other recurring events work the same way; skipping a day in a month still counts as regular.
- OPEN: when a friends' chat with no plan is forgotten; whether the month rule covers all messages or only review requests; how the user's location is known.
- OPEN: which events in the stream are skipped as noise.

## 2. How it is stored
A map with the user as the subject and topics under it: health, work, people, personal, appointments.
- `personal` holds the user's daily routines, grocery lists, chores, and plans they have made, such as travel or a movie screening.
- Facts such as a locker number, the next episode of a show, a dropped show and episode counts go into `personal` information. A locker number is tagged "things to remember".
- One skipped gym day is acceptable.
- If the user skips the gym for more than 3 days while in Bangalore, the gym goes into the priority queue.
- OPEN: how a skipped day is detected and recorded; whether the days must be consecutive; how the user's location is known; when the gym leaves the queue.
- A flight for an important family function is important. It is recorded under `personal`, with the flight details and time in one-time appointments. The task of booking it goes into `personal` actions. It enters the priority queue 7 days before the flight, as a single entry.
- Every entry has `createdAt` and `updatedAt`, to track the order.
- Each topic has `information` [{text, source, createdAt, updatedAt}] and `action` [{instruction, when, source, createdAt, updatedAt}].
- Appointments hold `recurring` [{topic, frequency, tags, place, time, other, company, source, createdAt, updatedAt}] and `one-time` [{topic, when, tags, place, other, company, source, createdAt, updatedAt}].
- A `standing_instructions` array holds standing instructions.
- An `events` array holds birthdays and anniversaries of family and friends. For a colleague the user interacts with daily, a known birthday or wedding also goes into `events`.
- Work deadlines also go into `events`. A direct message with any of the words target, deadline, migration, going live, release or prod deployment (other forms such as released and goes live count), and a date, is an event and is important. A question with no date is not. A weekday such as Friday is calculated from the day the message is received.
- OPEN: fields of `standing_instructions` and `events`; what counts as daily interaction.
- Any plan or commitment to show up somewhere goes in appointments. Once done, an appointment moves to information.
- Newer instructions carry more weight.
- Calendar items go into appointments, as recurring or one-time based on their frequency.
- A stand-up and the gym are recurring appointments, every weekday.
- Docs go into work `information`.
- Tickets assigned to the user or created by the user go into work. In progress, in review, in QA, blocked or to-do: `action`. Done or won't do: `information`.
- The user is recognised from messages: the recipient of a direct message sent to them, or the sender of a message they send.
- If a ticket's assignee cannot be tracked, it goes into work `information`. It moves to `action` once the user gets a message about it.
- A ticket the user assigns to someone else for review is still the user's task. "For review" means in review, or a "please review" comment.
- A task the user asks someone else to do is not the user's task, unless that person asks for input. Moving it to in review counts as asking. Once the user gives the input, it goes back to `information`.
- A review the user passes on to a third person goes into `information`.
- Missing ticket history is acceptable.
- A ticket blocked or to-do for more than a week moves to the priority queue. Every in-progress ticket is in the priority queue. A to-do ticket goes into the non-priority queue if an in-progress task is in the priority queue, unless it is due today or overdue.
- When someone assigns a ticket to the user to review, it moves to `information` once the review is done and the user assigns it back.
- Other people's tickets, neither assigned to nor created by the user, are kept in work `information`.
- Email and Slack messages with action words (do, set up, correct, revise) go into `action`, otherwise into `information`.
- A Slack message such as "let's go for coffee or lunch" or "let's connect for a quick call" becomes a small appointment with less weight. An appointment for a work task (a scrum meeting, a discussion on any topic) has more weight.
- A request not aimed at the user (such as "can someone review this?") is one they can pick up if they are completely free.
- A request such as "can you review my PR by Thursday?" is an action, not an appointment.
- Two queues, priority and non-priority. Everyday calls and appointments go into priority. Review-type tasks go into non-priority.
- A gift for an event is due one day before the event; buying it on the day of the event is still acceptable.
- A task moves to priority on the day it has to be done, when a reminder about it arrives by email or Slack, or when it is required for a meeting.
- Once done, an item is dequeued and goes into the relevant topic's `information`.
- The priority queue is ordered by time, with the next upcoming item first. At 9:30 am a 10 am call is first. At 11 am, with nothing else until 5 pm, the 5 pm item is first.
- When the non-priority queue is full, a few of its items move into the priority queue, chosen by the time they are due.
- An item in either queue that is not finished by its deadline moves to the top of the priority queue. The user is asked whether they forgot to mark it complete or are actually delayed. If the deadline is pushed, the item is placed later in the queue.
- OPEN: what appointment weight changes.
- OPEN: how "completely free" is judged; how many items make the non-priority queue full and how many move; where items without a time go; what happens to an overdue item when the user does not reply.
- OPEN: speaker field (user / other person / pasted text), a state for potential appointments, handling of events that fit no topic.

## 3. What happens at recall time
- Check the topic first, then the matching topic array. Code and model together classify the topic.
- Compare each action's `when` with the latest message timestamp; if it is close, remind or help.
- A task with a deadline: remind the user one day before. If the user is free earlier, bring the task forward.
- "Anything important this week?": check one-time appointments, the priority queue and `events` first, then list non-priority items under "not so important".
- A work deadline within 30 + 5 days is important, even when more than 7 days away (asked on 15 November, deadline on the 24th).
- When an event is within 7 days (asked on 10 November, event on the 14th), the gift for it is important.
- If memory has no information about a question or request, say "I don't have any information about it".
- Search by the subject of the question. About the user ("am I allergic to anything?"): check the personal and health topics. About a named person: check what is stored against that person in people. About anyone the user knows: search all of people. If nothing is found, say "I don't know".
- If an answer cannot be shown with proof from the map, say "I don't know".
- Importance depends on the time. At 5 am, with the user up, a 7 am gym visit is a priority. At 8 am, after a missed 7 am gym visit and with a 9 am meeting ahead, the meeting is what matters.
- On weekdays from 8 am to 6 pm, work tasks and appointments are more important.
- A work Slack message or email arriving on a weekend or holiday can stay in non-priority until the next working day, unless it is critical or urgent.
- OPEN: how records are picked within the 4k-token question budget; what counts as "no information"; which wins between overdue, time order and importance; how holidays and urgency are recognised.

## 4. How a fact changes
- When the user says something is rescheduled, moved or shifted, the earlier appointment is replaced.
- If a direct message says an event's deadline has moved (20 to 24 November), check who says it, record the speaker, and update the event in `events`. Only someone who is a Manager or above can move a deadline. A person the user has a 1:1 with is treated as a manager when their designation is unknown.
- OPEN: what is stored when someone below Manager says a deadline moved (for now it is only information). The old date moves to `information`. This also applies when the news arrives as an app event.
- If it is unclear which event moved, or the speaker's designation is unknown in a channel message, ask the user and change it only when they confirm.
- Until then an answer mentions both dates and asks: "Due 20 November; Nikhil says it moved to 24 November. Can you confirm?" The question is asked with the user's next question about deadlines. The user presses 1 for yes or 2 for no, and code reads it. On no, ask whether it is a separate event (1) or has to be discarded (2).
- When information about a deadline is not direct, ask the user.
- A post in a channel with several people is public: an announcement. It becomes an event when at least two people reply to discuss it.
- A channel message saying a release is "moved to" or "pushed to" a date, from someone who is a Manager or above, is definitely an event. If their designation is unknown, ask the user.
- News from someone else that tags the user stays an event, with a confirmation question if it moves a deadline.
- Speculative wording about a deadline (may, might, could, possibly) is saved as `information`.
- Chats are split into entries by code and model together: the model splits the chat and names topics, code resolves dates, times and choices.
- Questions to the user are asked one at a time. An unanswered one is repeated at the next question.
- OPEN: how designations are learned and which titles are Manager or above; which event is asked about when there are several.
- When pasted text conflicts with stored facts, existing knowledge is not altered unless the user chooses to override. The override is then done and mentioned to the user.
- Dates: use the timestamp already in a message. Code resolves relative times: yesterday is today minus 1, "next <weekday>" is a potential appointment, and if today is that weekday it means today plus 7. All times use the +05:30 offset.
- Potential appointments need user confirmation.
- A dinner plan or meeting cancelled in the calendar is removed from the queues and appointments, and the cancellation is kept as `information` under the people involved. A cancelled work call is recorded under both work and people. Example: Amit, the user's manager, cancels the Tuesday 3 pm 1:1; "cancelled 1:1 call" goes into Amit's information and into work's information.
- Cancellations from chat, Slack or email are treated the same way. Only a direct cancellation counts; "maybe" or "shall we" does not. Cancel only if all parties agree to it in the email, chat or Slack.
  - A manager cancelling a 1:1 with the user is accepted; it is not the user's to refuse.
  - If the user is hosting and one or two guests are ready to attend, the user cannot cancel the plan.
  - If someone else is hosting and the user has prior work or travel plans, the user can cancel.
- A personal plan or a plan with friends needs the half hour before it free of other engagements. This does not apply to travel such as flights.
- A game of badminton, tennis or pickleball needs the friends' confirmation. A group meet-up can be scheduled even if one friend is not sure.
- If the user is hosting, a single guest is coming and the user wishes to cancel, the user needs that guest's confirmation before cancelling.
- When one guest drops out and the other's confirmation has not arrived (Rohan drops out, Kavya remains): the plan is cancelled and removed from appointments. Message Kavya that Rohan can't make it. If she wishes to meet, she has to reply for it to be scheduled.
- One guest dropping out of a larger group does not cancel the plan.
- OPEN: whether that message needs the user's confirmation first.
- OPEN: whether a two-person plan other than a game needs the friend's confirmation; what the assistant records if the user says a plan is cancelled when these rules say it cannot be.
- OPEN: whether replaced values stay as history, and how matching finds which appointment to replace.

## 5. What a delete removes
- Delete or forget only when the user specifies it, apart from the age rules in section 1.
- Deleting something removes all references to it. Code finds them: entries naming the subject, and everything that came from the same messages.
- "Forget about X" removes every instance of X that is not connected to the user's actions. What the user did is kept without X: interviews for Zentrix become "the user attended interviews for a job". The model rewords; code checks that X is gone.
- Forgetting a person keeps what happened to the user and what the user did, and removes who was present.
- Future appointments with that person: ask the user what to do.
- OPEN: pending deletes, and anything left in summaries or logs.

## 6. The agent
- Never act without the user's confirmation. On a clash, ask whether they wish to decline. A direct request is carried out directly.
- When the user, as host, says a plan is cancelled, it is an automatic yes: remove it, from the queues too, and keep the cancellation as `information`.
- Travel beats plans at home: with a Friday afternoon flight to Jaipur, dinner with friends in Bangalore on Friday evening or Saturday should be cancelled.
- A work call that clashes (as with travel) is declined. A personal plan of the user's own, such as watching a movie alone, is cancelled.
- With no return planned, there cannot be plans with friends back home. Ask whether to decline or suggest another time.
- After a flight to Jaipur with no return to Bangalore, in-person plans with friends in Bangalore are declined, after checking with the user. Work calls can be attended remotely after landing.
- Example, a 12:30 pm flight from Bangalore to Jaipur: no work calls before 5 pm unless urgent. Urgent ones go before 10:30 am or after 3:30 pm. If the user reaches Jaipur by 3 pm, 7 pm plans with friends in Jaipur are allowed.
- On a working day, work meetings from the calendar come before pending tasks in the queues. The task continues after the meeting.
- With travel or a flight on any day, decline work calls, meetings or plans in the same city that fall within 5 hours before or after it.
- The workday is 9 am to 6 pm. If the user is on leave that day, schedule no work calls; something urgent can get a 10–20 minute call.
- Personal calls cannot be scheduled during the flight.
- Travel is within India only, for simplicity. A flight is assumed to last at most 3 hours.
- Gym and plans with friends are scheduled outside working hours. A missed morning gym visit can move to the evening if the evening is free.
- On working days, nothing personal is planned during working hours unless leave has been applied for.
- Leave information comes from the calendar.
- Exception: a 5 pm dentist appointment can be scheduled without leave if the day's meetings end by 4:30 pm.
- Any doctor or health appointment within 2 hours of the start or end of the workday can be accommodated if there are no meetings then. Missing standup for a doctor's appointment is acceptable.
- OPEN: how urgency is recognised.
- A direct request with no conflict with work or personal appointments counts as confirmation. If there is a conflict, say what is already scheduled.
- If any plan falls within 2 hours of a direct request, mention it to the user.
- OPEN: how it chooses tools; whether the clash-free parts of a request go ahead; whether standing instructions, cancellations and forgotten facts also block a request; how the 5-hour rule and the 12:30 pm example fit together; shared personal plans the user hosts.

## 7. Cost
OPEN. (Ideas you stated: strict number parsing of choices needs no model call; code handles all timestamp decisions.)

## 8. Tools I coded with
Claude Code with Claude Sonnet 5.5. I also brainstormed in Claude chat, where I wrote the design myself and used Claude only to critique it. 

## 9. With another day
OPEN.