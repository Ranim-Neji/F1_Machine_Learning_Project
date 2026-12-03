"""Assemble notebooks/cells/*.{md,py} into an executed-ready .ipynb."""
import glob
import os

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
CELLS_DIR = os.path.join(PROJ, "notebooks", "cells")
OUT = os.path.join(PROJ, "notebooks",
                   "F1_Supervised_Machine_Learning_2010_2024.ipynb")

nb = new_notebook()
nb.metadata["kernelspec"] = {
    "display_name": "Python 3.10 (64-bit, F1 project)",
    "language": "python",
    "name": "f1py",
}
nb.metadata["language_info"] = {"name": "python"}

files = sorted(glob.glob(os.path.join(CELLS_DIR, "*")))
for path in files:
    ext = os.path.splitext(path)[1]
    if ext not in (".md", ".py"):
        continue
    src = open(path, encoding="utf-8").read().strip("\n")
    if ext == ".md":
        nb.cells.append(new_markdown_cell(src))
    else:
        nb.cells.append(new_code_cell(src))

nbformat.write(nb, OUT)
print(f"Wrote {OUT} with {len(nb.cells)} cells from {len(files)} fragments")
