# Novelty-first paper workflow validation

Date: 2026-10-18 (UTC)

## Current workflow checks

- `./workflow test`: **31/31 offline tests passed**. Coverage includes candidate planning/retrieval, prior-NO_GO history seeding, full-text escalation for uncertain screen findings, novelty no-go routing, direct Researcher→Writer flow without scores, all-idea Writer integration, checkpoints/resume, source/PDF evidence, actionable provider-stop classification (including budget-exceeded detection), role permissions, Writer diff/invariants, version snapshots, standalone Correcter block insertion/color/PDF placement, novelty-note persistence/consumption, and bounded timeout/stream behavior.
- `python3 -m py_compile paper_workflow/*.py paper_workflow/tests/*.py` and `bash -n workflow`: passed.
- `./workflow check`: passed for the six full-run roles plus standalone A-Correcter. It verifies exact MIT-Parley model IDs/thinking settings, Nono read/write/network scopes, and the corrector's read-only worker scope; no model generation is performed.
- Correcter behavior was exercised with offline synthetic Writer artifacts. The test verifies that original TeX blocks are preserved, blue correction blocks are appended after them, the corrected PDF is placed beside the Writer-run PDF, the working project TeX is unchanged, and novelty notes are delivered to a subsequent A-Researcher run. A separate Nono-isolated LaTeX smoke build with both Writer and Correcter revision macros produced normal and highlight-disabled PDFs. No live Correcter model invocation has been made because no completed Writer output is available.

## Current live-run state

The prior run `run-20261018-163144-951082-b2ca` was cancelled at A-Researcher round 7 before a Writer handoff existed. Its latest completed Evaluator output was UNSATISFACTORY (2/6/5); reported provider cost is USD 18.7962685 and usage completeness is false. The live Paper's main TeX SHA-256 remains `012cdbf9032c15711be854a318b62f06f9b4807b4d462252f8aebd2e73d041f7`. No manuscript or version snapshot was created. The new Evaluator-free workflow and standalone Correcter have not been exercised in a live model run.

The repeated-NO_GO mitigation adds diversity history and enforces local full-text escalation without weakening the safe NO_GO outcome. The offline tests and preflight make no generation calls. The normal workflow retains its configured USD 5 provider-reported cap, aggregate token caps, per-stage deadlines, tool limits, file scopes, source verification, and isolated build checks.
