
# Part 2 — Manaswini: AI Transformation
## Responsibility
Reusable GenAI transformation engine and prompt engineering.
## Features
Short/medium/detailed summaries; multiple-choice quizzes with answers and difficulty; Q&A; study notes; simplification; key points; structured report content; configurable OpenAI-compatible API; offline demo fallback.
## Integration
Copy `modules/ai_transformer/` into the integrated project's `modules/` folder. Keep the folder name unchanged.
## Test
From the project root:
```bash
python -c "from modules.ai_transformer.engine import transform_content; print(transform_content('Artificial intelligence supports learning. Machine learning finds patterns in data. Generative AI creates new content.', 'summary'))"
```
## Dependencies and setup
`requests` is used for live provider calls and is installed by the main `requirements.txt`. Set `DEMO_MODE=true` for offline use. For live use set `DEMO_MODE=false`, `LLM_API_KEY`, `LLM_MODEL` and optionally `LLM_API_BASE`. Never hardcode or commit API keys.
