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

## GitHub Final Delivery and Clean-Clone Reproducibility

Final delivery must publish all original code, helper functions, configuration files, data-acquisition instructions, experiment parameters, result-generation scripts, run instructions, Word/PDF report artifacts, figure manifests, logs, and tests to the user's GitHub account.

GitHub account owner: `xueh0635-design`.

Recommended repository name: `wavelet-biomedical-denoising`.

Use the current project-bound GitHub remote if one is already configured. If no remote is configured:

1. Check whether the repository can be created or connected under `xueh0635-design`.
2. If the environment has no permission to create the repository, record this as a BLOCKER in `BLOCKERS.md` and ask the user for the repository URL.
3. Do not upload to an unrelated old repository.
4. Do not overwrite another project without explicit confirmation.
5. The final repository should be public and directly accessible/downloadable by the teacher unless the user explicitly requests a private repository.

The GitHub repository must at minimum contain these logical contents. File names may be adapted to the real project, but the core contents must not be omitted:

```text
wavelet-biomedical-denoising/
├── README.md
├── LICENSE
├── AGENTS.md
├── main.m
├── matlab/
│   ├── load_ecg_signal.m
│   ├── generate_ecg_signal.m
│   ├── add_ecg_noise.m
│   ├── wavelet_denoise.m
│   ├── compare_wavelets.m
│   ├── compare_levels.m
│   ├── evaluate_metrics.m
│   ├── plot_results.m
│   └── export_all_figures.m
├── data/
│   ├── README.md
│   ├── sample/
│   └── download_data.m
├── results/
│   ├── figures/
│   ├── tables/
│   └── logs/
├── report/
│   ├── 课程报告.docx
│   ├── 课程报告.pdf
│   ├── REFERENCE_ANALYSIS.md
│   ├── FIGURE_MANIFEST.md
│   └── QUALITY_GATE.md
├── reference/
│   └── README.md
└── tests/
    ├── test_main.m
    ├── test_metrics.m
    └── test_reproducibility.m
```

The repository must include complete original MATLAB source, `main.m`, every called helper function, data source/download method, experiment parameters, wavelet-basis and decomposition-level configuration, SNR/RMSE/PRD/correlation calculation code, result-figure generation code, README, Word report, PDF report, figure traceability manifest, run logs, and necessary tests.

Do not upload only code screenshots. Do not upload only the report without source. Do not upload partial core code while omitting helpers. Do not depend on hidden files outside the cloned repository.

Final runnability must be judged from a fresh clone from GitHub, not from the current development directory. Before final acceptance:

1. Commit and push all changes to GitHub.
2. Create a new temporary directory.
3. Clone the repository from GitHub.
4. Do not copy extra files from the development directory.
5. Follow `README.md` to configure the environment.
6. Run `main` in MATLAB or `matlab -batch "main"` in batch-capable environments.
7. Verify automatic data reading/generation, noise construction, wavelet decomposition, wavelet-threshold denoising, signal reconstruction, metric calculation, result-figure generation, and result-table export.
8. Check generated results against the main report results.
9. Write the full process to `results/logs/clean_clone_test.md`.
10. Record test date, operating system, MATLAB version, required toolboxes, Git commit, actual commands, run result, output files, and problems/fixes.

Only a successful clean-clone test permits the claim: "GitHub code can run."

All code must avoid local-only assumptions:

- Use relative paths; do not hard-code paths like `/Users/<name>/Desktop/...`.
- `main.m` must locate the project root automatically.
- `main.m` should initialize paths, for example using `projectRoot = fileparts(mfilename('fullpath')); addpath(genpath(fullfile(projectRoot, 'matlab')));` adapted to the actual structure.
- Create missing output folders automatically.
- Keep filename case consistent.
- Do not depend on MATLAB's current working directory being correct.
- Do not depend on unuploaded temporary files.
- Set random seeds for random-noise experiments.
- Centralize key parameters or document them in README.
- Do not commit account tokens, passwords, API keys, or other secrets.
- If large datasets are not uploaded, provide download scripts and source/permission/citation notes.
- If data download fails, provide clear errors.
- If third-party datasets are used, document source, license, and citation.
- If synthetic ECG is used, clearly state it in code and report; never present synthetic data as real clinical data.

`README.md` must be teacher-reproducible and include: project name, course-report title, project summary, repository structure, MATLAB version, required toolboxes, data sources, data download/generation method, one-command run method, step-by-step run method, parameter modification method, output locations, figure/table generation method, common errors and fixes, Word/PDF report locations, author information, and last successful verified Git commit.

Before final submission:

- Commit all valid files.
- Do not leave important untracked files.
- Do not leave uncommitted modifications.
- Remove temporary caches, unrelated logs, and duplicate files.
- Keep `.gitignore` reasonable.
- Do not commit secrets.
- Create a clear final commit, recommended message: `release: publish reproducible wavelet denoising course project`.
- Prefer creating final tag `v1.0-course-report`.
- The final report must cite the verified commit or final tag.
- After pushing, confirm the GitHub web page shows every core file.

The final Word/PDF report must add a final independent section: `附录：项目代码与复现说明`. It must include the project name, complete GitHub repository link, clickable hyperlink, plain-text URL, project contents, MATLAB environment requirements, one-command run method, data acquisition method, final tag or Git commit, and code usage notes.

Suggested final URL format, only after the real repository exists:

```text
https://github.com/xueh0635-design/wavelet-biomedical-denoising
```

Do not fill a fake GitHub URL, fake tag, or fake commit before they exist. A QR code may be included, but the full text URL must remain present and copyable. Word links must be clickable. PDF export must be checked so the link remains clickable or at least clearly copyable.

Every code screenshot in the report must trace to GitHub source and commit. `report/FIGURE_MANIFEST.md` must include for each code screenshot: figure number, report page number, GitHub file path, function name, screenshot line-number range, Git commit, whether it matches the final repository, and whether it was run-verified. If GitHub source changes after screenshots are captured, re-check screenshots; if the changed code affects screenshot content, regenerate screenshots, update Word/PDF, and update `FIGURE_MANIFEST.md`. Do not show old code in the report while GitHub uploads newer code.

The project is truly complete only when all are satisfied: Word report, PDF report, all MATLAB source on GitHub, complete data acquisition method, accessible GitHub repository, clean-clone run success, `main.m` one-command generation of main results, report code screenshots matching GitHub source, final Word/PDF page with real GitHub link, supervisor PASS, fully checked `QUALITY_GATE.md`, and all final files pushed to GitHub.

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
