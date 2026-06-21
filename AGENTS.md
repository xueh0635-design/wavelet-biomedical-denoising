# Codex Agent Guide

This project is a Signal and Systems course report on real 12-lead ECG denoising with wavelet transforms.

## Mandatory Skill

Every task that generates, modifies, expands, or audits the course report, Word/PDF artifacts, experiment images, or MATLAB code must explicitly use:

`$reference-report-fidelity`

The skill file is `.agents/skills/reference-report-fidelity/SKILL.md`.

## Non-Negotiable Overall Goal

The final course report must strictly align with the original reference report `reference/严双淇.docx` in length, detail, theory depth, code-display density, and experiment-result display density.

The goal is not copying. The goal is to match:

- the reference structure;
- the approximately 38-page overall length;
- the combination of theory and experiment;
- the order-of-magnitude of code screenshots and running-result screenshots;
- the step-by-step explanatory depth.

Final Word body target: 35-41 pages, preferably about 38 pages. Do not pad pages with meaningless blank space, oversized fonts, repeated content, or deliberately enlarged images.

## Required Report Composition

The report must include:

1. Cover;
2. Automatic table of contents;
3. Abstract;
4. Keywords;
5. Biomedical signal and noise overview;
6. Wavelet transform theory;
7. Multiresolution analysis;
8. Discrete wavelet decomposition and reconstruction;
9. Wavelet-threshold denoising principle;
10. ECG signal and noise model;
11. MATLAB experiment design;
12. Comparison of multiple wavelet bases;
13. Comparison of multiple decomposition levels;
14. Soft-threshold and hard-threshold comparison;
15. Time-domain and frequency-domain result analysis;
16. SNR, RMSE, PRD, and correlation-coefficient evaluation;
17. Method advantages, limitations, and improvement directions;
18. Course learning summary;
19. Standard references.

## Required Experiment Section Structure

Every major experiment subsection must contain, in order:

1. Experiment purpose;
2. Theoretical basis;
3. Parameter settings;
4. Key formulas;
5. Algorithm workflow;
6. Code screenshot;
7. Key code explanation;
8. Running-result screenshot;
9. Quantitative metrics;
10. Result analysis;
11. Section conclusion.

Do not include a code screenshot without explanation. Do not show results without analysis.

## Code Screenshot Requirements

Full MATLAB source must be uploaded as editable `.m` files, and the report body must also show code screenshots.

Requirements:

- At least 10 clear code screenshot groups.
- Each screenshot must correspond to a clear functional module.
- Do not compress all code into one blurry long screenshot.
- One screenshot should generally contain no more than 50-70 lines.
- Long code must be split by function.
- Font must remain readable after A4 printing.
- Screenshots must not crop line starts, line ends, or key comments.
- Every screenshot must have a standard figure caption, for example `图4.3 心电信号噪声构造代码`.
- The body text must explain what the code does.
- Screenshot content must match the current GitHub source at the recorded commit.
- Do not use fabricated code, placeholder code, or unexecuted code.
- Save code screenshots under `report/assets/code/`.

Recommended coverage:

1. Main program;
2. ECG signal reading or generation;
3. Baseline-wander construction;
4. 50 Hz powerline-interference construction;
5. Gaussian-noise construction;
6. Wavelet decomposition;
7. Threshold calculation;
8. Soft-threshold denoising;
9. Hard-threshold denoising;
10. Signal reconstruction;
11. Batch comparison of wavelet bases;
12. SNR, RMSE, PRD, and correlation calculation;
13. Plotting and result export.

## Running Result Figure Requirements

All experiment results must come from actually executed code. Do not manually fabricate results or draw theory-only illustrations as if they were execution outputs.

At least 12 experiment result figures/screenshots are required:

1. Original ECG signal;
2. Noisy ECG signal;
3. Original/noisy comparison;
4. Baseline-wander effect;
5. Powerline-interference effect;
6. Gaussian-noise effect;
7. Wavelet coefficients at each level;
8. Soft-threshold before/after comparison;
9. Hard-threshold before/after comparison;
10. Different wavelet-basis denoising results;
11. Different decomposition-level denoising results;
12. Before/after spectra;
13. SNR, RMSE, PRD, and correlation table;
14. Overall best-scheme comparison.

Every result figure must:

- have clear axis names and units;
- have a legend where applicable;
- have a standard figure caption;
- be high enough resolution for Word and A4 printing;
- match the parameters and conclusion in the body text;
- preserve regenerable data;
- be reproducible by running `main.m`.

Save running-result figures under `report/assets/results/`.

If MATLAB window screenshots are used, the window must be clear and free of unrelated desktop content. If `exportgraphics`, `saveas`, or another direct export is used, the exported image still counts as a running result only if the code and run record are preserved.

## No Fabricated Screenshots

If MATLAB, Wavelet Toolbox, or a compatible execution environment is unavailable:

- do not fabricate MATLAB windows;
- do not generate fake-looking unexecuted results;
- record the blocker in `BLOCKERS.md`;
- prepare code and screenshot checklists only;
- wait for real local execution or explicitly document the compatible environment used;
- do not set `PROGRESS.md` to `STATUS: DONE`.

## Figure and Source Traceability

Maintain `report/FIGURE_MANIFEST.md`.

Every code screenshot and result figure must record:

- figure number;
- image file path;
- corresponding source file;
- corresponding function;
- run command;
- main parameters;
- generation date;
- Git commit;
- Word report section.

## GitHub Reproducibility

The GitHub-ready repository must contain:

- complete MATLAB source code;
- root-level `main.m` one-command entrypoint;
- README;
- environment and toolbox requirements;
- data-source description;
- parameter explanation;
- result-generation instructions;
- output-file structure;
- common-error troubleshooting;
- electronic report;
- image-generation scripts.

The report body must include the GitHub repository URL. A QR code may be added, but it cannot replace the written URL.

## Quality Gate

`report/QUALITY_GATE.md` is binding. Any unchecked item blocks `PROGRESS.md` from being set to `STATUS: DONE`.

Before declaring completion:

- invoke the read-only `report_supervisor` agent configured at `.codex/agents/report-supervisor.toml`;
- receive `PASS`;
- fully check `report/QUALITY_GATE.md`;
- ensure Git has no uncommitted changes.

## Ground Rules

- Work from the local project files first. Do not invent experiment results when `data/processed/metrics.csv` or generated figures can be inspected.
- Keep source data real: PTB-XL ECG plus MIT-BIH NSTDB noise. Do not replace the experiment with synthetic Gaussian or sinusoidal noise.
- Preserve the existing directory contract:
  - `python/`: reproducible Python pipeline.
  - `matlab/`: MATLAB reproduction path that consumes Python-exported CSV files.
  - `data/processed/`: compact generated data and metrics.
  - `figures/`: report figures.
  - `report/`: final course report artifacts.
- Before writing a final answer or marking work complete, run `python python/project_status.py`.
- If multiple agents are used, give each agent a disjoint responsibility and file ownership. Agents are not alone in the codebase; they must not revert or overwrite work from other agents.

## Standard Pipeline

```bash
source .venv/bin/activate
python python/download_data.py
python python/wavelet_denoise.py
python python/plot_results.py
python python/generate_report.py
python python/project_status.py
```

If `.venv` is unavailable, create it with:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Preferred Multi-Agent Split

- Data agent: verify data provenance, metrics, and whether the denoising result is defensible.
- Writing agent: draft or improve the Chinese report in `report/`, grounded in actual metrics and figures.
- Figure/format agent: improve figure labels, report layout, and reproducibility notes without changing experimental claims.
- Coordinator: integrates all outputs, resolves conflicts, runs status checks, and writes the final user-facing summary.

## Completion Criteria

- `data/processed/manifest.json` exists and lists 10 PTB-XL records plus 3 NSTDB noise records.
- `data/processed/metrics.csv` has 120 metric rows: 10 records times 12 leads.
- `figures/` contains the report figures generated by `python/plot_results.py`.
- `report/` contains the final report artifact or a clear draft artifact.
- The final report explicitly states the current experimental finding, including if the chosen wavelet settings reduce measured SNR for many leads.
