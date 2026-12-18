# LLM Accuracy 0.8.6-personal.5.30

Prepared for the marketplace change in [PR #96](https://github.com/warwick-bit/llm-accuracy/pull/96).
GitHub tagging and hosted ZIP publication are separate steps.

## Changes

- The per-prompt Clarify reminder now asks the model to check question and
  option text like an answer: read what it describes, check earlier rulings,
  include the simplest option, and run checks itself instead of handing them
  back. The reminder budget is 700 characters (was 600).
- Clarify adds one paragraph: question bodies and options are claims; describe
  files, code and state only from what was read in the session; treat notes and
  handoffs as dated claims; ask only what is still open; include a genuinely
  simpler choice and say what each option would do.
- Verify step 2: run a check that available, authorized tools can do, and hand
  it to the user only when it needs their access, decision or approval, saying
  why. Verify step 4: reread question and option text before calling a question
  tool.

These target rows in the owner's mistake log about question and option text (files described without reading them, earlier rulings not
checked, unclear questions, the simplest option left out) and checks handed back
to the user (24 of 305 rows).

## Qualification and limits

Before the version bump, the full native Windows suite on the hand-back commit
reported 1,446 passed and 32 skipped. After the bump, the wiring and
distribution tests passed (175 cases). The compatibility check passed after
the candidate was rebound to the new package hash. One independent native Codex
personal-delivery review of the source change returned PASS with no findings.

The [native Windows live bundle receipt](validation/claude-bundle-smoke-0.8.6-personal.5.30.json)
passed against the 0.8.6-personal.5.29 baseline. The
[installation/archive receipt](validation/claude-code-smoke-0.8.6-personal.5.30.json)
also passed: 65 tracked files, 0 installed-byte mismatches. Footer layout is
observed separately and does not decide a pass. Both receipts are bound to tested
source `62642fb0ee6b49263fb7ee83449a9c9ee6fdaef0`, Claude Code 2.1.352 and
native Python 3.13.1. The existing recorder sealed the bundle pass into the
Windows-with-Git-Bash live row. Final-head CI, all four native installation
targets and publication validation must pass before merge.

The first smoke attempt used an older Claude Code (2.1.281) found on `PATH`.
That version has no `plugin configure`, so both smokes failed at configuration.
The failure was in the test host, not the package; the passing runs used the
Personal runtime executable through `--claude`.

Passing tests and reminder delivery do not show that models follow the new
wording or that question quality improves; no live behavioural evaluation was
run. This local-path Windows qualification does not certify a hosted download,
Windows without Git Bash, other live hosts, the owner's active sessions or
Desktop/Cowork UI. Historical receipts do not certify this source.
