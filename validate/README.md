# validate

Standard library only; neither script imports the producer code.

- validate_primary.py RUN_DIR ANALYSIS OUT: recomputes the endpoint, verdicts, means and mechanism counts from the raw cell files, checks receipts and sealed hashes, and runs 9 planted corruptions. Refuses to overwrite OUT.
- compare_rerun.py PRIMARY RERUN OUT COMMAND: compares every value of a rerun with the primary run.
