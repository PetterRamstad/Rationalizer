"""Approximate word count of the main text (abstract to conclusion).

Excludes headings, tables, figures, captions, the Contributions and AI Declaration
sections, references and appendices. Each citation counts as the words it prints.
"""
import re
import sys

BS = chr(92)  # backslash
path = sys.argv[1] if len(sys.argv) > 1 else "main.tex"
t = open(path, encoding="utf-8").read()
# Inline \input{...} files (abstract.tex, body.tex) so a split document is counted as one.
t = re.sub(re.escape(BS) + r"input\{([^}]+)\}",
           lambda m: open(m.group(1) if m.group(1).endswith(".tex") else m.group(1) + ".tex", encoding="utf-8").read()
           if not m.group(1).startswith("appendix/") else "", t)
end_marker = BS + "section*{AI Declaration}"
if end_marker not in t:
    end_marker = BS + "printbibliography"
body = t[t.index(BS + "begin{abstract}"):t.index(end_marker)]
body = re.sub(r"(?<!\\)%.*", "", body)
# The Contributions section is not part of the counted text, wherever it sits.
contrib = re.escape(BS + "section*{Contributions}") + r".*?(?=" + re.escape(BS) + r"section)"
body = re.sub(contrib, " ", body, flags=re.S)
for env in ["table*", "table", "figure*", "figure", "tikzpicture"]:
    b = re.escape(BS + "begin{" + env + "}")
    e = re.escape(BS + "end{" + env + "}")
    body = re.sub(b + ".*?" + e, " ", body, flags=re.S)


def cite(m):
    n = len(m.group(2).split(","))
    return " ".join(["Author et al. 2020"] * n) if m.group(1) == "parencite" else "Author et al. (2020)"


body = re.sub(re.escape(BS) + r"(parencite|textcite)\{([^}]*)\}", cite, body)
body = re.sub(re.escape(BS) + r"(section|subsection)\*?\{[^}]*\}", " ", body)
body = re.sub(re.escape(BS) + r"(textbf|emph|item)(\[[^\]]*\])?", " ", body)
body = re.sub(re.escape(BS) + r"[A-Za-z]+\*?(\{[^}]*\})?", " ", body)
body = re.sub(r"[{}$~]|" + re.escape(BS), " ", body)
words = [x for x in body.split() if re.search(r"[A-Za-z0-9]", x)]
print(len(words))
