# LLM Accuracy 0.8.6-personal.5.31

Prepared for the reread exemption in
[PR #98](https://github.com/warwick-bit/llm-accuracy/pull/98)
(`feat/context-relay-reread-exemption-20261220`, personal line; branch not
merged yet).

## Changes

- `mark_for_reread` now exempts prompts that begin with a fixed
  `[context-relay]` namespace header (`RELAY_HEADER_RE`: case-sensitive,
  anchored to the prompt start, leading whitespace tolerated). The header
  composes the machine-generated continuation prompts of a local relay
  plugin; they report task state and are not material the user supplied,
  but they cross the 300-character marking threshold, so the one-time Stop
  reread re-marked them and a held relay could loop again after each
  recovery.
- The exemption shares the background-delivery semantics: an exempted
  prompt clears an interrupted marker and does not by itself mark.
- The per-prompt Clarify reminder, `should_fire` targeting and
  `context_for_prompt` context are unchanged.
- Regression coverage added red-first: a relay-shaped continuation does
  not mark and clears an interrupted marker; the same body without the
  header still marks; a prompt only quoting the header mid-text still
  marks.

## Personal-line divergence

The exempted header names the owner's local relay automation plugin, which
is not part of this public repository's generic scope, so the exemption
stays on the personal line. Consequences, accepted and documented: relay
continuation prompts lose the one-time fidelity reread block they
previously received, and a user-typed prompt that literally starts with
`[context-relay]` is also exempt.

## Qualification and limits

- Red first: against the unpatched hook, the two new exemption tests failed
  with the reread marker present (2 failed, 2 passed; the two control cases
  green). After the change the relay section passed (4 passed).
- Full native Windows suite on the changed source (release bump already
  staged): 1,445 passed, 32 skipped, with 5 failures, each attributable to
  the pending bump commit state rather than the change: two version-related
  distribution checks (the pinned expectation and the cross-manifest version
  consistency), two compatibility-seal checks (resolved by the candidate
  reset and the committed tree), and the release-archive build, which
  refuses to run on an uncommitted tree. After the Prepare and Rebind
  commits the wiring,
  distribution, release-archive and compatibility-seal subset passed
  (225 passed, 1 skipped), and the same subset passed on Python 3.9 via
  uv (225 passed, 1 skipped). `py_compile` passes for all 15 hook modules
  and both marketplace manifests parse.
- The compatibility candidate was rebound to the new package hash at
  f7bd45c (sha256 0f997c9a...) with every installation target reset to
  untested; no historical pass was copied onto changed source.
- Independent native Codex personal-delivery review of the branch diff:
  PASS with no findings; the reviewer noted it assessed the supplied diff
  and reported validation results without re-executing them.

The branch was synced with main at db5d0e2 (deterministic-data 0.1.3);
that merge conflicted with the previously sealed Windows Git Bash pass
row, so per repository rules the row was reset to untested and
re-qualified with fresh receipts instead of keeping the historical pass.

The [native Windows live bundle receipt](validation/claude-bundle-smoke-0.8.6-personal.5.31.json)
passed against the 0.8.6-personal.5.30 baseline. The
[installation/archive receipt](validation/claude-code-smoke-0.8.6-personal.5.31.json)
also passed: 65 tracked files, 0 installed-byte mismatches. Footer layout is
observed, not gated. Both receipts are bound to tested source
db5d0e2150ab06f5fcd48592d5f1c08e121e0c86, Claude Code 2.1.353 and native
Python 3.13.1. The recorder then sealed the bundle pass into the
Windows-with-Git-Bash live row. Final-head CI, all four native installation
targets and publication validation must pass before merge.

The `claude` on `PATH` here is the cc-local executable (2.1.281); both
smokes ran with the Personal runtime's plain Claude Code 2.1.353 binary
through `--claude`. Passes show tests and bounded delivery sessions on
this host, not model behaviour against the changed wording: no live
behavioural evaluation of the exemption was run beyond the wiring
sessions. This local-path Windows qualification does not certify hosted
downloads, Windows without Git Bash, other live hosts, or the owner's
active sessions. Historical receipts do not certify this source.
