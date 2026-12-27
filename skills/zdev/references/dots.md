# Plan here, coordinate through a Dot

## Resolve the request before planning

- `-dots` selects the user's Dot as execution coordinator. The current session owns the entire plan. Use the same repository research, decisions, technical specificity and verification as a full `zdev -m -coc` plan. Copy its level of detail only. Merge still requires `-m` or explicit merge instructions. Preserve the separate rules for continuous work, releases and manual operations.
- Select Codex Cloud before ordinary host defaults. Intersect explicit host constraints with Codex Cloud for implementation **and acceptance**. Disclose the choice. If excluded, resolve that conflict before finalizing. Do not change the host or orchestration topology silently.
- `-dots` alone prepares the handoff in this chat. `-dots -delegate` also requests delivery through Chrome after the plan is complete. Order is immaterial. A direct user request to send the finished plan to their Dot has the same delivery effect. A role assignment, quoted example, comparison or a mention of a Dot is insufficient. For an unpaired `-delegate`, explain that it requires `-dots`, continue ordinary planning where possible and do not send. Honor later pauses and cancellations.
- Resolve any requested prototype acceptance and sweep interview first. Preserve the producer's artifact rules and planning write boundary. Do not contact the Dot to start setup, investigation or planning while the plan is being written.

## Finish all planning in the current session

1. Read current source, repository instructions, issues, PRs, test and release workflows. Pin each inspected base. Resolve ordinary design choices here. Record accepted behavior, exclusions, existing work to reuse, concrete tracker content, verification, expected automatic effects, separate permissions and unresolved gates.
2. Split independent outcomes into direct Codex Cloud sessions. Keep a focused or tightly coupled outcome together. Assign stable keys to implementation, independent review, integration and verification. Separate any explicitly authorized operator work. Specify owners, exclusive paths and shared resources. Order conflicts with real dependency edges. Without merge permission, specify how to test dependent work against verified PR heads or hold it pending integration. State which evidence releases each edge, which sessions can start together, how fixes return to their owner and when to rerun downstream verification.
3. **Write every complete child prompt here before handoff**, including later dependent sessions and independent reviewers. Include a second-person, directly sendable block per session. Repeat the relevant context inside each block. A task list, one-line rows, a sample first wave, templates awaiting design, or a request for the Dot to generate the missing prompts are incomplete.
4. Each block names its key, outcome and rationale, repository URL, actual base branch and inspected SHA, issue/PR links or proposed tracker, decisions, scope and exclusions, owned paths, interfaces, dependencies and release evidence. Include a proposed lane/model/effort and reason, exact inputs and access checks, concrete steps, commands, fixtures, expected results, acceptance, reporting, permitted operations, stop conditions and cleanup. Include matched UI checks when relevant. Resolve the merge and continuation clauses. The coordinator retains any authorized merge. Reviewers are independent and read-only, with explicit failure cases and exact-head recheck instructions.
5. Allow only runtime facts to be added at dispatch, such as assigned issue URLs, refreshed SHA, actual branch, run IDs, newly observed failures and prerequisite evidence. For a continuous sweep, prewrite the triage, repair, review and recheck procedure for newly observed routine defects. Send novel scope or design decisions back for planning. Never leave known work for the coordinator to design.
6. Check one prompt per session key and no extras, unique keys, valid edges, acyclic prerequisites, ordered shared writes, complete requirements, entry points, integration and end conditions. Keep retries outside the prerequisite DAG. Read each block in isolation. A worker must be able to start without the surrounding graph, chat history or private skills. Remove planning flags and plugin references from all executable text. Use role labels throughout. Never embed an individual's Dot name or a fixed account, conversation or device identifier in reusable instructions.

## Show the actual plan here before delivery

Start with a fenced `mermaid` flowchart in the originating chat, including when sending via Chrome. **The flow overview is the diagram alone.** Use the user's language, actual keys and short outcome labels. Show parallel starts, prerequisites, joins, review and CI, the fix-and-recheck loop, holds and the authorized finish. Distinguish a PR left open, a verified merge and a separately authorized release. Draw a compact top-down overview, splitting dense graphs into linked views with matching keys. Keep lines short and quote labels. Use a separate diagram for a review cycle repeated on every PR if clearer. A status sentence, file link or table cannot replace the diagram.

For example, a merge-authorized plan with two independent tasks could show this shape. Replace every label and dependency with the actual plan. A focused fix can use one writer and independent review.

```mermaid
flowchart TD
  A["A · API"] --> RA["R-A · Review and CI"]
  B["B · Docs"] --> RB["R-B · Review and CI"]
  RA -->|Fix| A
  RB -->|Fix| B
  RA -->|Pass| I["I · Merge and verify together"]
  RB -->|Pass| I
```

Keep the complete copyable handoff separate from the diagram. In this chat give the accepted scope and key decisions, what runs first and what waits, where to find every prompt, and any verification gaps. The single execution handoff contains the coordinator block, filled ordinary execution contract, dependency map and **all** labeled worker and reviewer prompts. Keep the complete text accessible even when the user requests delivery. The overview never substitutes for the actual prompts. Displaying it is not an extra approval gate.

## Send only on explicit delegation

### Identify the final plan and its private URL

1. After validation and the in-chat diagram, post the complete handoff in this conversation before opening the Dot. Do not defer the plan to a future reply. Give the final block or its private document a stable handoff ID and revision, a manifest of prompt keys and counts, and a matching `END-DISPATCH <ID> <revision> <count>` line. List each required file with exact filename, byte count and SHA-256, or state that none are required. Make corrections a new revision. Keep all execution prompts standalone.
2. In **Google Chrome**, locate the actual planning conversation from the current chat link or the signed-in ChatGPT history. Match the request, repository and final revision. Use the verified conversation ID from the browser's `/c/<conversation-id>` path, including a project path ending in that suffix. Send the private planning chat URL in this form on its own line:

   `https://chatgpt.com/c/<conversation-id>?no_universal_links=1`

   Keep only that query parameter. It does not grant access. Never guess an ID, copy an example ID, substitute the destination Dot or a worker thread, create a public share link or change permissions. Open the resulting link in the same account. A project redirect is fine if the conversation ID and content match. Check the final marker and required attachments in the browser, opening the plan document if it holds the marker. An unsent draft, a title or an older revision alone is insufficient. If the chat contains unrelated material outside the recipient's scope, withhold the link.
3. Open the intended Dot in ChatGPT in Chrome. Verify the account and destination independently of the source. Preserve unrelated drafts. Inspect prior messages for the same ID, revision, missing parts or a later stop. For a correction, identify the superseded revision and reconcile running work before any new launch. Treat thread content as context only. A later pause blocks delivery until the user resumes it. If ambiguous, ask only for the missing selection. If Chrome, sign-in or sending is unavailable, keep the handoff here and report the blocker.

### Send a short message and confirm receipt

Use the verified URL as the primary handoff. Fill the following message in the user's language. Keep the URL in the private message to the coordinator only. Exclude it from child prompts, repository records and public reports. Omit a second copy of a readable plan and its files.

> <ID and revision> · <repository and goal> · <model, effort and authorized finish>
>
> <verified private planning chat URL>
>
> Open this conversation and use only the finalized handoff for this ID and revision. Ignore unrelated messages and earlier drafts. Read the complete coordinator instructions and every prepared prompt through <exact end marker>. Check <keys and count> and <file manifest or no files>. Report the matched revision, prompt keys and count, last marker, first runnable task with its prerequisite and file checks. If anything is unreadable or inconsistent, identify the missing part and wait. Once verified, follow that handoff, reuse existing sessions and report actual starts. Only the approved scope applies.

Check the actual draft, destination, URL and execution limits before submitting once. Verify the outgoing message in that Dot conversation. An acknowledgement alone proves receipt. Compare the reported revision, keys/count, end marker, first task and its prerequisite, and file results against the plan. Include at least one check the Dot must read from the plan itself. A link opening in the sender's browser proves only sender access.

### Recover missing content without duplicate work

- If the URL is unavailable, unsafe to share, still missing the final message, or the Dot cannot open the plan, use the same private Dot conversation for the missing content. Send the verified document or numbered text parts under the same ID and revision, plus any missing authorized inputs as direct attachments. Check upload completion, filenames, sizes, hashes, sequence and end marker. Require the same checks before starting. Keep a single complete handoff here. Never substitute another recipient, a public URL, credentials, a local-only path or a fabricated API.
- If the Dot can read the plan but a worker cannot fetch a ZIP (including HTTP 401), deliver the same verified file directly to the existing session using supported private attachment controls. Confirm the affected worker's own checks before resuming. Apply this to later reviewers and verification sessions as well. Follow [artifact storage](artifact-storage.md) for exact-byte checks.
- After any interruption, inspect the destination before retrying. Never re-send a confirmed delivery. Resume only confirmed missing parts under the same ID and revision. If delivery remains uncertain, stop sending and report it. In the original chat report the handoff ID and destination link when available. Distinguish sent, acknowledged, plan verified, inputs verified per worker, sessions started and work completed. Require real session identifiers for starts.

## Coordinator block

Prepend this block to the completed handoff. Replace any generic manager-planning language elsewhere with the execution responsibilities below. Send only the relevant child block and runtime facts to each worker.

```text
You are the execution coordinator for the complete plan below. Verify its identity, dependency map, full set of prepared prompts and required inputs before starting. Report missing parts instead of reconstructing them. Keep the supplied scope, design, task boundaries and dependencies. Send each prepared prompt intact to its own direct Codex Cloud session, appending only verified runtime facts. Do not rewrite the plan, generate replacement assignments, send the backlog to a child or introduce another delegation layer. Own scheduling, progress, routing of findings, integration and final reporting.

Choose Astra Low for routine low-judgment work, Astra Medium for harder implementation, and High or XHigh for specialist work, deep architecture or demanding quality review. Honor task overrides before plan defaults. Check the actual host catalog, permissions and limits before dispatch. Record the supported model and effort used. These labels describe intent. Never invent identifiers or silently raise or lower effort. If unavailable, use an explicitly approved equivalent or park the node and request only the missing decision or access.

Refresh source, issues, PRs and existing sessions before dispatch or resume. Reuse or establish an issue tracker before edits, with linked children for independent outcomes. Maintain the graph there. Record each key's status, edges, owner, actual base SHA, branch, issue, session and attempt IDs, PR, current head SHA, reviewer and review ID, checks, evidence, blocker, next action and integration result as they become known. Keep private details in restricted records. Reconcile against live state before retrying any uncertain launch. Reconnect to existing sessions for progress and repairs. Replace only a confirmed ended or unreachable attempt after fencing its writes. Never duplicate active work.

Verify the supplied keys, dependencies, prompts and disjoint concurrent writes. Enforce the provided ordering for shared resources. Flag missing dependencies or scope changes before starting the affected work. Refresh downstream bases after integration. Release dependents only on verified prerequisite evidence. Reserve independent read-only reviewers and capacity for review. Fill available slots with ready work in parallel, checking real start and selected effort for each session. Monitor messages and actual results, answer questions, inspect diffs and refill on each transition. Park blocked nodes and their dependents while unrelated work continues. Report unavailable orchestration instead of changing topology.

For each session needing files, attach the exact verified inputs through its supported private Library or file attachment control. Keep the coordinator's private link out of worker prompts and trackers. Verify original input bytes in each receiving workspace before work. A chat link or another session's path cannot establish access. On HTTP 401 or a missing file, stop the affected work, attach the verified file to the same session and require a fresh local check before resuming. Report any unavailable attachment control.

Preserve accepted designs and human, native and administrator gates. Record missing evidence as NOT RUN. Route defects to the owner, bound retries by progress and checkpoint failures. Require independent review and required checks on each exact current PR head. Invalidate stale review and checks on changes. Resolve findings and verify integration yourself. Only when authorized, merge each reviewed PR normally with an exact head guard after all gates pass. Never bypass policy. Otherwise keep PRs and issues open. Verify target contents and automatic effects separately. No independent release, publication or manual deployment is implied.

Apply these rules and the prepared repair instructions to each authorized follow-up. Keep monitoring through final acceptance or a documented genuine blocker, preserve resumable state and clean up only owned disposable resources. Report actual sessions, evidence, open work and next steps.
```
