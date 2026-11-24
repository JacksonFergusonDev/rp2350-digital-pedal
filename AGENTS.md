## Git workflow

- Commit and push directly to `origin/main` by default for a single, self-contained change, such as a doc update or a small firmware fix. Check the pull request criteria below before choosing this path.
- Commit completed, coherent changes autonomously using conventional commit messages (`feat(audio): …`, `fix(codec): …`, `docs(analog): …`, `chore: …`). The commit-msg hook validates them.
- Push after each coherent milestone and before ending a development session. The pre-push hook runs during `git push`.
- Never force-push, rewrite published Git history, delete remote branches, or perform destructive repository operations.
- Never bypass Git hooks, disable CI, remove failing tests, or weaken verification to make changes pass.
- [PROGRESS.md](PROGRESS.md) is the maintainer handoff, not a log. Update it only when current work, unresolved issues or next steps change, or at a milestone. Keep longer plans and design decisions in `engineering/` and link to them from the [engineering index](engineering/README.md).

### When to use a pull request

- Use a PR when the change needs verification on a GitHub Actions runner beyond what the local hooks cover. Confirm the checks passed for the latest revision before merging to `main`.
- Prefer a PR when you expect several rounds of iteration, such as bringing up a new peripheral or tuning an effect. Keep the intermediate commits on the branch and squash-merge the finished work into `main` as one conventional commit.
- Use a PR when the change needs a lasting explanation beyond a commit message: the problem, why you chose the approach, and how you verified it. Document any invariants the change affects, such as pin assignments, the audio block size or the codec configuration.
- Use a PR when the diff is large or the work is complex, even if it has a single goal.

## Verification

- Run `prek install` in a new checkout or when hooks are missing.
- Let normal `git commit` and `git push` run the checks selected by `.pre-commit-config.yaml`. Pre-commit runs formatters and quick checks, commit-msg validates the message, and pre-push runs slower checks.
- If a hook fails, fix the cause and retry the Git command. If a hook edits files, review and stage the intended edits before retrying the commit.
- Claim hardware behavior (noise floor, headroom, latency, current draw) only when it was measured on real hardware, and say which: breadboard prototype or a named PCB revision. Otherwise label numbers as calculated or datasheet values.

## Repository layout

- `engineering/` holds contributor references and the evidence behind decisions: `decisions/` for choices and the reasoning behind them, maintained references (such as the analog front end) at the top level.
- `docs/` is reserved for build and user guides once there is something to build or use.
- `firmware/` (C++ on the Pico SDK) and `hardware/` (KiCad) arrive with the first firmware and schematic work. `scripts/` holds Python development scripts as a uv project (`scripts/pyproject.toml`, ruff, mypy strict, pytest), checked by the hooks.
- Keep effect DSP code portable C++ with no Pico SDK calls, so effects can move to other hardware (such as a Daisy Seed) by swapping the hardware layer.

## Engineering decisions

- Record every major engineering decision (a part choice, a design approach, a plan change, a pin map) in its own file in `engineering/decisions/`, and list it in the [engineering index](engineering/README.md). Commit the record with the change it explains.
- Shape each record like the existing ones: a status line with the date, what the design needs, the options considered, the evidence (datasheet document number and section, or the calculation), the decision, and open items.
- Keep the reasoning in the record. Reference docs such as the analog front end, and PROGRESS.md, link to it instead of repeating it.
- When a decision replaces an earlier one, say so in the new record and update the older docs to point at it.

## Licensing

- Code (`firmware/`, `scripts/`) is GPL-3.0-or-later, hardware design files (`hardware/`) are CERN-OHL-S-2.0, and documentation and images are CC-BY-SA-4.0. The texts are in `LICENSES/`, and the README's License section explains the split.
- Start each new source file with an SPDX header, such as `// SPDX-License-Identifier: GPL-3.0-or-later` in C++ or `# SPDX-License-Identifier: GPL-3.0-or-later` in Python. KiCad files carry `SPDX-License-Identifier: CERN-OHL-S-2.0` in the schematic and PCB title block comments.
- Check the license before adapting code from another project. GPL-3.0-compatible licenses (MIT, BSD, zlib, Apache-2.0, GPL-3.0) are fine: keep their copyright notices and cite the source in a comment. Don't copy code under incompatible or unclear licenses (GPL-2.0-only, non-commercial, or no license).

## Writing conventions

- Never hard-wrap Markdown. Write each paragraph and list item as a single line and let the editor soft-wrap. rumdl enforces this (`.rumdl.toml`) and its pre-commit hook joins wrapped lines automatically.
- Write for first-time readers: lead with the answer, say "you", and use no em dashes in prose.
- Quote prices in CAD. Label prices from USD sources as US$.
- Cite datasheets (document number and section or table) for codec, regulator and MCU facts, and link performance claims to the measurement or calculation behind them.
- This repository is public. Credit PCBWay where their sponsorship applies, but never commit sponsor contact details or private correspondence.
