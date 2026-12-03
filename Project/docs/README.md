# Project documentation

- [Human-gated paper workflow](PAPER-WORKFLOW.md): quick start, roles/models, JSON handoffs, permissions, limits, decisions, tests, and citations to workflow-design sources.
- [Legacy workflow archive](archive/legacy-workflow-v2/README.md): preserved implementation/history for the retired multi-stage setup.

The current executable entry point is `./workflow`; current agent prompts are under `agents/prompts/`, the model/limit configuration is `agent-workflow.json`, and the deterministic controller plus Nono runner are in `paper_workflow/`.
