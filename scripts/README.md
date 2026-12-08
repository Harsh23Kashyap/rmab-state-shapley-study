# scripts

- dev_slice.py, summarize_dev.py: the 3-seed development slice (seeds 900 to 902) and its summary.
- run_primary.py: the primary run. Checks the seal in results/freeze.json, refuses an existing output folder, writes one jsonl per reward and gzip receipts.
- analyze.py: the sealed analysis rule. `python scripts/analyze.py results/primary` writes results/primary-analysis.json.
