# TASKS

Project goal: finish the complete course report project titled "小波变换在生物医学信号去噪中的应用——以心电信号为例".

## Final Acceptance Criteria

- `main.m` can run the MATLAB reproduction in one command.
- All result figures can be regenerated.
- SNR, RMSE, PRD, and correlation coefficient are calculated correctly.
- `README.md` documents the runtime environment and steps.
- The report body includes complete theory, formulas, figures, code explanation, and reproducibility notes.
- The Git worktree has no uncommitted changes.
- `PROGRESS.md` has `STATUS: DONE`.

## Stages

0. Reference fidelity gate setup
   - Locate `reference/严双淇.docx`.
   - Complete `report/REFERENCE_ANALYSIS.md`.
   - Maintain `report/QUALITY_GATE.md`.
   - Use `$reference-report-fidelity` for all report/code/figure work.
   - Invoke `report_supervisor` before declaring completion.

1. Baseline audit
   - Verify current Python pipeline, generated data, figures, and DOCX report.
   - Confirm all ECG and noise data are real public PhysioNet data.

2. MATLAB entrypoint
   - Add or verify `main.m` at the repository root.
   - Ensure it runs the MATLAB reproduction path without requiring MATLAB to download PhysioNet data.

3. Metrics completion
   - Add PRD calculation to Python metrics.
   - Update figures, report table, and README so SNR, RMSE, PRD, and correlation coefficient are documented consistently.

4. Report improvement
   - Strengthen theory, formulas, terminology, references, and code explanation.
   - Ensure figure numbering and text references are consistent.

5. Reproducibility audit
   - Run the Python pipeline.
   - Run or statically verify MATLAB steps if MATLAB is unavailable.
   - Confirm output files and final report are present.

6. Finalization
   - Update `PROGRESS.md` to `STATUS: DONE`.
   - Update `RUN_LOG.md`.
   - Create a final Git commit.
