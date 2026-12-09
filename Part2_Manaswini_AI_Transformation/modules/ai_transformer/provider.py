
import os, requests
def call_llm(system_prompt, user_content):
    key=os.getenv("LLM_API_KEY","").strip()
    if not key: raise RuntimeError("LLM_API_KEY is missing. Configure it or enable DEMO_MODE=true.")
    base=os.getenv("LLM_API_BASE","https://api.openai.com/v1").rstrip("/")
    model=os.getenv("LLM_MODEL","gpt-4o-mini")
    response=requests.post(base+"/chat/completions",
      headers={"Authorization":f"Bearer {key}","Content-Type":"application/json"},
      json={"model":model,"messages":[{"role":"system","content":system_prompt},
      {"role":"user","content":user_content}],"temperature":0.4},timeout=90)
    if not response.ok: raise RuntimeError(f"AI provider HTTP {response.status_code}: {response.text[:400]}")
    try: return response.json()["choices"][0]["message"]["content"].strip()
    except (KeyError,IndexError,TypeError) as exc: raise RuntimeError("Invalid chat-completions response.") from exc
