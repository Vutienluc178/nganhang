
import re
from typing import List, Dict

EX_BLOCK_RE = re.compile(r"\\begin\{ex\}(.*?)\\end\{ex\}", re.DOTALL | re.IGNORECASE)

def parse_latex_ex_blocks(content: str) -> List[Dict]:
    """
    Parse LaTeX \begin{ex}...\end{ex} blocks.
    Detect choices by patterns like A), B), C), D) or lines starting with A., B., etc.
    """
    results = []
    for block in EX_BLOCK_RE.findall(content):
        text = block.strip()
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        stem_lines = []
        choices = {"A": "", "B": "", "C": "", "D": ""}
        mode = "stem"
        last_key = None
        for ln in lines:
            m = re.match(r"^(\(?\s*[ABCD]\)?[.)]?)\s*[:\-]?\s*(.*)$", ln, re.IGNORECASE)
            if m:
                mode = "choice"
                label = m.group(1).upper()
                key = None
                for k in ["A","B","C","D"]:
                    if k in label:
                        key = k
                        break
                val = m.group(2).strip()
                if key:
                    choices[key] = (choices.get(key,"") + (" " if choices.get(key) else "") + val).strip()
                    last_key = key
            else:
                if mode == "stem":
                    stem_lines.append(ln)
                else:
                    if last_key:
                        choices[last_key] = (choices[last_key] + " " + ln).strip()
        stem = " ".join(stem_lines).strip()
        results.append({"stem": stem, "choices": choices})
    return results

def generate_latex_from_questions(questions: List[Dict]) -> str:
    parts = ["\\documentclass[12pt]{article}", "\\usepackage[utf8]{vietnam}", "\\begin{document}"]
    for q in questions:
        parts.append("\\begin{ex}")
        parts.append(q.get("stem",""))
        opts = q.get("options", {})
        for key in ["A","B","C","D"]:
            if key in opts and opts[key]:
                parts.append(f"{key}) {opts[key]}")
        parts.append("\\end{ex}")
        parts.append("")
    parts.append("\\end{document}")
    return "\n".join(parts)
