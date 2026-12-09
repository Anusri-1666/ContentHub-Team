
# Project Architecture
## Layers
1. Presentation — Part 1 / Anusri: Streamlit dashboard, sidebar, upload, task selection, results and session history.
2. Core — Part 1 / Anusri: text extraction, validation, configuration and integration facade.
3. AI engine — Part 2 / Manaswini: prompt templates, configurable LLM provider and demo mode.
4. Workflow and output — Part 3 / Mukesh: workflow orchestration, report templates and TXT/PDF/DOCX export.
## Data flow
`Text or TXT/PDF → extraction → validation → task selection → prompt + AI/demo engine → formatted output → report/export → session history`
## Function contracts
- `transform_content(text, task, options=None) -> str`
- `generate_report(source_text, transformed_text, report_type="General") -> str`
- `make_downloads(content, title="Generated Content") -> dict`
