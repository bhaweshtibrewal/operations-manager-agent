# Changelog

All notable changes to Operations manager are listed here. Versions follow semantic versioning.

## v0.7.2

**Run `find_subscriptions.py` again if your export has no minus signs and says debit or credit in words. Do the same if you gave it two exports that end on different days. The yearly total was wrong in both cases.**

- Fixed: in an export without minus signs money that came in was added to the costs. CR or Credit behind the amount now counts, as does a column such as Type, Dr/Cr or Soll/Haben.
- Fixed: with two exports the plans on the card whose export ended first were called stopped and left out of the yearly total. Each file is now judged up to its own last day. A note names the file that ends early.
- Fixed: 1Password, Auth0 and other names with a digit in them were dropped without a word.
- Fixed: names with accents were cut in pieces or dropped.
- New line `LEFT OUT`: it counts the charges that have no name the script can show, for example only numbers or another alphabet.
- Fixed: `renewals.py --ics` with a folder that does not exist ended in an error text of Python. It says now that it cannot write there.

## v0.7.1

- The public text no longer names specific AI tools: it says any AI assistant or agent.

## v0.7.0

- Bank exports with the German headings Datum, Beschreibung and Betrag are read. Thanks to 4onv, pull request 1.
- New: the headings Buchungstag, Buchungsdatum, Buchung, Valutadatum, Wertstellung, Verwendungszweck, Buchungstext, Umsatz, Betrag (EUR) and Währung are read.
- Fixed: in an export with German text the name of a person could be printed next to MIETE, GEHALT, LOHN, DAUERAUFTRAG or ÜBERWEISUNG. These lines are only counted now, also when the bank writes the word in a column of its own such as Buchungstext. A bank with words of its own can still show a name.
- Fixed: euro and dollar went into one total when the currency stood only in the amount or its heading. Each currency has its own total now. Single charges and the draft list name their currency when the file has one.
- Fixed: `-1.200` was read as 1.20. It is 1,200 now, unless the file writes its decimals with a dot elsewhere or the currency has three decimals.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.6.3

- The page has a new title: "Operations Manager: see every subscription before it renews". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.6.2

**If your export writes amounts as `Rs. 500`, run `find_subscriptions.py` again: the yearly total was far too low. If you made a calendar file from a list somebody else filled in, look through it for events you do not know.**

- Fixed: `Rs. 500` was read as 0.50 and `Rs. 1,200.00` was not read. The dot of a currency word is no longer taken for a decimal point.
- Fixed: the name of a person you paid could be printed when the bank writes FASTER PAYMENT, FPS, SEPA, BACS, PAYMENT TO, STANDING, BIZUM, PIX or ETRANSFER. These lines are only counted now. Direct debits are still listed, because plans are paid that way. A bank with words of its own can still show a name.
- Fixed: `renewals.py --ics` wrote over any file with that name, also over the accounts list. It now stops, so give a new name each month.
- Fixed: a line break in a service name could add an event of its own to the calendar file.
- Fixed: a row without a service name was left out without a word. It is now listed by its line number.

## v0.6.1

- Fixed: a yearly domain, hosting or certificate charge under 20 was dropped without a word. It is now listed at any price, and several domains at one seller are listed one by one.
- Fixed: single charges the script does not list are counted in a `LEFT OUT` line, with the way to see them. If you ran an earlier version, run it once more on the same export and look for domains.

## v0.6.0

- New: `find_subscriptions.py` reads a bank or card export and finds each repeating charge, the next date, a price that rose, two charges from one vendor, a charge that stopped and a yearly plan seen once. It drafts the accounts list with every row UNVERIFIED and its evidence.
- New: `references/find-every-subscription.md`, with the mail searches, the places a bank file cannot show and the cancel wording.
- `renewals.py` lists a row that was never checked, says when a date cannot be read, sets an alarm seven days before each renewal and keeps the same calendar ids on every run, so a second import makes no doubles.
- The path for one founder comes first. `SKILL.md` is shorter and gives a result before it asks questions. The worked example is a founder's first run.

## v0.5.0

- The worked example is corrected: what it says now follows from its own numbers and sources.
- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.4.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.3.0

- `renewals.py` no longer prints a Python warning about an escape.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- `examples/`: the input files of the runs in the README, so you can repeat them.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `operations-manager-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
