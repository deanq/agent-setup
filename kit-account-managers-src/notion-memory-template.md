This page is the working memory of the accounts desk in Claude. Claude reads it at the start of each conversation and updates it when a piece of work ends. Edit it by hand whenever you like: what is written here wins over anything Claude recalls from an earlier chat.

Dates are written year-month-day. Lines in round brackets are prompts for you: replace them or delete them.

## Waiting on you

One decision or action per line. Each line holds the date it was added and the item, and stays until you answer it or the work is done. Claude writes its recommendation for each line fresh in every reply, so no recommendation is kept here. Claude adds and removes lines, and so can you.

1. (nothing yet)

## Accounts

One row per account in your book. Claude keeps Usage and spend, Key date, Open issues, Last touch, Next step, Due and Waiting on up to date. It asks before it adds a row, changes Health or takes an account off the book.

| Account | Segment | Contact | Health | Usage and spend | Key date | Open issues | Last touch | Next step | Due | Waiting on |
|---|---|---|---|---|---|---|---|---|---|---|
| Example Account (delete this row) | Mid-market | (name and role) | Green | 2026-12: 18,400 USD. 2026-11: 24,100 USD (export of 2027-01-05) | 2027-03-01, commitment ends | None | 2027-01-15, email | Send the usage review | 2027-01-20 | You |

- Segment: use your team's own words. Until you write them here, Claude uses these placeholders: Enterprise, Mid-market, Startup, Self-serve.
- Contact is your main contact at the account, by name and role.
- Health is your judgment: Green, Amber or Red, or Off book when the account has left your book. Claude lists the signals it sees and proposes a change under Waiting on you. It changes Health only after you say yes.
- Usage and spend is the latest complete period and the one before it, each with the period it covers and its unit, followed by where the figures came from and the date they were read or exported. A month that is still running is not written here. A figure Claude did not read is never written here. "No reading" means nobody has given one yet.
- Key date is the next commercial date for the account and what it is: a renewal, the end of a commitment, a decision on an expansion. It is empty when there is none.
- Open issues is what is open on the customer's side (a support ticket, an incident that affects them, a billing question): what it is, since when, and where it was seen. "None seen" means the place where tickets live was read and showed nothing. "Not checked" means it could not be read. A note that starts with "Internal only:" is for you and never goes into text for a customer.
- Last touch is the date and the channel (email, chat, meeting or call) of the last contact with the customer itself. A message between colleagues does not count.
- Next step is what somebody asked for, promised or agreed. A step that Claude only suggests stays in its report and in the Waiting on you list.
- Due is a date that somebody gave for the next step. It stays empty when nobody gave one.
- Waiting on is one of: You, Customer, Internal (say who), Nobody. It holds one value. When more than one side owes something, Claude writes the first that fits in this order: You, Internal, Customer. Next step and Due belong to that same item.

## Meetings log

Newest first. One line per meeting: the date, the account, the outcome in one sentence, where the notes are. A notes page that a line points to counts as inside Scope.

- (nothing yet)

## Drafts outstanding

Drafts Claude wrote that are not yet sent or dropped. One line each: the date, who it is for, what it is about, and whether a copy is also in your email or chat drafts. The full text of the draft sits under its line, followed by its "Check before sending" list, because a later conversation cannot read an earlier chat. Claude removes the entry when you say the message was sent or dropped.

- (nothing yet)

## Decisions and conventions

Things you decided once, so that Claude does not ask again.

- Stale after: 1 working day when a customer waits on you. 5 working days when you wait on a customer. 3 working days when you wait on someone inside the company. 30 days without contact for any account that is not Off book. An item is stale when its age is above the limit. Working days are Monday to Friday.
- Public holidays: (the days that should not count as working days. Until you list them, Claude counts every Monday to Friday.)
- Signals: a key date within 60 days that has no next step. A change in usage or spend of 20 percent or more between two periods of the same length. An open issue older than 5 working days. A usage reading that was read or exported more than 35 days ago is marked "old reading".
- Voice: (how you write to customers: greeting, sign-off, length, formal or first-name. Claude proposes this after it has read a few of your sent messages, and saves it once you confirm.)
- Book update: (who gets your regular update on the book, where it goes, on which day. Until you say, Claude leaves the recipients as a marked gap.)
- Never in a draft unless you gave it in the chat or it is on this page or in the CRM: prices, discounts, credits, refunds, capacity or availability promises, roadmap dates, service levels, contract and renewal terms.
- Never in a customer-facing draft unless a source that the customer may see says it, or you gave it in the chat: the cause of an incident, a time for a fix, compensation.
- (add your own)

## Scope

Where Claude looks. Claude does not read outside this list unless you ask for it in the chat.

- Email: (the labels, senders or domains that count as customer mail)
- Chat: (the shared customer channels and the internal channels to read)
- Calendar: (which calendar. A customer meeting is any event with a guest from an account in the Accounts table, unless you say otherwise here.)
- The CRM: (its name, and whether it is connected to Claude. While it is not connected, Claude asks you for CRM facts and gives you text to paste into it.)
- The usage source: (where usage and spend figures for an account come from: a dashboard, a report, fields in the CRM or an export. Say whether Claude can read it. While it cannot, you paste the figures or attach an export in the chat, and Claude reads that.)
- Tickets and incidents: (where support tickets and incident notices are: the support desk tool, a status page, an internal channel. Say whether Claude can read each one, and which of them a customer may see.)
- Internal contacts: (who handles support, billing, legal, pricing, capacity, solutions engineering and product questions, by role or by name)

## Vocabulary

Runpod product terms as the public documentation uses them, checked on 2026-12-04. Claude uses these spellings in drafts, and asks when a customer's wording could mean two things. Product names change: correct this list when they do.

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
- Savings plans: no longer sold. Existing ones run until they expire. Do not offer one in a draft. If a customer asks for one, a draft may say that they are no longer sold. What to offer in their place comes from you.
- GPU names: people use short names such as H100 or 4090. A short name can cover more than one hardware variant, so ask which one when it matters.
- Words to check before you use them: "endpoint" can mean a Serverless endpoint, a Public Endpoint or an endpoint made with Flash. "Serverless" can mean the product or any workload that scales by itself.
- Internal shorthand, never for customer-facing text: SLS (Serverless), IC (Instant Clusters).

### Commercial terms

- (Write here how your accounts buy, in your team's words: the contract and commitment types, what a renewal is, how credits and invoices work, the discount levels you may offer without asking. Claude does not guess these and leaves a marked gap in a draft when one is missing.)
