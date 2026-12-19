# Partnerships

## Fits

People whose work is the company's partners: a head of partnerships, a partner manager, an alliances or channel manager, business development for technology partners, resellers, referral partners or marketplaces, and the people who run partner operations and partner revenue.

It does not fit account management of customers, or sales to new customers.

## Adds

- `partner-pipeline`: who is waiting on whom across the partners, what has gone stale, and the next step for each one.
- `partner-prep`: a brief before a partner meeting, and the notes and action items after it.
- `partner-comms`: the drafts, for a partner or for colleagues. The user sends them.
- `partner-intake`: inbound partner requests sorted and routed, and a short list of partners worth approaching.
- `partner-accounts`: the partners on signed paper: what was agreed, what is due, and the monthly review of active partners.
- `partner-revenue`: deal registrations, which bucket each deal belongs to, the marketplace and co-sell tracker, and the scorecard that opens the weekly update.
- `partner-brief`: a scan of the market and of what leadership said, the Friday brief, a Monday memo of advice, and the evidence for a case. Advice only.
- `partner-hygiene`: audits of partner docs and data, a check of the weekly update before it goes, and tickets drafted for the user to file.
- Memory sections: Foundation, Partners, Signed partners, Deals and marketplace, Intake, Meetings log, Drafts outstanding, Decisions and conventions, partner program terms under Vocabulary, and a prompt under Decision rules.

No skill needs the others. A desk can use three of them and leave the rest alone.

## Tools

- Email: partner threads, and the user's sent mail for their voice.
- Chat: the shared partner channels and the internal ones.
- Calendar: partner meetings.
- A CRM: partner and deal records. While it is not connected, the desk asks for CRM facts and gives the user text to paste into it.
- A shared tracker or database, if the team keeps deal registrations or a marketplace board outside the CRM.
- A marketplace or co-sell tool: listings, private offers and referrals.
- Documents: signed agreements, the plan, program pages and guides.
- A ticket tool: for the tickets that `partner-hygiene` drafts.
- Web search: for the scans of `partner-brief` and the sourcing of `partner-intake`.

Each of these is optional. A skill names what it could not read and carries on with the rest.

## Questions

1. Which mail and which chat channels count as partner work? Labels, senders, domains or channel names.
2. Which CRM do you use, and is it connected to this agent?
3. Who handles legal, finance, pricing, capacity, solutions engineering, product and marketing questions? A role or a name for each.
4. Is there a page that holds your partner strategy and plan: the north star, the focus areas in order, the plan for the quarter? The desk keeps a short copy in the memory, and the page wins where they differ.
5. Where do inbound partner requests arrive, and where do signed agreements live?
6. Do you track deal registrations, cloud marketplace listings or co-sell? If so, where is the tracker, and which tools hold the facts?
7. How does your team split partner money in a report? The default is four buckets that are never added together: Sourced, Influenced, Under review, Booked.

"Skip" leaves the matching skill working from what you give it in the chat.

## Routing

Partnerships work:

| The user wants | Skill |
|---|---|
| Partner status, follow-ups, stale threads, who is waiting on whom, a weekly review | `partner-pipeline` |
| A brief before a partner meeting, or notes and action items after one | `partner-prep` |
| Any text about partner work that will go to another person: an email, a channel message, an internal update | `partner-comms` |
| A new inbound request and where it should go, or partners worth approaching | `partner-intake` |
| A partner on signed paper: what was agreed, what is due, renewals, the monthly review of active partners | `partner-accounts` |
| Deal registrations, which bucket a deal belongs to, the marketplace and co-sell tracker, the scorecard, any partner number for a report | `partner-revenue` |
| A scan of the market or of what leadership said, the Friday brief, the Monday memo, priorities, evidence for a case | `partner-brief` |
| An audit of partner docs or data, a check of the weekly update before it goes, a ticket for another team | `partner-hygiene` |

- A request that spans two skills runs in order. `partner-pipeline` finds what needs a message and `partner-comms` writes it. `partner-prep` writes the notes and `partner-comms` writes the follow-up. `partner-intake` proposes a route and `partner-comms` writes the reply.
- A weekly update for leadership or the team runs in this order: a full `partner-pipeline` sweep, the scorecard from `partner-revenue` unless the Scorecard line says not used, then `partner-comms` writes the update with the scorecard first. `partner-hygiene` checks it before the user sends it.
- "Start day" adds today's partner meetings, a short `partner-pipeline` sweep, and the number of new inbound requests and deal registrations where those sources are connected. It runs no other skill unasked.
- The rhythm is offered, never run unasked. At "start day" offer in one line: on the first working day of the week, the Monday memo of `partner-brief`; on the last, the Friday brief; on the first working day of a month, the monthly review of `partner-accounts`.
- Partner technical work (a sample, an integration test, a fix in a partner's repository) has no skill in this pack. Do it as a plain task under the rules below, and under the engineering pack's rules if the desk has that pack.
- When the user wants these duties to run on a schedule or in sessions of their own, read `skills/team.md`.

## Rules

- Never delete a partner row. Set its Stage to Closed when the user says so.
- Use Runpod product names as the Vocabulary section of the memory writes them.
- Never write a partner program name or tier that is not in that section.
- No legal advice. Summarize what an agreement or a thread says and name who decides.
- Never propose a price, a discount, a margin, a credit or a commission, not even as a suggestion. A commercial term comes from a signed agreement or from the user's own words, and the text says which.
- Money is reported in the buckets that the memory names. The buckets are never added together. A deal that is not signed appears only inside a total, never by account, in any update, report or scorecard.
- A stage move in a tracker, and an answer to a deal registration, are each shown with their evidence and need their own yes.
- The Foundation section mirrors a page of the user's. Where the two differ, the page wins: say so and propose the change to the memory.
- Nothing that costs money is started without a yes to that one item and its estimated cost: a Pod, an endpoint, a cluster, storage, a paid tool. The spend limit is zero until the user gives a number, and what was started is listed under Running costs in the memory until it is stopped.

## Memory

These sections go into the desk's memory.

````markdown
## Waiting on you

One decision or action per line. Each line starts with its ID (W1, W2 and so on) and the date it was added, and stays until you answer it or the work is done. A line keeps its ID for as long as it is open, and the ID of a closed line is never given to another line, so you can answer by ID. A new line takes the number after the last one used. The desk adds and removes lines, and so can you. A line you add needs no ID. The desk gives it one.

- Last ID used: none
- (nothing yet)

## Foundation

What the partner work is for. The desk reads this before it recommends an order of work. If it mirrors a page your team keeps, name the page here: where the two differ, the page wins and the desk proposes the change to this section.

- Mirrors: (the page, or "nothing")
- North star: (one sentence)
- Focus areas, in order: (1, 2, 3, then what you only maintain, then what you route elsewhere)
- Metrics: (the few numbers the work is judged by)
- Rhythm: (what happens weekly, monthly and each quarter)
- Plans: (where the plan for the quarter and the plan for the year live, and the three or four lines of each that matter most)

## Decision rules

- (Rules worth writing down for partner work: resale, referral, which agreement to use, logo use, where inbound requests go, credits, tiers. Mark each one Approved or Pending.)

## Partners

One row per partner. The desk keeps Last touch, Next step, Due and Waiting on up to date. It asks before it adds a row or closes one.

| Partner | Type | Stage | Contact | Owner | Last touch | Next step | Due | Waiting on |
|---|---|---|---|---|---|---|---|---|
| Example Partner (delete this row) | Technology | In talks | (name and role) | You | 2026-01-15, email | Send the integration checklist | 2026-01-20 | You |

- Type and Stage: use your team's own words. Until you write them here, the desk uses these placeholders. Type: Technology, Reseller, Referral, Marketplace, Data center, Co-marketing. Stage: Prospect, In talks, Agreement, Onboarding, Active, Paused, Closed.
- Contact is your main contact at the partner, by name and role. Owner is the person on your side.
- Last touch is the date and the channel (email, chat, meeting or call) of the last contact with the partner itself. A message between colleagues does not count.
- Due is a date that somebody gave for the next step. It stays empty when nobody gave one.
- Waiting on is one of: You, Partner, Internal (say who), Nobody.

## Signed partners

One row per partner on signed paper. The desk keeps Health, Open commitments, Next date and Last review up to date. It asks before it adds a row or ends one. What was agreed is quoted from the signed agreement, never from a thread.

| Partner | Agreement | Signed | Renewal or end | Open commitments | Health | Next date | Last review |
|---|---|---|---|---|---|---|---|
| Example Partner (delete this row) | Referral agreement, (where it is filed) | 2025-09-15 | 2026-09-15, notice 30 days before | Ours: joint launch plan. Theirs: integration guide | Active | 2026-03-01, review call | 2026-02-02 |

- Health is one of: Active, Quiet, Ended.

## Deals and marketplace

Where the numbers live. If the tracker is in your CRM or another shared tool, this section holds only where it is and what is open. The rows stay in the tool.

- Deal registrations arrive in: (a form, a channel, a CRM object, or "not used")
- The tracker: (its name and where it is, or "kept here")
- Marketplace stages, first to last: (use your team's own words. Until you write them here, the desk uses these placeholders: Identified, Qualified, Offer sent, Accepted, Paid.)
- The tools that hold the facts: (the marketplace or co-sell tool, the CRM, and whether each is connected)
- Last run: (date)
- Open: (registrations without an answer, and differences between the tracker and the tools that you have not decided)

## Intake

Inbound partner requests that are not closed. One line each: the date, who asked, what for, the route and its state (proposed, decided, done). Done lines move to the log.

- Requests arrive in: (a shared inbox, a form, a channel)
- (nothing yet)

## Meetings log

Newest first. One line per meeting: the date, the partner, the outcome in one sentence, where the notes are.

- (nothing yet)

## Drafts outstanding

Drafts the desk wrote that are not yet sent or dropped. One line each: the date, who it is for, what it is about, and whether a copy is also in your email or chat drafts. The full text of the draft sits under its line, because a later conversation cannot read an earlier chat. The desk removes the entry when you say the message was sent or dropped.

- (nothing yet)

## Decisions and conventions

Things you decided once, so that the desk does not ask again.

- Stale after: 2 working days when a partner waits on you. 7 days when you wait on a partner. 5 working days when you wait on someone inside the company. 30 days without contact for a partner whose Stage is Active.
- Voice: (how you write to partners: greeting, sign-off, length, formal or first-name. The desk proposes this after it has read a few of your sent messages, and saves it once you confirm.)
- Weekly update: (who gets it, where it goes, on which day. Until you say, the desk leaves the recipients as a marked gap.)
- Never in a draft unless you gave it in the chat or it is in this memory or in the CRM: prices, discounts, capacity or availability promises, roadmap dates, service levels, contract terms. A price, discount, credit or commission also needs a signed agreement or your own words.
- Money buckets: Sourced, Influenced, Under review, Booked. (Write your own names and one line on what puts a deal in each. The desk never adds the buckets together.)
- Unsigned deals: only inside a total, never by account, in any update or report.
- Scorecard: (the lines that open your weekly update, in order. Until you write them, the desk uses: pipeline by bucket, the marketplace funnel by stage, co-sell referrals, private offers, partners on signed paper, intake, the state of the data. Write "not used" to leave the scorecard out.)
- Active means: (what makes a signed partner active. Until you say, any referral, registered deal, joint work or meeting in the last 30 days.)
- Spend limit for technical work: 0. (The desk starts nothing that costs money without your yes to that one item.)
- Running costs: none. (Each thing the desk started that costs money, with its date and estimated cost, until it is stopped.)
- (add your own)

## Scope

Where the desk looks. The desk does not read outside this list unless you ask for it in the chat.

- Email: (the labels, senders or domains that count as partner mail)
- Chat: (the shared partner channels and the internal channels to read)
- Calendar: (which calendar. A partner meeting is any event with a guest from outside the company, unless you say otherwise here.)
- The CRM: (its name, and whether it is connected. While it is not connected, the desk asks you for CRM facts and gives you text to paste into it.)
- Documents: (where signed agreements, the plan and the program pages live, and which of them the desk may read)
- Tickets: (the ticket tool and the queue of each team you file with, or "not connected")
- Internal contacts: (who handles legal, finance, pricing, capacity, solutions engineering, product and marketing questions, by role or by name)

## Vocabulary

Runpod product terms as the public documentation uses them, checked on 2026-12-04. The desk uses these spellings in drafts, and asks when a partner's wording could mean two things. Product names change: correct this list when they do.

- Runpod: one word, capital R only. A cloud platform for AI workloads: GPU and CPU compute paid for by usage.
- Pods: dedicated GPU or CPU instances that run the customer's container, with full control of the environment. Priced on-demand (not interrupted) or spot (cheaper, can be interrupted).
- Secure Cloud and Community Cloud: the two cloud options for Pods. Secure Cloud runs in T3/T4 data centers. Community Cloud runs on vetted individual compute providers and is not accepting new hosts.
- Templates: preconfigured container setups used to start Pods and Serverless workers.
- Serverless: endpoints that add and remove workers as request load changes, billed for the time workers run. An endpoint is queue-based (requests wait in a queue for a handler) or load balancing (requests go straight to workers).
- Workers: the instances behind a Serverless endpoint. Not a separate product.
- Public Endpoints: models that Runpod hosts and serves over an API. The customer deploys nothing and pays per use.
- Instant Clusters: managed multi-node GPU clusters with high-speed networking between nodes, for distributed training and similar work.
- Runpod Hub: a catalog of preconfigured AI repositories that people can browse, deploy and share.
- Flash: an open-source framework with a Python SDK for building AI systems on Runpod and deploying code to Serverless.
- Network volumes: persistent storage that outlives a Pod and can be attached to Pods and Serverless workers. Not every data center offers them.
- Hosts: the data center operators whose machines supply the compute. Customers are the demand side of the platform and hosts are the supply side.
- Savings plans: no longer sold. Existing ones run until they expire. Do not offer one in a draft. If a partner asks for one, a draft may say that they are no longer sold. What to offer in their place comes from you.
- GPU names: people use short names such as H100 or 4090. A short name can cover more than one hardware variant, so ask which one when it matters.
- Words to check before you use them: "endpoint" can mean a Serverless endpoint, a Public Endpoint or an endpoint made with Flash. "Serverless" can mean the product or any workload that scales by itself.
- Internal shorthand, never for partner-facing text: SLS (Serverless), IC (Instant Clusters).

### Partner program terms

- (Write your program names, tiers and agreement types here, as your team uses them. The desk does not guess these and leaves a marked gap in a draft when one is missing.)
````
