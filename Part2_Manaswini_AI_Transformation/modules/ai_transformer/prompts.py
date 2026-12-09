
PROMPTS = {
 "summary":"Summarize the source in a {length} format. Preserve main ideas and facts.",
 "quiz":"Create {count} {difficulty}-difficulty multiple-choice questions with four options, correct answers and short explanations.",
 "qa":"Create {count} useful questions and clear answers based only on the source.",
 "notes":"Create organized study notes with headings, bullets, key terms and definitions.",
 "simplify":"Explain the source in simple student-friendly language without changing its meaning.",
 "key_points":"Extract the most important points as concise bullets. Do not add unsupported facts.",
 "report":"Turn the source into a clear structured report with title and sections."
}
def build_prompt(task, options=None):
    if task not in PROMPTS: raise ValueError(f"Unsupported transformation: {task}")
    o=options or {}
    return PROMPTS[task].format(length=str(o.get("length","Medium")).lower(),
        count=o.get("count",5), difficulty=str(o.get("difficulty","Medium")).lower())
