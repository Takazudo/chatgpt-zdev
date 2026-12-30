# zudo-dev-flow

A personal ChatGPT plugin for repository-grounded development planning in Chat, optional UI prototyping and issue sweeps, and a standalone implementation prompt for Codex, Claude Code, or Grok, locally or in the cloud. `zdev` is the sole planning facade.

## Use

- `zdev for https://github.com/owner/repo: <goal>` plans the work and returns a copyable implementation prompt.
- `zdev -dots ...` prepares a Codex Cloud plan in this chat, shows the flow in Mermaid and supplies every direct implementation and review prompt, including dependencies. The user's Dot coordinates execution. Preparation alone sends nothing.
- `zdev -dots -delegate ...` shows the same plan first, then sends the intended Dot a verified private ChatGPT conversation URL in Chrome. Check the revision and prompt manifest with the Dot. Send missing content privately if needed. Each worker checks its own input files. Add `-m` to request reviewed merges. Continuous work (`-a`), UI acceptance and separate release permissions remain independent. See [Dot coordination](skills/zdev/references/dots.md).
- `zdev -pr ...` iterates UI prototypes in Chat until the user accepts a direction, then plans and packages real artifacts when available.
- `zdev -is ...` sweeps the requested backlog with one bulk triage checkpoint. `-isask` interviews candidates, including postponed issues. If both appear, `-isask` wins.
- `zdev -m -is for https://github.com/zudolab/zudo-text` sweeps issues, and tells the later implementation session to merge only after complete implementation and verification under repository policy.
- `zdev -ccc ...` targets ordinary Claude Code Cloud; `zdev -cccp ...` targets its Project feature. Choose another environment or an allowed set using the flags below. The spaced spelling `- cccp` is normalized to `-cccp`.
- `zdev -a ...` requests an issue/PR sweep and repeated planning/development in any supported environment until a fresh sweep finds no actionable in-scope work. Routine bug fixes need no extra bulk approval; user decisions and other blockers stay recorded.
- `zdev -cccp -a -m for https://github.com/zudolab/zudo-text` combines a Project team, continuous development and conditional merge authorization. These three choices are independent: neither `-cccp` nor `-a` implies merge permission, and `-cccp` alone does not start a continuous sweep.
- `zdev -cowsl -a -m ...` continuously handles work that can be implemented and fully accepted in Codex local CLI on WSL. It excludes inseparable Mac-required tasks and conditionally merges only eligible work.
- `zdev -cccp -comac -a ...` allows Project or Codex local CLI on Mac. If mandatory Mac acceptance is required, select the Mac environment and its local subagents; the mere presence of Project in the candidate set does not add Project child-session instructions.
- `zdev -grmac ...` or `zdev -grwsl ...` targets Grok local CLI on Mac or WSL. It is intended for smaller daily development tasks, has no computer-use capability, and must verify acceptance through actually available tools.
- `zdev -grc ...` targets Grok bot cloud. For multiple coherent topics, prefer Grok Bot coordinating one separate dev session per topic, keeping the overall plan, dependencies, cross-topic decisions, review and integration with the stronger Bot. Do not default to one multi-topic dev session distributing topics to its subagents. Keep focused or tightly coupled work together and verify actual session facilities; no Project or desktop features are assumed.
- Grok execution uses supported non-Fast models by default to respect the user's token-usage constraint. The generated prompt explicitly prohibits Fast for the parent, subagents, reviewers and external workers (including Cursor), including automatic selection, retries and fallback. Only an explicit user exception for that task permits Fast; configured defaults do not. If a compliant model cannot be selected, report the blocker. Portable prompts preserve this policy conditionally for Grok execution.
- Every generated implementation prompt requires a terminal resource audit. It protects pre-existing/unfinished diffs, restores a safe local checkout, disposes only of verified dead workflow-owned worktrees and merged local branches, and keeps unmerged PR branches.

The ChatGPT planning session and every delegated helper use GitHub read-only. They prepare the prompt, proposed tracking structure and necessary artifacts without creating or changing issues, epics, labels, comments, branches, commits or PRs, closing or merging anything, or initiating GitHub-write approval requests. Explicit standalone GitHub management requests are separate from this planning facade.

## Generate editable H2D projects

The nine skills include [zslice](skills/zslice/SKILL.md), a direct, explicit command independent of planning. Run `zslice` with millimeter meshes and a [manifest](skills/zslice/references/manifest.md). The bundled Python CLI needs no external input template.

```bash
python3 skills/zslice/scripts/zslice.py build --manifest skills/zslice/fixtures/parts.json --out out
python3 skills/zslice/scripts/zslice.py verify --project out/Example.3mf
```

The example creates four plates covering five parts. Cases above 36 plates produce numbered projects. Check all files with `python3 skills/zslice/scripts/zslice.py verify-set --manifest skills/zslice/fixtures/parts.json --index out/index.json` using the same manifest as the build. Open `out/Plates.html` to inspect the top views. The ZIP includes the editable project, reports and reproducible sources. Add [Studio verification](skills/zslice/references/studio.md) for measured times, mass and toolpath checks. No physical print is authorized.

## Execution environments

| Flag | Execution environment |
| --- | --- |
| `-ccc` | Claude Code Cloud |
| `-cccp` | Claude Code Cloud using the Project feature |
| `-coc` | Codex Cloud |
| `-cowsl` | Codex local CLI on WSL |
| `-comac` | Codex local CLI on Mac |
| `-ccwsl` | Claude Code local CLI on WSL |
| `-ccmac` | Claude Code local CLI on Mac |
| `-grmac` | Grok local CLI on Mac (no computer use) |
| `-grwsl` | Grok local CLI on WSL (no computer use) |
| `-grc` | Grok bot cloud (Codex Cloud-like) |

With no environment flag or explicit prose constraint, choose from the task's implementation and acceptance requirements. If real Mac confirmation is mandatory, choose an appropriate Mac environment. If there is no host-specific requirement, keep the prompt portable and explicitly tell the user: **This prompt can run in any supported environment.** Expand the actual environment names in the standalone prompt; do not assume that another session knows this flag table or that the planning host is the requested destination.

One environment is a hard scope constraint. Include only work whose implementation and all required acceptance can finish there. A WSL-only plan excludes inseparable Mac-required work; do not start it and defer mandatory Mac acceptance. Record the original issue, unmet requirement and suitable environment, and continue compatible tasks. A useful portable slice can proceed only with its own complete acceptance criteria, while the larger original issue remains open.

Multiple flags form a deduplicated, unordered allowed set. Choose only within it and prefer one sufficient environment; the flags neither select the first or last entry nor require all candidates to run. Use different allowed hosts for independent tasks only when necessary, with explicit boundaries. If no task fits, report the empty compatible executable scope. Honor equivalent constraints in prose and never widen the set because another host happens to be available.

CI may satisfy legitimate repository gates, but it does not add an allowed execution environment or replace required native, physical or human evidence. An environment name is not proof that credentials, native tools or physical inputs are available. Record actual capability blockers separately from environment-excluded scope and unresolved decisions. See the shared [environment contract](skills/zdev/references/execution-environments.md).

## Continuous development and worker ownership

With `-a`, the brief supplies a repository-grounded first wave and a complete continuation procedure on all nine environments, including a local CLI working sequentially. The implementation session refreshes issues, PRs, recent merges and checks; plans the next ready batch; develops, reviews and verifies it; integrates only when authorized; then sweeps again. Newly found in-scope defects join the queue after the same environment and acceptance filter is reapplied. A merged PR is a checkpoint, not the end of the requested session. Existing issue bodies are checked against comments and current source so already-landed fixes are not reimplemented.

Keep genuine product/design decisions separate from access, platform, human-verification and CI/review blockers. Preserve `no-auto`, accepted UI and protected coordination. Continue independent work while a topic is held. An explicit `-isask` interview still wins, and `-pr` still requires UI acceptance; `-a` replaces only the ordinary bulk approval for already-requested routine fixes. Without `-m`, the loop leaves PRs and delivery issues open pending integration. Stop at a fresh sweep with no ready work, or a real external/session limit, and report the exact remaining state without claiming incomplete acceptance is delivered.

When Claude Code Cloud Project is the selected environment, its manager owns the queue, difficult decisions, review and integration, and children are Project child sessions. Apply that procedure only after selection, not because Project is one allowed candidate. Codex Cloud uses only the worker facilities actually exposed there. Grok bot cloud also uses only its actual available cloud facilities, with no assumed desktop, Project sessions, or computer-use tools. Its Bot coordinates coherent topics directly through separate dev sessions when supported. Independent topics may run in parallel; dependencies and shared-file edits run in order. Each session gets a bounded brief and returns verification evidence, while the Bot reviews the combined result. Continue the same ownership across waves and resumes; if separate sessions are unavailable, report that limit and let the Bot handle compatible bounded work sequentially when capable.

For a selected local CLI environment, child work means subagents. Prefer one coherent substantive topic per subagent, with a clear outcome, owned paths, dependencies and acceptance criteria. Let it investigate, plan, implement, self-review and run focused tests across the topic's related files or issues. Reuse the same subagent for follow-ups and corrections. Split only for independently completable outcomes, ownership or capability boundaries, or an unmanageably broad topic. The parent keeps the queue, cross-topic decisions, ownership coordination, integration, independent review and final acceptance. Serialize overlapping edits and follow the repository's worktree, commit and push rules. Without subagent support, the parent proceeds sequentially and the continuous loop still applies. For Grok local CLI, subagents are optional only if verified available; size work into smaller, unambiguous daily tasks with explicit checks. Grok CLI cannot operate the desktop through computer-use features, so tasks requiring inseparable GUI interaction/acceptance must be excluded or assigned to a separately allowed capable environment.

Use capable workers at the user's selected or configured model and effort. Opus at medium effort and Astra at low effort are examples of the intended worker capability, where available; they are not fixed model identifiers or permission to override configured settings. Discover supported capabilities, preserve chosen model and effort, respect cost and concurrency limits, and avoid artificial fan-out. Durable issue checkpoints retain the allowed environments, selected host, excluded tasks, SHAs, topic/worker/branch/PR mappings, results and next actions so the parent can resume without duplicate work.

## Final resource cleanup

The implementation agent audits each issue, PR, branch, worktree and diff it actually touched before its final report, and a continuous session reconciles resources at each completed wave. This is not a repo-wide aggressive cleanup: user changes, unmerged or held PR branches, protected integration refs and external worktrees are preserved. A local agent should not finish with an unintended task branch checked out or unexplained uncommitted changes. When it cannot restore a safe checkout or complete an applicable cleanup action, its final report names that exact state and blocker. See the [terminal cleanup contract](skills/zdev/references/resource-cleanup.md).

## Tracking during implementation

The generated prompt directs the separate implementation agent to establish tracking after inspecting the repository and before changing implementation code. A focused task uses one tracker; a larger plan uses an epic and linked sub-issues. Reuse matching open records and PRs, and create only what is missing. Put accepted requirements, decisions, dependencies, acceptance criteria and verification plans in the issues so another session can resume from them.

Use the issues as the development notebook: record meaningful findings, decisions, progress, checks with observed results and relevant revisions, PR links, blockers and next actions. The prompt authorizes the requested in-scope issue operations without an additional generic confirmation step; actual access controls and repository policy still apply. If an issue write is unavailable, preserve the proposed content, report the precise blocker and continue independent authorized work.

All flag combinations become ordinary instructions in the final prompt. `-m`/`--merge` means the author wants the merge completed after development, not just a merge-ready PR. Merge after required review, approvals and current-head checks pass, even when the repository's existing automation updates published websites or services on merge. Inspect and disclose those effects; do not skip or reconfirm the merge solely for them. Report integration and automatic deployment results separately. Without `-m` or an equally explicit merge instruction, do not infer merge intent: leave the implementation PR and delivery issues open pending integration, with honest status notes. Close completed children after verified integration and the parent only when its whole accepted scope is complete. Preserve incomplete original issues, unrelated work, actual permissions and higher-priority safety requirements. Separate deployment commands, releases, manual plugin publication and deployment/security setting changes need their own authorization.

## Standalone handoff

The handoff contains actual repository/issue/PR URLs, the complete accepted scope, dependency order, artifact references, verification evidence and lifecycle instructions. It uses no plugin names, app links, private skill invocations, raw planning flags or planning-Chat permission instructions. The implementing agent needs only the prompt, accessible repository and identified inputs; it does not need this plugin or the source Chat.

Keep the complete prompt in Chat for copying. With Codex Cloud (`-coc`), save real handoff files to private ChatGPT Library and include the filename, Library ID, byte count, SHA-256, and required entries. The receiving workspace must materialize and verify the ZIP before development starts. If it cannot, stop and report the missing resource. If there are useful additional files, such as prototype source, assets, fixtures or screenshots, provide Chat downloads or a validated ZIP when available. Do not attempt to save to Dropbox, create folders there or ask about saving until the user explicitly requests Dropbox storage. This applies both during prototype iterations and at the final handoff. If asked to save only the final ZIP, save only that ZIP and report its actual path and status. Flag exact missing files or receiving-environment access blockers when they matter.

`zstatus` and `zwatch` remain independent connected-computer observation skills.

`zkicadactions` plans and reviews KiCad native verification on pinned GitHub Actions: artifact-only workflow rules, owned-container cleanup, separate authorities, and receipt review where UNKNOWN is never PASS. Its bundled offline checkers (`check_receipt.py`, `lint_workflow.py`) never dispatch or start KiCad, and its Codex Cloud prompt template carries the same limits. It never dispatches, publishes, merges, adopts outputs, edits CAD or starts manufacturing.

## Explicit fleet updates

[Zfullbump](skills/zfullbump/SKILL.md) requires a direct run command and the private `skills/zfullbump/references/fleet.md` supplied by the originating chat in the installed package. The public ZIP omits it and the skill stops without it. Mentions, installation and ordinary bump requests never trigger the workflow.

- `zfullbump` selects `zudo` for published dependency updates.
- `zfullbump audit` selects only audits and remediation. `zfullbump is` pairs a bounded issue sweep with zudo.
- Audit leaves dependency majors to agent judgment. Explicitly request extra migration and regression work with `zfullbump audit major も頑張って`. Confirm the effort per target.
- Combine modes in any order, for example `zfullbump -audit --is` excludes zudo. Each mode accepts zero, one or two leading dashes.

Chat refreshes the inventory and asks for confirmation of the displayed list, icons choice, effects and modes. Opt in to extras individually. Changes require renewed confirmation. Only after approval does Chat prepare the full plan and deliver it privately to the intended Dot. Execution is Dots-only with independent review and CI. Project patch/minor releases require explicit permission. Dependency majors never grant project major releases.

The installed companion declares the inventory size. Chat checks counts, unique identities and exact inclusions and exclusions. Archived and excluded repositories stay read-only. Confirm one-off corrections with paths, effects and tests for each affected consumer. They expire after the run.

During an approved bump, the Dot can report verified package findings within separately confirmed issue permissions. It checks for duplicates and uses synthetic examples. Naming a consumer requires explicit owner approval for that report and destination. Issue permission never authorizes upstream code changes.

## Source validation and packaging

```bash
python3 scripts/validate.py
python3 -m unittest discover -s scripts -p 'test_*.py'
python3 scripts/package.py  # dist/z-dev-flow.zip, or pass --output PATH
```

See [acceptance cases](docs/acceptance-cases.md), [provenance](docs/provenance.md), and [release steps](docs/releasing.md). A source PR does not update the installed account plugin.

## Prevent accidental secret commits

This repository uses [Lefthook](https://lefthook.dev/) and
[Gitleaks](https://github.com/gitleaks/gitleaks) to stop accidental secrets
before they enter Git history. The pre-commit hook checks only staged changes
with Gitleaks and rejects filenames commonly used for credentials even if
they were force-added despite `.gitignore`.

On macOS (run once for each clone):

```bash
brew install lefthook gitleaks
lefthook install
```

On WSL/Linux, install both tools using their official install instructions,
then run `lefthook install`. Make sure both `lefthook` and `gitleaks` are
available on `PATH` **in the environment where you commit**. The hook fails
closed if Gitleaks is missing. Changes to `lefthook.yml` take effect without
reinstalling the hook.

Useful commands:

```bash
python3 scripts/check_sensitive_paths.py --staged
gitleaks git --staged --redact --no-banner .
python3 -m unittest discover -s scripts -p 'test_*.py'
```

GitHub Actions also checks tracked sensitive paths and scans Git changes on
pushes and pull requests, including cloud-created commits that do not run local
hooks. Local Git hooks can be bypassed (for example with `--no-verify`) and
CI checks are not mandatory unless the repository's branch protection or
ruleset requires them. For maximum protection, require the secret-scan check
before merging. Do not commit real secrets even temporarily: deleting them in
a later commit does not remove them from Git history. If a real credential
gets committed, revoke or rotate it.
