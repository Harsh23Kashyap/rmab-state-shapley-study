# Environment

Python 3.12 with numpy 2.1.3 and pytest 8.3.4, pinned in environment/pyproject.toml and locked in environment/uv.lock. No network access is needed after install, no credentials, no GPU.

Fresh machine:

```
cd <package>
uv sync --project environment
uv run --project environment pytest -q tests
uv run --project environment python scripts/dev_slice.py results/dev-slice-new
```

The primary runner (scripts/run_primary.py) checks results/freeze.json first and stops if any sealed file changed or the output directory exists. Run it through the toolkit's heavy lock:

```
cd <toolkit> && python3 -m prt heavy -- uv run --project <package>/environment python <package>/scripts/run_primary.py <package>/results/primary
```
