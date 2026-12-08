This page is the working memory of the partnerships desk in Claude. Claude reads it at the start of each conversation and updates it when a piece of work ends. Edit it by hand whenever you like: what is written here wins over anything Claude recalls from an earlier chat.

Dates are written year-month-day. Lines in round brackets are prompts for you: replace them or delete them.

## Waiting on you

One decision or action per line. Each line starts with the date it was added and stays until you answer it or the work is done. Claude adds and removes lines, and so can you.

1. (nothing yet)

## Partners

One row per partner. Claude keeps Last touch, Next step, Due and Waiting on up to date. It asks before it adds a row or closes one.

| Partner | Type | Stage | Contact | Owner | Last touch | Next step | Due | Waiting on |
|---|---|---|---|---|---|---|---|---|
| Example Partner (delete this row) | Technology | In talks | (name and role) | You | 2026-01-15, email | Send the integration checklist | 2026-01-20 | You |

- Type and Stage: use your team's own words. Until you write them here, Claude uses these placeholders. Type: Technology, Reseller, Referral, Marketplace, Data center, Co-marketing. Stage: Prospect, In talks, Agreement, Onboarding, Active, Paused, Closed.
- Contact is your main contact at the partner, by name and role. Owner is the person on your side.
- Last touch is the date and the channel (email, chat, meeting or call) of the last contact with the partner itself. A message between colleagues does not count.
- Due is a date that somebody gave for the next step. It stays empty when nobody gave one.
- Waiting on is one of: You, Partner, Internal (say who), Nobody.

## Meetings log

Newest first. One line per meeting: the date, the partner, the outcome in one sentence, where the notes are.

- (nothing yet)

## Drafts outstanding

Drafts Claude wrote that are not yet sent or dropped. One line each: the date, who it is for, what it is about, and whether a copy is also in your email or chat drafts. The full text of the draft sits under its line, because a later conversation cannot read an earlier chat. Claude removes the entry when you say the message was sent or dropped.

- (nothing yet)

## Decisions and conventions

Things you decided once, so that Claude does not ask again.

- Stale after: 2 working days when a partner waits on you. 7 days when you wait on a partner. 5 working days when you wait on someone inside the company. 30 days without contact for a partner whose Stage is Active.
- Voice: (how you write to partners: greeting, sign-off, length, formal or first-name. Claude proposes this after it has read a few of your sent messages, and saves it once you confirm.)
- Weekly update: (who gets it, where it goes, on which day. Until you say, Claude leaves the recipients as a marked gap.)
- Never in a draft unless you gave it in the chat or it is on this page or in the CRM: prices, discounts, capacity or availability promises, roadmap dates, service levels, contract terms.
- (add your own)

## Scope

Where Claude looks. Claude does not read outside this list unless you ask for it in the chat.

- Email: (the labels, senders or domains that count as partner mail)
- Chat: (the shared partner channels and the internal channels to read)
- Calendar: (which calendar. A partner meeting is any event with a guest from outside the company, unless you say otherwise here.)
- The CRM: (its name, and whether it is connected to Claude. While it is not connected, Claude asks you for CRM facts and gives you text to paste into it.)
- Internal contacts: (who handles legal, finance, pricing, capacity, solutions engineering, product and marketing questions, by role or by name)

## Vocabulary

Runpod product terms as the public documentation uses them, checked on 2026-12-04. Claude uses these spellings in drafts, and asks when a partner's wording could mean two things. Product names change: correct this list when they do.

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

- (Write your program names, tiers and agreement types here, as your team uses them. Claude does not guess these and leaves a marked gap in a draft when one is missing.)
