# correlation-driven-marketing-strategy

An Agent Skill that analyses advertising campaigns, based on YashKarle's "Correlation Matrix Based Marketing Strategy" research. (c) 2026 YashKarle. See LICENSE.txt.

## Install
Copy this folder, keeping its name, into your agent's skills directory:
- Claude Code: `~/.claude/skills/` (all projects) or `.claude/skills/` (one project)
- Claude apps: upload the packaged `.skill` file where you manage skills, if your plan and organization allow it
- Other Agent Skills clients: their skills directory

## Activate
It loads when a request matches the description, for example "Why do my ads get clicks but no sales?". You can also name the skill.

## Use
Attach a CSV with any of: channel, budget or spend, impressions, clicks, conversions, revenue, margin_rate, ctr, conversion_rate, cpc, roi. Add targets and margin if you have them. The script also runs alone:

    python3 scripts/analyze_campaigns.py data.csv --margin 0.4
    python3 scripts/analyze_campaigns.py --matrix matrix.csv --n 500
    python3 scripts/analyze_campaigns.py --sample-size 0.02 0.025

## Test
    python3 -m unittest discover -s tests

`tests/scenarios.md` lists the prompts and expected behaviour for agent-level testing.

## Layout
`SKILL.md` rules and routing; `workflows/` four procedures; `references/` statistics, methods, research findings; `assets/` report template; `scripts/` analysis.

## Limitations
- Reference findings come from one dataset with no reported sample size or provenance, and may reflect metric arithmetic (see `references/research-findings.md`).
- Observational analysis cannot establish causes.
- p-values and intervals are Fisher z approximations and assume independent rows.
- No attribution, media-mix, incrementality or forecasting models.
- Sample-size thresholds are rules of thumb.
- CSV only; export spreadsheets first. Numbers may use thousands commas; decimal commas are not supported.
- This folder contains unpublished research. Check before sharing it.
