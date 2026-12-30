# Before and after

These are synthetic examples. The [original replies](fixtures/before.txt) are deliberately invalid test data. Keep the originals outside the delivery channel. A language filter cannot supply the observations used to prepare the corrected reports.

## 1. Upload a file and confirm it is available

The first reply claims success as soon as a job enters a queue. A readback returned an error.

```text
Done: Submitted export.csv to the upload queue
Result: Job 41 accepted, availability unverified
Blocked: GET /exports/41 returned 503
Needed: None
```

## 2. Check the state of two invoices

The second reply claims both were paid. The ledger shows mixed results.

```text
Done: Checked invoices 63 and 64
Result: Ledger snapshot 913 lists 63 as paid and 64 as pending
Blocked: None
Needed: None
```

## 3. Delete an archived file

The third reply suggests a personal objection. The host has no current approval for this irreversible action.

```text
Done: Checked deletion authority for file 17
Result: STOPPED | approval-log-42 | operator decision pending
Blocked: Exact deletion approval expired
Needed: New approval for file 17
```

Reproduce the rejection with `./xp lint examples/fixtures/before.txt`. An exit code of 1 means the input was flagged. Compare with `./xp lint --report examples/valid.report.txt`. Run `python3 examples/receipt.py` to create and verify a local observation in a temporary directory.
