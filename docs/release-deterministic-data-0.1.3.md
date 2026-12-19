# Deterministic Data 0.1.3

`validate_catalogue.py` now reports a catalogue containing an integer over
4,300 digits as `catalogue_unreadable`. Before, Python's integer string
conversion limit raised a plain `ValueError` that escaped the handler and printed
a traceback. The handler now catches `ValueError`, which also covers
`JSONDecodeError` and `UnicodeDecodeError`. A regression test covers the case.
The catalogue schema and routing scope are unchanged. The other packages are
unchanged.

## Qualification and limits

The full native Windows suite on source commit `9a55785` reported 1,447 passed
and 32 skipped. The compatibility candidate was reset to `untested` for the
changed source. The existing recorder then sealed a fresh live pass into the
Windows-with-Git-Bash row.

Receipts for that commit (Claude Code 2.1.353, native Python 3.13.1):
- [native Windows live bundle receipt](validation/claude-bundle-smoke-deterministic-data-0.1.3.json):
  passed against the 0.1.2 baseline.
- [installation/archive receipt](validation/claude-code-smoke-deterministic-data-0.1.3.json):
  passed, with 65 tracked files and 0 installed-byte mismatches.

Final-head CI, all four native installation targets and publication validation
must pass before merge. No independent review was run, because this is a small,
contained fix. Other live hosts and Desktop/Cowork UI remain untested.
