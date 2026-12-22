# LLM Accuracy 0.8.6-personal.5.32

Follow-up to the 5.31 reread exemption (personal line).

## Changes

- In `session` mode (the default), `context_for_prompt` now returns nothing
  for a prompt that begins with the `[context-relay]` namespace header, so a
  relay continuation no longer receives the per-prompt Clarify reminder,
  verification request or data check. The session-start contract still applies.
- `general` and `targeted` modes are unchanged, as are the Stop reread and
  background task deliveries.
- One regression test, run red before the change.

## Accepted consequences

A resumed analysis task no longer gets the per-prompt "required" verify line,
and a user-typed prompt that literally starts with `[context-relay]` gets no
per-prompt text either.

## Qualification and limits

- Red first: the new test failed against the unpatched hook (the relay prompt
  received the Clarify text) and passed after the change.
- Full native Windows suite on the changed source before the candidate rebind:
  1,450 passed, 32 skipped, 2 failed, both in `tests/test_ci_installed_qa.py`.
  After rebinding the compatibility candidate that file passed (37 passed).
- The [installation/archive receipt](validation/claude-code-smoke-0.8.6-personal.5.32.json)
  and the [bundle receipt](validation/claude-bundle-smoke-0.8.6-personal.5.32.json)
  (baseline 0.8.6-personal.5.31) passed on native Windows with Claude Code
  2.1.355 and Python 3.13.1.
- These show installation and bounded delivery on this host. No live
  behavioural evaluation of relay resumes was run.
