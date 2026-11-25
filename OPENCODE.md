# opencode on the shared computer (set up by PM, 2026-11-25)

- Installed once: `opencode` 1.19.6 (`/home/box/.opencode/bin/opencode`, also on PATH via ~/.bashrc). Do not reinstall.
- No API key or account is configured. Use only the free `opencode/*-free` models (`opencode models` lists them). Riccardo (2026-11-25): no paid providers, free models only. Do not add credentials.
- Model (Riccardo, 2026-11-25): `opencode/deepseek-v4.1-flash-free` is the configured default in `~/.config/opencode/opencode.json`, so you can leave out `-m`. Switch to another free model only when DeepSeek is unavailable, and say so in your report.
- How to run: `cd <repo or scratch dir> && opencode run -m opencode/deepseek-v4.1-flash-free "<task>"`
- What it's for: mechanical, well-specified work such as boilerplate, renames, test scaffolding, build fixes, and scripts. Give it a precise brief with file paths and the exact check to run.
- Rules:
  - You still own the result. Read the diff and run the tests yourself before reporting.
  - The PM's review bar is unchanged, and "opencode said it passes" is not evidence.
  - Work in your scratch dir or on uncommitted changes only. Never let it commit, push, or touch history.
  - Don't feed it audio, credentials, or anything licence-restricted. Free hosted models may log prompts.
  - One opencode run per agent at a time. Keep the same task sequencing as before.
- Wait rule (Riccardo, 2026-11-25, updated 22:30): wait up to 10 minutes for the first output, check every 2 minutes, and after the first output allow at most 5 minutes with no new output. Use `/home/box/.opencode/bin/oc-run "<task>"`, which enforces this (it wraps `opencode run`, and extra args like `--continue` pass through). If you run it in the background, check on it every 2 minutes, not more often. Do not use `timeout` or a private wrapper.
- If opencode has problems, work around them and keep using it. In this order: rerun with `--continue`, split the brief into smaller pieces, retry DeepSeek, then try one other free model. Only do the work yourself if all of that fails, and say which parts in your report.
