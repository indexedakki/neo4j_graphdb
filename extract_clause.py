# # pip install pymupdf
# import fitz  # PyMuPDF
# import re
# from collections import OrderedDict

# pdf_path = "896307.pdf"
# doc = fitz.open(pdf_path)

# import pdfplumber
# import re
# from collections import OrderedDict

from pathlib import Path

md_text = Path("896307.md").read_text(encoding="utf-8")

import re

md_text = re.split(r"\n##\s", md_text, maxsplit=2)[1]

def remove_signature_block(text: str) -> str:
    """
    Removes execution/signature sections commonly found at the end of clauses.
    """
    pattern = re.compile(
        r"""
        \n\s*
        (The\s+Company:|
         The\s+Customer:|
         By:|
         Name:|
         Title:)
        .*$
        """,
        re.IGNORECASE | re.DOTALL | re.VERBOSE
    )
    return re.sub(pattern, "", text).strip()

md_text = remove_signature_block(md_text)

pattern = re.compile(
    r"""
    (?P<number>\d+)\.\s+                # Clause number (e.g. 1.)
    (?P<heading>[^.]+)\.\s+              # Clause heading
    (?P<body>.*?)                        # Clause body (lazy)
    (?=\n\d+\.|\Z)                       # Stop at next clause or EOF
    """,
    re.DOTALL | re.VERBOSE
)

clauses = []

for match in pattern.finditer(md_text):
    clauses.append({
        "clause_number": match.group("number"),
        "heading": match.group("heading").strip(),
        "text": match.group("body").strip()
    })

for c in clauses:
    print(f"\nClause {c['clause_number']}: {c['heading']}")
    print("-" * 40)
    print(c["text"], "...")

# def extract_clauses_robust(pdf_path):
#     with pdfplumber.open(pdf_path) as pdf:
#         text = "\n".join(page.extract_text() or "" for page in pdf.pages)

#     # Normalize whitespace
#     text = re.sub(r'\r\n?', '\n', text)
#     text = re.sub(r'[ \t]+', ' ', text)
#     text = re.sub(r'\n{2,}', '\n\n', text)

#     """
#     Regex explanation:
#     ------------------
#     (?<!\d)        -> ensures we don't match 5.1 or 15.2
#     (\d{1,2})\.    -> clause number like 5.
#     \s*([A-Z][^.]+?)\. -> title (Title. Inventory Replenishment.)
#     (.*?)          -> clause body (lazy)
#     (?=(?<!\d)\d{1,2}\.\s+[A-Z]|$)
#                     -> stop at next clause number or end of document
#     """

#     clause_pattern = re.compile(
#         r'(?<!\d)'                  # not preceded by digit (avoids 5.1)
#         r'(\d{1,2})\.'               # clause number
#         r'\s*([A-Z][^.]+?)\.'        # clause title
#         r'(.*?)'                     # clause body
#         r'(?=(?<!\d)\d{1,2}\.\s+[A-Z]|$)',  # next clause or end
#         re.DOTALL
#     )

#     clauses = OrderedDict()
        
#     for match in clause_pattern.finditer(text):
#         number = int(match.group(1))
#         title = match.group(2).strip()
#         body = match.group(3).strip()

#         clauses[number] = {
#             "heading": title,
#             "text": f"{number}. {title}. {body}".strip()
#         }

#     return clauses


# # Run
# clauses = extract_clauses_robust(pdf_path)

# for num, c in clauses.items():
#     print(f"\nClause {num}: {c['heading']}")
#     print("-" * 40)
#     print(c["text"], "...")


# # pip install pdfplumber
# import pdfplumber
# import re
# from collections import OrderedDict

# pdf_path = "896307.pdf"

# def extract_clauses_simple(pdf_path):
#     with pdfplumber.open(pdf_path) as pdf:
#         text = "\n".join(page.extract_text() or "" for page in pdf.pages)

#     # Normalize line endings & collapse repeated spaces
#     text = re.sub(r'\r\n?', '\n', text)
#     text = re.sub(r'[ \t]+', ' ', text)

#     # Split at top-level numeric headings like "5." or "12."
#     parts = re.split(r'(?m)^\s*(\d+)\.\s*', text)  # keeps the numbers as capture groups
#     clauses = OrderedDict()
#     # parts will look like ["", "1", "Heading 1 text...", "2", "Heading 2 text...", ...]
#     it = iter(parts)
#     first = next(it, "")
#     while True:
#         try:
#             number = next(it)
#             body = next(it)
#         except StopIteration:
#             break
#         # optionally extract heading title on first line of body
#         heading_line = (body.splitlines()[0] if body.strip() else "")
#         clauses[int(number)] = {"heading": heading_line.strip(), "text": body.strip()}
#     return clauses

# clauses = extract_clauses_simple(pdf_path)
# for num, c in clauses.items():
#     # print(f"Clause {num}: {c['heading']}\n---\n{c['text'][:500]}...\n")
#     print(f"Clause {num}: {c['heading']}\n---\n{c['text']}...\n")
