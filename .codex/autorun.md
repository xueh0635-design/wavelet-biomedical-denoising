# Autorun Prompt for This Report

You are continuing the Signal and Systems ECG wavelet-denoising report in this workspace:

`/Users/baizhong/Desktop/信号与系统报告`

First read `AGENTS.md`, `README.md`, and run:

```bash
python python/project_status.py
```

Then continue the project without waiting for the user unless a real blocker appears.

Preferred one-shot command:

```bash
source .venv/bin/activate
python python/run_pipeline.py
```

## Current Goal

Finish a reproducible Chinese course report and supporting artifacts for:

基于小波变换的真实 12 导联心电信号去噪与特征保留研究

The report must stay grounded in the real generated data:

- PTB-XL v1.0.3 12-lead ECG subset.
- MIT-BIH NSTDB v1.0.0 real noise.
- Metrics in `data/processed/metrics.csv`.
- Figures in `figures/`.
- Current experiment parameters in `python/project_config.py`.

## How to Use Multiple Agents

Spawn sub-agents only when they can work independently. A good default split is:

1. Data/metrics review agent
   - Owns analysis of `data/processed/manifest.json`, `data/processed/metrics.csv`, and experiment validity.
   - Does not edit report text unless asked by the coordinator.

2. Report-writing agent
   - Owns `report/` draft text.
   - Must cite actual metric summaries, not imagined improvements.

3. Figure/reproducibility agent
   - Owns figure checks, script execution notes, and reproducibility wording.
   - May suggest script fixes, but should avoid touching report prose at the same time as the writing agent.

Coordinator responsibilities:

- Give agents disjoint file ownership.
- Continue useful local work while agents run.
- Integrate returned changes carefully.
- Run `python python/project_status.py` before stopping.
- Leave a concise progress note in `.codex/progress.md`.

## If Quota or Runtime Stops Work

On the next scheduled wake-up, resume from these files:

- `.codex/autorun.md`
- `.codex/progress.md`
- `AGENTS.md`
- `python/project_status.py`
- `python/run_pipeline.py`

Do not assume chat history is complete. Reconstruct state from files.

## Done Means

- The project has a report artifact under `report/`.
- The report's claims match current metrics and figures.
- Reproducibility steps are documented.
- `python python/project_status.py` reports the current state clearly.
