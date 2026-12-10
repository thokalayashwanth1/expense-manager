# Expense Manager

A Frappe app for managing personal and family expenses. Individuals set up categories and budgets, add dependents and allocate pocket money, and log expenses by sending a Telegram voice note. Dependents get a simple web portal for their balance, expenses and savings, with no Desk access.

**Demo video:** [Watch the walkthrough](https://drive.google.com/file/d/1GJviUwYsT6vjZ_NJoYwLUzheao0UCqVC/view?usp=sharing)

## 1. Project Overview

**Audience:** individuals managing their own spending and a family member's pocket money, such as a parent with a child, who need a low-friction way to log expenses.

**Tech stack**
- **Backend:** Frappe Framework v15 (Python 3.12, MariaDB, Redis, Bench)
- **Frontend:** Vue 3 and TypeScript, built on the Frappe UI starter with Frappe UI's shells, components and charts
- **Bot interface:** Telegram Bot API through a secret-protected, guest-whitelisted webhook
- **AI layer:** Google Gemini for both voice transcription and expense extraction
- **Scheduler:** Frappe scheduler for the monthly savings rollover
- **Tunnel:** ngrok for local webhook ingress during development

## 2. Key Features

### Individual (web app)
- **Dashboard:** total spent, a donut chart by category and a bar chart by person, with a week/month toggle. The report covers you and your dependents.
- **Budgets:** set a monthly budget per category. A budget counts the whole household's spending in that category, yours and your dependents', and its bar turns amber near the limit and red when over.
- **Overspend alerts:** adding an expense checks the month's total for its category against the budget, adds an in-app notification for the guardian and shows a red banner on the dashboard listing each category over budget and by how much. Nothing is sent to Telegram.
- **Dependents:** create a dependent with their own login, allocate monthly pocket money, and see each dependent's remaining balance.
- **Quick add:** a button on the dashboard opens a modal to record an expense without leaving the page.
- **Expenses page:** every expense, newest first, with who spent it and whether it came from Telegram. It refreshes every 10 seconds, so a voice note appears without a reload. It can be filtered by category.
- **Categories:** archive a category instead of deleting it, so old expenses keep their history, and restore it later. Only an admin (System Manager) can archive or restore, because categories are shared by all users. Archived categories disappear from forms and from the bot.
- **Allowed categories per dependent:** switch off categories a dependent should not use. The rule is enforced on the server, so it covers the portal and the Telegram bot.
- **Reports:** a six month spending trend, breakdowns by category and person for a week or a month, budget utilisation, and a CSV download.
- **Telegram page:** generate a one-time six digit code to link a Telegram account, see whether it is linked, and unlink it.

### Dependent (web portal, no Desk access)
- **Pocket money card:** how much is left this month, how much was allocated, how much was spent, and total savings.
- **Quick add:** record an expense from a popup, limited to the categories the guardian has allowed.
- **Charts:** a donut chart by category and a top-categories list, for this week or this month.
- **Recent expenses:** the latest five, with amount and category.
- **Savings rollover:** move what is left into savings on the last day of the month. If the dependent does not, the scheduler does it on the 1st.
- **Telegram:** a dependent can link their own account and log expenses by voice note.
- **Navigation:** a collapsible sidebar on desktop and a bottom bar on mobile. No Frappe Desk access.

### Telegram bot
- Send a voice note such as "I spent 200 on Zomato". The bot transcribes it, extracts the amount, category and description, creates the expense, and replies with a summary and the remaining budget.
- Only categories that already exist are matched. If nothing matches, the bot replies with what it heard instead of guessing.
- **Account linking:** a user generates a six digit code on the Telegram page and sends `/link CODE` to the bot. Codes expire after 10 minutes and work once.
- **Charging a dependent:** a guardian can say a dependent's name in the voice note ("Kid2 spent 100 on snacks") and the expense is charged to that dependent. Dependents can also link their own Telegram account.
- The reply shows the budget used for the category, or the pocket money left when the expense belongs to a dependent.

## 3. Architecture

```
                 +-----------------------------+
                 |   Telegram user (voice)     |
                 +--------------+--------------+
                                | webhook POST (secret header)
                                v
                 +-----------------------------+
                 |   ngrok tunnel (dev)        |
                 +--------------+--------------+
                                |
                                v
+----------------+  REST   +------------------------------------+
| Vue 3 SPA      +-------->+ Frappe backend (Python)            |
| (Frappe UI)    | session | - api.py          endpoints        |
+----------------+ + CSRF  | - telegram.py     webhook + AI     |
                           | - permissions.py  ownership rules  |
                           | - doctype/*       domain logic     |
                           +-----------------+------------------+
                                             |
                       +---------------------+---------------------+
                       v                                           v
        +-----------------------------+          +-----------------------------+
        | Frappe ORM and MariaDB      |          | Google Gemini API           |
        | Expense, Budget, Dependent, |          | - audio transcription       |
        | Pocket Money Allocation,    |          | - expense extraction (JSON) |
        | Savings Entry, Category     |          +-----------------------------+
        +-----------------------------+
```

**Telegram flow:** the webhook verifies the secret header and queues a background job, so Telegram gets an immediate response. The job looks up the user by chat ID, downloads the voice file, transcribes it, extracts the expense as JSON using the user's existing categories, creates the expense through the shared `create_expense` function, and replies with a summary.

**Web flow:** the Vue app calls whitelisted methods under `expense_manager.api.*`, authenticated with the Frappe session cookie and CSRF token. Individuals see the dashboard, budgets and dependents pages. A dependent is routed to the portal, decided by `get_profile`.

**Access control:** the `Individual` role has Desk access. The `Dependent` role has none. Permission query conditions limit every DocType to its owner's records, so a dependent only reads their own data and an individual reads their own and their dependents'.

### Telegram Bot Message-Handling Flow

```mermaid
flowchart TD
    A["Telegram sends an update<br/>POST /api/method/expense_manager.telegram.webhook"] --> B{"Secret header<br/>matches?"}
    B -- No --> B1["403 Forbidden"]
    B -- Yes --> C["Queue a background job<br/>and return 200 to Telegram"]
    C --> D{"/link or /start<br/>with a code?"}
    D -- Yes --> E{"Code valid and<br/>not expired?"}
    E -- No --> E1["Reply: invalid or expired code"]
    E -- Yes --> E2["Consume the code and link<br/>the chat ID to the user"] --> E3["Reply: Linked to the user"]
    D -- No --> F{"Chat ID linked<br/>to a user?"}
    F -- No --> F1["Reply: generate a code on<br/>the Telegram page"]
    F -- Yes --> G["Continue as the linked user"]
    G --> H{"Voice note?"}
    H -- No --> H1["Reply: send a voice note"]
    H -- Yes --> I["Download the audio from Telegram"]
    I --> J["Transcribe with Gemini"]
    J --> K["Extract amount, category, description<br/>and person with Gemini"]
    K --> L{"Amount and category<br/>found?"}
    L -- No --> L1["Reply with what was heard,<br/>no expense is created"]
    L -- Yes --> M["Choose who pays: the named<br/>dependent or the sender"]
    M --> N{"Category allowed<br/>for that person?"}
    N -- No --> N1["Reply: category not available"]
    N -- Yes --> O["Create the expense<br/>validation, budget check, alert"]
    O --> P["Reply with a summary:<br/>budget used or pocket money left"]
```

| Situation | What the bot does |
| --- | --- |
| Request without the correct secret | Rejects it with `403` and does nothing else |
| `/link CODE` with a valid code | Links the chat to the account, then confirms. The code cannot be used again |
| `/link CODE` with a wrong or expired code | Asks the user to generate a new one on the Telegram page |
| Message from an unlinked chat | Explains how to link the account |
| Text message from a linked chat | Reminds the user to send a voice note |
| Voice note with no clear amount or category | Replies with what it heard and creates nothing |
| Voice note naming a dependent | Charges the expense to that dependent. Their category switches and budgets apply |
| Category archived or switched off for the payer | Refuses with a message instead of guessing another category |
| Any failure while processing, such as an API timeout | Logs the error and replies "Could not process that voice note" |

### Project structure

```
expense_manager/
├── api.py                      Whitelisted endpoints for the frontend
├── telegram.py                 Webhook, transcription, extraction, replies
├── permissions.py              Ownership rules for each DocType
├── hooks.py                    Scheduler, permissions, routing, fixtures
├── fixtures/                   Roles and the telegram_chat_id field
├── patches/                    Fills in the Settings defaults on existing sites
├── expense_manager/
│   ├── factories.py            Helpers that create users, categories and dependents for tests
│   ├── monthly_record.py       Month and year checks shared by savings and pocket money
│   └── doctype/                Each folder has the schema, the controller and its tests
│       ├── expense_category/
│       ├── budget/
│       ├── expense/            Overspend check, shared expense creation
│       ├── dependent/          Pocket money balance and savings rollover
│       ├── dependent_blocked_category/
│       ├── pocket_money_allocation/
│       ├── savings_entry/
│       └── expense_manager_settings/
└── www/expense_manager.py      Page that serves the Vue app (the build adds expense_manager.html)
frontend/                       Vue 3 + Vite + Frappe UI source
```

## 4. Setup and Running Locally

### Prerequisites
A working Frappe v15 bench (Bench CLI, Python 3.12, MariaDB, Redis, Node.js 20+).

### 1. Install the app
```bash
bench get-app https://github.com/thokalayashwanth1/expense-manager --branch main
bench --site <your-site> install-app expense_manager
bench --site <your-site> migrate
```
The `Individual` and `Dependent` roles and the `telegram_chat_id` field on User are installed automatically as fixtures. Give your own user the `Individual` role, and add a few Expense Categories (for example Food, Travel, Shopping) in Desk if the list is empty.

### 2. Build the frontend

The frontend source is in `frontend/`: Vue 3 and TypeScript, created from the Frappe UI starter, using Frappe UI's desktop and mobile shells. The built files are not committed, so build after every install or update:

```bash
bench build --app expense_manager
```

The root `package.json` lets bench install and build the frontend. Node.js 20.19 or newer is required.

### 3. Configure credentials

Open **Expense Manager Settings**. The URLs, the model and the prompts come with defaults, so only the three secrets need to be filled in:

| Field | Value |
| --- | --- |
| `telegram_bot_token` | Token from @BotFather |
| `gemini_api_key` | Key from Google AI Studio |
| `webhook_secret` | Any random string of letters and numbers, for example from `openssl rand -hex 16` |
| `telegram_api_url`, `gemini_api_url`, `gemini_model` | Defaults point at Telegram and Gemini. Change them here, not in code |
| `transcription_prompt`, `extraction_prompt` | The instructions sent to Gemini. The extraction prompt is a template that receives the allowed categories and the dependents' names |

Secrets are stored in Password fields and never committed.

### 4. Connect the Telegram bot
Telegram needs a public HTTPS address. Start a tunnel and register the webhook:
```bash
ngrok http 8000
curl "https://api.telegram.org/bot<TOKEN>/setWebhook" \
  -d "url=<PUBLIC_URL>/api/method/expense_manager.telegram.webhook" \
  -d "secret_token=<WEBHOOK_SECRET>"
```
Then open the **Telegram** page in the app, generate a link code and send `/link CODE` to the bot. The secret in `setWebhook` must equal `webhook_secret` in the settings, otherwise the webhook returns `403`.

### 5. Open the app
Visit `/expense_manager`. Individuals see the dashboard, budgets and dependents pages. Dependents are sent to their portal and have no Desk access.

## 5. API

| Endpoint | Purpose |
| --- | --- |
| `expense_manager.api.get_profile` | Current user, and the dependent record if they are one |
| `expense_manager.api.get_expense_report` | Totals by person and category for a week or month |
| `expense_manager.api.get_budget_status` | This month's budgets with amount spent |
| `expense_manager.api.set_budget` | Create or update this month's budget for a category |
| `expense_manager.api.add_dependent` | Create a dependent and their login |
| `expense_manager.api.get_dependents` | Dependents with their pocket money balance |
| `expense_manager.api.set_pocket_money` | Set this month's allowance for a dependent |
| `expense_manager.api.add_expense` | Record an expense |
| `expense_manager.api.get_allowed_categories` | Enabled categories this user may spend on |
| `expense_manager.api.set_category_enabled` | Archive or restore a category |
| `expense_manager.api.set_dependent_categories` | Switch categories off for a dependent |
| `expense_manager.api.get_monthly_trend` | Monthly totals for the last six months |
| `expense_manager.api.generate_link_code` | One-time code for linking Telegram |
| `expense_manager.api.get_telegram_status` | Whether this user is linked, and the bot username |
| `expense_manager.api.unlink_telegram` | Remove the Telegram link |
| `...doctype.dependent.dependent.get_pocket_money_balance` | Allocated, spent, saved and remaining amounts |
| `...doctype.dependent.dependent.roll_over_to_savings` | Move the remaining balance into savings |
| `expense_manager.telegram.webhook` | Telegram webhook, protected by the secret header |

## 6. Design Notes

- **No raw SQL:** queries use `frappe.qb`, `frappe.get_list` and `frappe.db.get_value`.
- **One place for each rule:** month spend, expense creation, the family lookup and the pocket money balance each live in one function, shared by the web app, the Telegram bot and the scheduler.
- **Household budgets:** a dependent's spending counts toward the guardian's budget for that category, so one budget covers the whole family.
- **Two permission layers:** `permission_query_conditions` filter every list and `has_permission` hooks guard single records, so a link to another family's record is refused.
- **Idempotent rollover:** once a month is rolled over its balance is zero, so a repeat call, or the scheduler running twice, creates nothing.
- **Archive, not delete:** categories are switched off with an `enabled` flag, because expenses link to them. The check lives in the Expense validation, so every entry point obeys it.
- **Configuration over code:** the Telegram and Gemini URLs, the model and both prompts are fields in Expense Manager Settings, with defaults stored in the DocType.
- **Frappe utilities:** HTTP calls use `make_post_request`, JSON uses `frappe.parse_json`, and values go through `cstr` and `sbool`.
- **One AI vendor:** Gemini handles both transcription and extraction, so a single key covers the voice flow. The trainer approved Gemini in place of OpenAI or Claude.

## 7. Demo Video

**Watch the walkthrough:** [Demo video](https://drive.google.com/file/d/1GJviUwYsT6vjZ_NJoYwLUzheao0UCqVC/view?usp=sharing).

## 8. Screenshots

### Dashboard
KPI strip, overspend banner, quick add, category and person charts, and recent expenses.

![Dashboard](docs/screenshots/dashboard.png)

### Expenses
Every expense, newest first, with the person and source. Voice notes appear here within seconds.

![Expenses](docs/screenshots/expenses.png)

### Categories
Archive a category instead of deleting it, and restore it later.

![Categories](docs/screenshots/categories.png)

### Budgets
Monthly budget per category, shown in red when exceeded.

![Budgets](docs/screenshots/budgets.png)

### Dependents
Pocket money allocation, remaining balance, and per-dependent category switches.

![Dependents](docs/screenshots/dependents.png)

### Reports
Six month trend, breakdowns by category and person, budget utilisation, and CSV export.

![Reports](docs/screenshots/reports.png)

### Dependent portal

What a dependent sees: balance, add expense, recent spending, and rollover to savings.

![Dependent Portal](docs/screenshots/portal.png)

### Telegram account link
A one-time code generated in the app and sent to the bot as `/link CODE`.

![Telegram account link](docs/screenshots/telegramcode.png)

### Telegram voice capture
A voice note turned into an expense, with a budget summary in the reply.

![Telegram voice capture](docs/screenshots/telegram.png)

## 9. Tests

```bash
bench --site test.localhost set-config allow_tests true
bench --site test.localhost run-tests --app expense_manager
```

The tests run on a separate site and roll back after each case. They cover the overspend notification, blocked categories, monthly spend per category, the pocket money balance, a rollover that moves the balance once and a second call that does nothing, an overspent dependent rolling over nothing, isolation between two dependents, an individual seeing their dependents' expenses, an individual adding a dependent, and a dependent's spending counting toward the guardian's budget.

## 10. Known Limitations and Deferred Work

- **Voice only on Telegram:** the bot logs expenses from voice notes. Plain text messages get a reminder to send a voice note, and there are no chat commands such as balance or report yet.
- **Current month only:** budgets and pocket money are set for the current month, not for past or future months.
- **Gemini free tier:** the free quota can return timeouts or 503 errors at busy times. Each Gemini call is retried up to three times. If it still fails, the user gets a polite reply and can send the note again.
- **Ephemeral tunnel in development:** ngrok's free URLs can change on restart, so the webhook must be registered again.
- **No self-service signup:** accounts are created by an administrator, and dependents are created by an individual from the Dependents page.
- **Categories are shared:** every user sees the same list, and only an admin (System Manager) can archive or restore one.
- **Monthly re-entry:** budgets and pocket money apply to one month. Nothing carries forward, so they are set again each month.
- **No edit or delete for expenses:** an expense cannot be changed or removed in the app once saved. A budget is updated by setting the month's amount again.
- **Telegram hardening:** link codes have no attempt limit and resent updates are not de-duplicated. The bot token is masked before an error is saved to the Error Log.

## 11. License

MIT
