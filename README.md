<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="Operations Manager Agent: Find every subscription you pay for from one bank export, before the next one renews. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# Operations Manager: see every subscription before it renews

AI agent skill for any AI assistant or agent.

<h3>Find every subscription you pay for from one bank export, before the next one renews.</h3>

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.7.1" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/operations-manager-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="A captured run of find_subscriptions.py on an invented bank export: what repeats, a price that rose, one vendor paid twice and two charges to check." width="100%"></picture></p>

</div>

**Operations Manager Agent** is a free, open-source AI agent skill. It finds what you pay for from a bank export, keeps the accounts list true, warns before each renewal and offboards people the day they leave. It works in any AI assistant or agent that loads the open Agent Skills format, local agents included (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

## What it does

<h3>Paid twice or paid more</h3>

<img align="right" src="assets/row-1.svg" alt="Paid twice or paid more: a captured run" width="470">

It names a price that rose and two charges from one vendor that run side by side.

<br clear="all">

<h3>A blank or stale record is flagged</h3>

<img align="right" src="assets/row-2.svg" alt="A blank or stale record is flagged: a captured run" width="470">

A blank renewal date or a record nobody has checked for months is listed, so it cannot slip past.

<br clear="all">

<h3>One decision, with its last day</h3>

<img align="right" src="assets/row-3.svg" alt="One decision, with its last day: quoted from the worked example" width="470">

A money item arrives as one question that says what happens if nobody acts.

<br clear="all">

**What it won't do:** disk space and build machine cleanup (use the [Build Machine Steward Agent](https://github.com/bhaweshtibrewal/build-machine-steward-agent)) or incidents (use the [Site Reliability Engineer Agent](https://github.com/bhaweshtibrewal/site-reliability-engineer-agent)).

<details>
<summary><b>Everything it does, in full</b></summary>

### Your bank export knows what you pay for

Point it at a CSV from your bank or card. A small script finds what repeats, what got dearer, what is paid twice, what
stopped and which single charge is a yearly plan that will come back. It drafts your accounts list from that, every
row marked UNVERIFIED with its evidence. The picture at the top is a real run on the invented file in `examples/`.

The skill turns your coding agent into an operations manager for a small company. It:

1. Finds every repeating charge in a bank or card export and drafts the accounts list. With servers, it also runs a
   daily check: the reliability check ran, the backup ran, renewals due this week.
2. Reviews the accounts map each week and marks what cannot be confirmed.
3. Walks every renewal each month with a small renewals script and amounts from the finance ledger.
4. Runs a monthly access review and offboards people and agents the day they leave.
5. Runs vendor intake before anyone signs up for a new tool.
6. **Self-setup.** On first use it reads `.crew/profile.md` and `.crew/operations-manager-agent.md`, detects what it can and offers to save your answers after the first result (never a secret, never over your edits).

Disk cleanup goes to Build Machine Steward Agent. Endpoint health goes to Site Reliability Engineer Agent.

The references folder holds the daily check, the accounts map template, the access review, the renewals checklist
with the vendor intake form and one invented worked example. `scripts/renewals.py` prints what renews in the next N
days and can write an `.ics` calendar file. `scripts/find_subscriptions.py` reads the bank or card export.

</details>

<details>
<summary><b>Repeat the runs on this page</b></summary>

Every terminal on this page is a captured run of the files in this repo. Nothing in it was edited, long lines are only
wrapped. To repeat them:

```bash
git clone https://github.com/bhaweshtibrewal/operations-manager-agent
cd operations-manager-agent/examples
python3 -I ../skills/operations-manager-agent/scripts/find_subscriptions.py bank.csv --mail receipts.csv | head -12
python3 -I ../skills/operations-manager-agent/scripts/find_subscriptions.py bank.csv --mail receipts.csv | grep -E "RISE|TWICE"
python3 -I ../skills/operations-manager-agent/scripts/renewals.py accounts.csv --days 30 --today 2026-03-03 | grep -E "UNKNOWN|STALE"
```

</details>

## Quick install

```bash
npx skills add bhaweshtibrewal/operations-manager-agent
```

It works in any AI assistant or agent that loads the open Agent Skills format. The routes are under [Use it with](#use-it-with). Every install route is under [Install](#install).

## Use it over MCP

Load this agent, or the whole AI crew, into any AI assistant or agent that speaks MCP with the free local MCP server [bhaweshtibrewal-crew](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew).
It runs on your own machine and checks every file against the hub catalogue.

```bash
# this agent only
npx -y bhaweshtibrewal-crew --only operations-manager-agent
# the whole crew
npx -y bhaweshtibrewal-crew
```

Add the line as an MCP server in your assistant's settings. Setup lines for each kind of client are in the [MCP server README](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew#readme).

<details>
<summary><b>First run, how it works and the rules it follows</b></summary>

## First run

Install it and ask for a task. The first time, it looks for `.crew/profile.md` (facts every crew member shares) and
`.crew/operations-manager-agent.md` (this role's answers). If they are missing it uses its defaults, does the task and
then offers to save your answers, showing every line first. Say "reconfigure" later to change them. It never stores a secret (only the
name of an environment variable) and never overwrites a line you edited.

## How it works

1. The skill is one folder: `skills/operations-manager-agent/SKILL.md` plus 6 reference files that load only when a step needs them.
2. The agent loads it when a request matches the skill's description, or when it is asked for by name.
3. It follows the written workflow step by step and asks only for what is missing.
4. The skill is Markdown plus two standard-library Python scripts. They only read the CSV files you give
   them and write a new file when you name one. No binary, no background process and no account.

## Rules it follows

From `SKILL.md`, word for word:

- Read-only by default. You propose a cancellation or a removal and a person does it or says yes first.
- A charge proves that money left. It does not prove the plan, the owner or the notice period: open the invoice.
- Never mark a check green without seeing the result. Write "not checked, because ..." instead.
- Never print a secret, a card number or the payee of a private transfer. Key names only.
- Access is revoked on the day someone leaves. Never wait for the monthly review.
- Before any browser or account action, say which account and window you are in.

</details>

<details>
<summary><b>When to use it and example prompts</b></summary>

## When to use it

The skill loads when a request looks like one of these:

- "What are we paying for? Here is my bank export."
- "What renews in the next month?"
- "Audit our accounts list. What is out of date?"
- "A contractor left today. Offboard them."
- "Someone wants to sign up for a new tool. Run intake."
- "Run the monthly access review."
- "Run the morning health check."

## Example prompts

```text
Here is my bank export. What do we pay for and what should I cancel?
Run the daily operations check and list renewals due this week.
Run renewals.py on accounts.csv for the next 30 days and write a calendar file.
Run the monthly access review. Flag anything unused in 60 days.
Here is our accounts list. Mark every row you cannot confirm.
Our designer wants a new screenshot tool. Run vendor intake.
```

</details>

<details>
<summary><b>Use it with any AI assistant or agent</b></summary>

## Use it with

Operations Manager Agent is one folder in the open Agent Skills format (`skills/operations-manager-agent/SKILL.md`), so any AI assistant or agent that loads that format can use it as a skill. This repo's CI checks the format with the Agent Skills validator.

| Where you work | How to add it |
| --- | --- |
| A coding agent that loads skills | Copy `skills/operations-manager-agent/` into `.agents/skills/` in the project or `~/.agents/skills/` for every project, or into the skills folder your agent's docs name |
| An assistant with a plugin marketplace | `/plugin marketplace add bhaweshtibrewal/ai-agents` then `/plugin install operations-manager-agent@bhaweshtibrewal` |
| A chat assistant that takes skill uploads | Upload the folder, a `.zip` of it (ready on the [latest release](https://github.com/bhaweshtibrewal/operations-manager-agent/releases/latest)) or `SKILL.md` as a skill, with code execution on where it asks |
| A chat assistant without skills | Add `SKILL.md` to a project and ask it to follow the file |
| Any assistant that speaks MCP | Add `npx -y bhaweshtibrewal-crew --only operations-manager-agent` as an MCP server |
| A local agent on a local model | Copy the folder into the agent's skills folder, the same way as a coding agent |
| Any other agent | Point it at `AGENTS.md`, or paste `SKILL.md` into its instructions |

One copy into the shared `.agents/skills/` folder serves every agent that reads it:

```bash
git clone https://github.com/bhaweshtibrewal/operations-manager-agent
mkdir -p ~/.agents/skills && cp -R operations-manager-agent/skills/operations-manager-agent ~/.agents/skills/
```

Helper scripts run only where the agent can run code. Some hosted assistants give them no internet access.

</details>

<details>
<summary><b>FAQ</b></summary>

## FAQ

### What is Operations Manager Agent?

Operations Manager Agent is a free, open-source AI agent skill published as part of Bhawesh Tibrewal's AI Crew. It finds what you pay for from a bank export, keeps the accounts list true, warns before each renewal and offboards people the day they leave.

### Does Operations Manager Agent work with my AI assistant?

Yes. Operations Manager Agent is a skill in the open Agent Skills format, so any AI assistant or agent that loads `SKILL.md` folders can use it: coding agents, chat assistants that take skill uploads and local agents. One that does not load skills can follow `AGENTS.md`. Every route is under [Use it with](#use-it-with).

### Can Operations Manager Agent run with a local model?

Yes, through any local agent that loads skills. Copy the folder into `~/.agents/skills/` (or the folder that agent's docs name), then start the agent on a local model.

### How is Operations Manager Agent installed?

Run `npx skills add bhaweshtibrewal/operations-manager-agent`. The other routes are under [Install](#install): a plugin marketplace, a manual copy or `AGENTS.md`.

### Is Operations Manager Agent free?

Yes. It is licensed under Apache-2.0, so it can be used, changed and shared, in commercial work too.

</details>

<details>
<summary><b>Every install route</b></summary>

## Install

### 1. From the crew marketplace (all agents)

```text
/plugin marketplace add bhaweshtibrewal/ai-agents
/plugin install operations-manager-agent@bhaweshtibrewal
```

### 2. From this repo alone

```text
/plugin marketplace add bhaweshtibrewal/operations-manager-agent
/plugin install operations-manager-agent@operations-manager-agent
```

### 3. `npx skills add`

```bash
npx skills add bhaweshtibrewal/operations-manager-agent
```

### 4. Manual copy

```bash
git clone https://github.com/bhaweshtibrewal/operations-manager-agent
cp -R operations-manager-agent/skills/operations-manager-agent ~/.agents/skills/
```

For one project only, copy into `<project>/.agents/skills/` instead. An agent that reads skills from another folder names it in its docs.

### 5. Any other AI assistant or agent

Copy `skills/operations-manager-agent/` into `.agents/skills/` (one project) or `~/.agents/skills/` (all projects). The routes are
under [Use it with](#use-it-with). An agent that does not load skills can follow `AGENTS.md`.

Installer commands change between versions. If one fails, check it against your tool's docs.

</details>

<details>
<summary><b>Repo layout and checks</b></summary>

## Repo layout

```text
skills/operations-manager-agent/SKILL.md          the workflow (Agent Skills format)
skills/operations-manager-agent/scripts/find_subscriptions.py   repeating charges from a bank export
skills/operations-manager-agent/scripts/renewals.py   renewals due in N days, optional .ics
tests/                            standard-library tests (python3 -I tests/run_all.py)
AGENTS.md                         the same workflow for other agents
tools/check_repo.py               lint: leaks, ids, contact details, house style
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   single-plugin marketplace
.github/workflows/check.yml       CI: lint, skill format check, gitleaks
CHANGELOG.md                      release notes
assets/                           header, demo and social preview images
llms.txt                          a short map of this repo for coding agents
CITATION.cff                      how to cite this repo
.github/repo-meta.json            GitHub description and topics
```

## Checking the repo

```bash
export CHECK_BANNED_WORDS=path/to/banned-words.txt   # your own private list, one word per line, never committed
python3 tools/check_repo.py --generic   # --generic: the video-study checks (post ids, view counts, captions) are off
gitleaks detect --source .
pip install skills-ref && agentskills validate skills/operations-manager-agent   # the skills-ref package installs agentskills
```

In CI the word list comes from the `CHECK_BANNED_WORDS` repo secret (the words themselves, one per line) and the
allow list from the `CHECK_ALLOW_PATTERNS` repo secret (one pattern per line).

</details>

## Make this agent better

Did it get something wrong? You can help from your browser. No terminal and no setup.

- **Tell us what went wrong:** [open the form](https://github.com/bhaweshtibrewal/operations-manager-agent/issues/new?template=agent-got-it-wrong.yml&agent=Operations%20Manager%20Agent). It asks three things: what you asked, what came back and what you expected.
- **Fix the words yourself:** [open this agent's text](https://github.com/bhaweshtibrewal/operations-manager-agent/edit/main/skills/operations-manager-agent/SKILL.md), change it and press the green button. GitHub makes
  your own copy and the pull request.
- **Suggest an agent we do not have:** [open the form](https://github.com/bhaweshtibrewal/ai-agents/issues/new?template=request-an-agent.yml).

Every report gets an answer or a fix within 15 days. [How it works, in one page](https://github.com/bhaweshtibrewal/ai-agents/blob/main/CONTRIBUTING.md).

**Made better by:**

- [4onv](https://github.com/4onv): Bank exports with the German headings Datum, Beschreibung and Betrag are read ([pull request 1](https://github.com/bhaweshtibrewal/operations-manager-agent/pull/1))

## About the maker

Built by **Bhawesh Tibrewal**, an AI entrepreneur helping the world adapt to AI. His ventures:

- **[Xtarvrse](https://xtarvrse.com)**: starts and runs AI companies, one for each problem people face with AI.
- **[Quayutec](https://quayutec.com)**: one room where AI agents, tools and people work together.
- **[Xtarwall](https://xtarwall.com)**: agentic security for everything you ship.

Want help getting more from this skill, or a version tuned to your team? Connect with Bhawesh on
[LinkedIn](https://www.linkedin.com/in/bhaweshtibrewal), [GitHub](https://github.com/bhaweshtibrewal) or
[bhaweshtibrewal.com](https://bhaweshtibrewal.com).

## Licence

Apache License 2.0. See `LICENSE` and `NOTICE`. To cite this repo, use `CITATION.cff`.

Operations Manager Agent, Copyright 2026 Bhawesh Tibrewal.

> **See every agent in Bhawesh Tibrewal's AI Crew:** [the crew hub](https://github.com/bhaweshtibrewal/ai-agents) · [the website with every agent](https://bhaweshtibrewal.com/ai-agents/)
