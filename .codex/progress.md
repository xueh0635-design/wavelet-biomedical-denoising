# Progress

Last updated: 2026-06-21

## Current State

- Data pipeline exists under `python/`.
- Processed data and metrics already exist under `data/processed/`.
- Autorun guidance exists in `AGENTS.md` and `.codex/autorun.md`.
- `python/project_status.py` checks generated artifacts.
- `python/run_pipeline.py` is the preferred one-shot pipeline.
- `python/run_pipeline.py` completed successfully and generated figures plus `report/信号与系统_小波心电去噪报告.docx`.
- Current metrics reflect the current config in `python/project_config.py`; do not assume the older 8 dB target if the config says otherwise.

## Next Wake-Up Checklist

1. Read `AGENTS.md` and `.codex/autorun.md`.
2. Run `python python/project_status.py`.
3. Run `source .venv/bin/activate && python python/run_pipeline.py`.
4. Summarize metrics honestly, especially SNR changes after denoising.
5. Draft or update the Chinese course report under `report/`.
6. Run `python python/project_status.py` again and update this file.
