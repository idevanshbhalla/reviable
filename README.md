# Reviable

**Finds customers who said "not now" and can now say yes.**

Sales teams lose people for a reason: the fee was too high, or the schedule did
not fit. Later the offer changes, but nobody remembers who to call. Reviable
remembers why each customer was blocked, checks again when an offer changes, and
shows who can move forward, with proof.

![The Reviable screen](docs/screen.png)

## What it does

- **Alerts with proof:** "Fee is 38,000, customer wanted 40,000 or less."
- **What-if:** see who would come back after a fee cut, before you make it.
- **AI reads notes:** a short sales note becomes customer needs, with the exact words
  as proof. A person confirms them before anything is saved.
- **A person decides:** every alert is approved or dismissed by someone.
- **No repeat alerts:** loading the same file twice does not alert twice.
- **Any industry:** fields and labels live in one settings file, not in the code.

## Run it

You need Docker.

```bash
docker compose up -d --build --wait
docker compose exec app reviable load data/offers_old.csv
docker compose exec app reviable load data/offers_new.csv
```

To read notes with AI, start the AI too. It is a free model that runs on your own
computer, so there is no account or key. The first start downloads about 1.6 GB.

```bash
docker compose --profile ai up -d --build --wait
```

Open http://localhost:8080. The API page is at http://localhost:8080/api/docs.

## How it works

```text
spreadsheet -> clean -> check the rules -> compare with last time -> alert -> person decides
```

| Folder | Job |
|---|---|
| `src/reviable/domain` | The rules. No database, no web |
| `src/reviable/application` | The steps, such as checking everyone after a change |
| `src/reviable/adapters` | Spreadsheets, industry settings, PostgreSQL and the AI |
| `src/reviable/api` | The web API |
| `web` | The screen (React and TypeScript) |

## Choices I made

- **Rules decide, not AI.** The same input always gives the same answer, and
  every answer can be explained.
- **AI only reads.** Every finding must quote the note, code checks the quote, and
  the AI cannot save or approve anything.
- **Missing is not "no".** If a fact is unknown, Reviable says so and does not guess.
- **The database blocks duplicates.** It refuses two open alerts for the same
  customer and offer.

## Not done yet

- The AI still makes mistakes, mostly small extra guesses. A full test set comes next.
- There is no login, so run it only on your own computer.
- Customers are matched by name. Real use needs the CRM's customer ID.

All names and data in this repository are fictional.

## Tests

```bash
docker compose up -d --wait db
uv run pytest
```