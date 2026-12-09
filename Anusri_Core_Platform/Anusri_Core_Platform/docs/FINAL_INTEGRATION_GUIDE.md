
# Final Integration Guide
## Step 1 — Create one shared folder
Create `GenAI_Content_Transformation` and extract Part 1 into it.
## Step 2 — Add the other modules
Extract Part 2 and Part 3 into the same root. Preserve these exact locations:
```text
GenAI_Content_Transformation/
├── app.py
├── requirements.txt
├── .env.example
├── core/
├── ui/
├── docs/
├── samples/
└── modules/
    ├── ai_transformer/       # Part 2 / Manaswini
    ├── report_generator/     # Part 3 / Mukesh
    └── workflow_engine/     # Part 3 / Mukesh
```
The Part 2 ZIP contains `modules/ai_transformer/`. Part 3 contains the other two module folders. Do not rename them.
## Step 3 — Install
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate again.
## Step 4 — Configure AI (optional)
The app works offline in demo mode by default. For a live OpenAI-compatible endpoint, copy `.env.example` to `.env`, set `DEMO_MODE=false`, `LLM_API_KEY`, `LLM_MODEL` and optionally `LLM_API_BASE`. Never commit `.env`. To load `.env`, add `from dotenv import load_dotenv; load_dotenv()` at the very beginning of `app.py`.
## Step 5 — Launch
```powershell
streamlit run app.py
```
## Integration contract
- Part 1 calls `extract_text(uploaded_file)` for file input.
- `core.integration.transform_content(text, task, options)` calls Part 2.
- `create_report(...)` and `build_downloads(...)` call Part 3.
- Part 3's `run_workflow(...)` is available for other workflow screens or future extensions.
## Troubleshooting
- `ModuleNotFoundError`: the three packages were probably extracted into nested folders; move their `modules` folders into the shared root `modules` folder.
- PDF import error: install requirements.
- Missing API key: use `DEMO_MODE=true` or configure the key.
- Scanned image-only PDFs are not OCR'd; use a selectable-text PDF or paste its text.
