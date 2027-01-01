# Codex Cloud execution and optional Dot delivery

## Resolve the request before planning

Use this contract whenever Codex Cloud is selected. Plan in the current Chat. With `-coc` alone return the finished plan without sending. Only an explicit `-coc -delegate` pair (either order) selects Codex Cloud from the allowed set and requests delivery. An unpaired delivery flag, quotation, example, incompatible hard constraint or obsolete host flag cannot authorize sending. Explain conflicts and continue safe planning. Honor later pauses and cancellations. Merge requires separate authorization such as `-m`. Preserve prototype acceptance, sweep interviews, continuous mode, release and manual operation boundaries. Never contact the Dot for planning. For a retired Dot orchestration request explain migration to `-coc` and require an explicit valid pair for delivery.

## Finish all planning in the current session

1. Inspect repository instructions, source, issues, PRs, tests and release workflows. Pin each base SHA. Resolve ordinary decisions, exclusions, accepted behavior, tracker content, automatic effects, gates and evidence.
2. Build a dependency graph with stable topic keys and acyclic prerequisites. Keep serial steps with one owner, including diagnosis, changes, tests, docs and fixes. Split only independent outcomes or substantial distinct topics. Order shared writes and specify the evidence releasing each edge. Without merge authority use verified PR heads for dependent checks or hold integration.
3. Write one standalone parent prompt containing the coordinator block below, filled execution contract, dependency map, and complete internal briefs for all known topics, later waves, independent review and integration. Include repository and base, rationale, owned paths, interfaces, inputs, concrete steps, commands, fixtures, expected results, UI checks when applicable, effort, permissions, stop conditions and cleanup. Include conditional recovery outside the normal graph. Check unique keys, complete coverage, ordered shared resources and achievable entry and finish conditions. Remove producer flags and private links from executable text.
4. Give the parent a plain-language copy of all edges, gates and recovery rules even if the diagram is unavailable. The Dot must never design assignments or schedule nodes.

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

Give the user the full copyable parent prompt separately, together with key decisions, first runnable topics, holds and verification gaps. Showing the diagram adds no approval gate.

## Send only on explicit delegation

### Identify the final plan and its private URL

1. After validation and the in-chat diagram, post the complete handoff in this conversation before opening the Dot. Do not defer the plan to a future reply. Give the final block or its private document a stable handoff ID and revision, a manifest of internal brief keys and counts, and a matching `END-DISPATCH <ID> <revision> <count>` line. List each required file with exact filename, byte count and SHA-256, or state that none are required. Make corrections a new revision. Keep the parent prompt standalone.
2. In **Google Chrome**, locate the actual planning conversation from the current chat link or the signed-in ChatGPT history. Match the request, repository and final revision. Use the verified conversation ID from the browser's `/c/<conversation-id>` path, including a project path ending in that suffix. Send the private planning chat URL in this form on its own line:

   `https://chatgpt.com/c/<conversation-id>?no_universal_links=1`

   Keep only that query parameter. It does not grant access. Never guess an ID, copy an example ID, substitute the destination Dot or a worker thread, create a public share link or change permissions. Open the resulting link in the same account. A project redirect is fine if the conversation ID and content match. Check the final marker and required attachments in the browser, opening the plan document if it holds the marker. An unsent draft, a title or an older revision alone is insufficient. If the chat contains unrelated material outside the recipient's scope, withhold the link.
3. Open the intended Dot in ChatGPT in Chrome. Verify the account and destination independently of the source. Preserve unrelated drafts. Inspect prior messages for the same ID, revision, missing parts or a later stop. For a correction, identify the superseded revision and reconcile running work before any new launch. Treat thread content as context only. A later pause blocks delivery until the user resumes it. If ambiguous, ask only for the missing selection. If Chrome, sign-in or sending is unavailable, keep the handoff here and report the blocker.

### Send a short message and confirm receipt

Use the verified URL as the primary handoff. Fill the following message in the user's language. Keep the URL in the private message to the Dot only. Exclude it from the parent prompt, internal briefs, repository records and public reports. Omit a second copy of a readable plan and its files.

> <ID and revision> · <repository and goal> · <model, effort and authorized finish>
>
> <verified private planning chat URL>
>
> Open this conversation and use only the finalized handoff for this ID and revision. Ignore unrelated messages and earlier drafts. Read the complete coordinator instructions and every internal brief through <exact end marker>. Check <keys and count> and <file manifest or no files>. Report the matched revision, internal brief keys and count, last marker, first runnable task with its prerequisite and file checks. If anything is unreadable or inconsistent, identify the missing part and wait. Once verified, forward the complete parent prompt unchanged with its inputs to exactly one Codex Cloud session. Reuse the existing parent for this ID. Verify and report its session ID and actual start. Never schedule topics, adjudicate intermediate steps, open additional Work sessions or manage replanning. Only the approved scope applies.

Check the actual draft, destination, URL and execution limits before submitting once. Verify the outgoing message in that Dot conversation. An acknowledgement alone proves receipt. Compare the reported revision, keys/count, end marker, first task and its prerequisite, and file results against the plan. Include at least one check the Dot must read from the plan itself. A link opening in the sender's browser proves only sender access.

### Recover missing content without duplicate work

- If the URL is unavailable, unsafe to share, still missing the final message, or the Dot cannot open the plan, use the same private Dot conversation for the missing content. Send the verified document or numbered text parts under the same ID and revision, plus any missing authorized inputs as direct attachments. Check upload completion, filenames, sizes, hashes, sequence and end marker. Require the same checks before starting. Keep a single complete handoff here. Never substitute another recipient, a public URL, credentials, a local-only path or a fabricated API.
- If the Dot can read the plan but a worker cannot fetch a ZIP (including HTTP 401), attach the verified file to the same session using supported private attachment controls. Confirm the affected worker's own checks before resuming. The parent checks access for internal reviewers too. Follow [artifact storage](artifact-storage.md) for exact-byte checks.
- After any interruption, inspect the destination before retrying. Never re-send a confirmed delivery. Resume only confirmed missing parts under the same ID and revision. If delivery remains uncertain, stop sending and report it. In the original chat report the handoff ID and destination link when available. Distinguish sent, acknowledged, plan verified, inputs verified per worker, parent started and work completed. Require real session identifiers for starts.

## Coordinator block

Prepend this to the completed Codex Cloud execution prompt. The delivery checklist above stays outside it.

```text
You are the execution coordinator inside one Codex Cloud session. Own the graph, issue tracking, decisions, integration, verification and final report. Use in-session subagents only. Never launch separate Work or Codex Cloud sessions or return scheduling to the messenger.

Refresh source, issues, PRs and active attempts before starting or resuming. Verify inputs in each receiving workspace before use. Reuse or establish tracking before edits. Record keys, dependencies, owner, status, base, branch, attempt, PR head, checks, findings, blockers and next action. Keep private details out of public records. Reconcile uncertain starts before retrying and fence obsolete writes.

Validate the graph and spawn topic subagents for ready independent work within actual capacity. Keep serial steps with one owner and reuse that owner for repairs. Serialize shared writes. Release dependents only on verified prerequisite evidence. Refresh bases after integration. Continue independent work when a topic stalls. Respect selected models and effort. When unconstrained and supported, prefer Astra Low for routine steps, Medium for harder implementation and High or XHigh for specialist review. Reserve Max for explicit authorization. Verify available choices and report actual effort. If subagents are unavailable, disclose the limitation, perform safe sequential work in the parent and hold gates requiring unavailable independent evidence.

Reproduce unexpected failures, diagnose and repair within scope, rerun affected and regression checks, record results and continue without routine approvals. When the design fails, a difficult cross-topic conflict emerges or attempts cease producing evidence, checkpoint affected nodes and spawn a read-only planning subagent in this same session. Prefer Astra High where available and permitted. Supply goals, constraints, current heads, evidence, failed attempts and options. Request a revised dependency map, risks and verification steps. Validate the revision against the accepted scope, record the changes, invalidate stale downstream evidence and resume the existing owners. If unavailable, replan in the parent within authority. Escalate only concrete unresolved decisions, permissions or blockers. Never expand scope or override explicit stops.

Assign independent read-only review to a separate subagent for each current PR head. Route findings to the owner and repeat review and checks after changes. Verify integration yourself. Mark missing checks NOT RUN. Only the parent may merge, only when authorized and after all gates pass with an exact head guard. Otherwise leave PRs open. Verify automatic effects separately. No additional release or manual deployment is implied. Preserve resumable state and clean up owned disposable resources.
```
