
import os
from .prompts import build_prompt
from .demo import demo_transform
from .provider import call_llm
VALID_TASKS={"summary","quiz","qa","notes","simplify","key_points","report"}
def transform_content(text, task, options=None):
    if not isinstance(text,str) or len(text.strip())<30: raise ValueError("Source content must contain at least 30 characters.")
    if task not in VALID_TASKS: raise ValueError(f"Unsupported task: {task}")
    options=options or {}
    demo=os.getenv("DEMO_MODE","true").lower() in ("1","true","yes","on")
    if demo or not os.getenv("LLM_API_KEY","").strip(): return demo_transform(text,task,options)
    return call_llm("You are a careful educational content assistant. Use only facts supported by the source. Return clean Markdown.",
      f"Task: {build_prompt(task,options)}\n\nSOURCE CONTENT:\n{text}")
