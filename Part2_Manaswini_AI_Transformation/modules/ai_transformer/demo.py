
import re
def _sentences(text): return [s.strip() for s in re.split(r"(?<=[.!?])\s+",text.strip()) if s.strip()]
def demo_transform(text, task, options=None):
    o=options or {}; parts=_sentences(text)
    if not parts: return "No readable source content was provided."
    if task=="summary":
        n={"short":2,"medium":4,"detailed":7}.get(str(o.get("length","Medium")).lower(),4)
        return "## Summary\n\n"+" ".join(parts[:n])
    if task=="key_points": return "## Key points\n\n"+"\n".join("- "+s for s in parts[:10])
    if task=="simplify": return "## Simplified explanation\n\n"+"\n\n".join(parts[:6])+"\n\n**In simple terms:** These sentences explain the main ideas from the source. Check the original for full context."
    if task=="notes":
        return "## Study Notes\n\n### Main ideas\n"+"\n".join("- "+s for s in parts[:8])+"\n\n### Important terms\n- **Artificial intelligence:** Computer systems performing tasks associated with human intelligence.\n- **Source content:** The material supplied for transformation."
    if task=="quiz":
        rows=[]
        for i,s in enumerate(parts[:int(o.get("count",5))]):
            rows.append(f"**Q{i+1}. Which statement is supported by the source?**\n\nA. {s}\nB. The source states the opposite.\nC. The source gives no related information.\nD. None of the above.\n\n**Correct answer: A** · Difficulty: {o.get('difficulty','Medium')}")
        return "## Practice Quiz\n\n"+"\n\n".join(rows)
    if task=="qa":
        return "## Questions and Answers\n\n"+"\n\n".join(f"**Q{i+1}. What does the source explain?**\n\n**Answer:** {s}" for i,s in enumerate(parts[:int(o.get("count",5))]))
    if task=="report": return "## Source Overview\n\n"+" ".join(parts[:5])
    raise ValueError(f"Unsupported task: {task}")
