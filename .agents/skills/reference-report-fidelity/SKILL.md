---
name: reference-report-fidelity
description: Must be used whenever generating, modifying, expanding, or auditing this project's course report, Word/PDF artifacts, experiment images, and MATLAB code.
---

# reference-report-fidelity

This skill is mandatory for all work on the course report project: 《小波变换在生物医学信号去噪中的应用——以心电信号为例》.

## Required Workflow

1. Read `AGENTS.md`.
2. Read the original reference report at `reference/严双淇.docx`.
3. Read `report/REFERENCE_ANALYSIS.md`.
4. Read `PROGRESS.md`.
5. Establish expected page count, chapter length, code screenshot count, and result figure count for the current stage.
6. Complete or revise the theory text.
7. Actually run the MATLAB code when MATLAB is available.
8. Export readable code screenshots into `report/assets/code/`.
9. Export real running-result figures into `report/assets/results/`.
10. Update `report/FIGURE_MANIFEST.md`.
11. Insert images into the correct Word locations.
12. Update figure numbers, table numbers, formula numbers, and the directory.
13. Export PDF.
14. Render every PDF/DOCX page and inspect page images.
15. Invoke the `report_supervisor` agent.
16. Fix issues reported by the supervisor.
17. Only allow completion after the supervisor returns `PASS`.

## Non-Negotiable Checks

- This skill must be explicitly executed every time the course report is generated, modified, expanded, or audited.
- Do not check only plain text.
- Check Word, PDF, MATLAB source, code screenshots, result figures, README, and GitHub source consistency.
- Check that every code screenshot is readable after insertion into Word and after PDF rendering.
- Check that every result figure comes from actual code execution.
- Check that every image matches the surrounding body text and stated parameters.
- Check that page count and content density are close to the reference report: final Word target 35-41 pages, preferably about 38 pages.
- Check that formulas are Word-recognizable equations, not raw LaTeX source or garbled text.
- Check for image stretching, text overflow, pagination errors, separated figures/captions, blank pages, title-at-page-end problems, and broken numbering.
- Never mark `PROGRESS.md` as `STATUS: DONE` unless `report/QUALITY_GATE.md` is fully checked and `report_supervisor` returns `PASS`.
