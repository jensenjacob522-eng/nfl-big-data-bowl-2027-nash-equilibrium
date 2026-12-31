"""Build notebooks/motion-lab-bdb-2027.ipynb by inlining the repository's Python modules.

The notebook is self-contained: it needs only the competition CSVs (Kaggle input or local fallback).
Rerun this script after changing any module so the notebook stays identical to the pipeline.
"""
import re
from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).parent
LOCAL_IMPORT = re.compile(r'^\s*from (traits|build|reliability|sensitivity) import .*\n', re.M)


def source(name, alias=''):
    text = (ROOT / name).read_text()
    text = LOCAL_IMPORT.sub('', text)
    text = text.split("\nif __name__ == '__main__':")[0].rstrip() + '\n'
    return text + alias


md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
cells = [
    md("# Motion Lab: does Combine braking change the NFL motion game?\n\n"
       "Big Data Bowl 2027. This notebook reproduces every number and figure in the writeup from the raw "
       "competition files: Combine trait extraction, reliability and draft-year checks, game-theory equilibria, "
       "receiver-clustered and context-adjusted sensitivity models, and all figures. It is generated from the "
       "repository modules by `make_notebook.py`."),
    code("from pathlib import Path\n"
         "import os\n"
         "KAGGLE_OUT = Path('/kaggle/working')\n"
         "OUT = KAGGLE_OUT if KAGGLE_OUT.exists() else Path.cwd() / 'output'\n"
         "OUT.mkdir(parents=True, exist_ok=True)\n"
         "# Modules below locate outputs relative to __file__; point it at the output folder.\n"
         "__file__ = str(OUT / 'motion_lab.py')\n"
         "print('Writing outputs to', OUT)"),
    md("## 1. Combine traits from curl sensor traces (`traits.py`)"),
    code(source('traits.py')),
    md("## 2. Braking reliability and draft-year audit (`reliability.py`)"),
    code(source('reliability.py', 'reliability_audit = audit\n')),
    md("## 3. Receiver clustering, play context and targeted plays (`sensitivity.py`)"),
    code(source('sensitivity.py', 'sensitivity_run = run\n')),
    md("## 4. Play sample, equilibria and game bootstrap (`build.py`)\n\n"
       "Reads `/kaggle/input/nfl-big-data-bowl-2027/` when present, otherwise the local download folder."),
    code(source('build.py')),
    code("print('Data folder:', DATA)\nmain()"),
    md("## 5. Figures (`figures.py`)"),
    code(source('figures.py')),
    code("from IPython.display import Image, display\n"
         "for name in ['payoff_matrix_heatmaps', 'bootstrap_contrasts', 'braking_reliability', 'robustness_sensitivity']:\n"
         "    display(Image(filename=str(OUT / 'figures' / (name + '.png')), width=900))"),
    md("## 6. Speed scale check (`unit_check.py`)"),
    code(source('unit_check.py')),
    md("## 7. Verify the writeup numbers (`writeup_check.py`)\n\n"
       "Checks every reported number against this notebook's own outputs. Attach `WRITEUP.md` as a dataset on "
       "Kaggle, or run from the repository, to enable the text check. If the repository's committed "
       "`results.json` is present, the notebook also confirms its results are identical."),
    code(source('writeup_check.py') +
         "results = json.loads((OUT / 'results.json').read_text())\n"
         "robust = json.loads((OUT / 'robustness.json').read_text())\n"
         "repo = Path.cwd().parent\n"
         "candidates = [repo / 'WRITEUP.md', *Path('/kaggle/input').glob('*/WRITEUP.md')]\n"
         "writeup = next((p for p in candidates if p.exists()), None)\n"
         "if writeup:\n"
         "    check(writeup.read_text().replace('](figures/', '](' + str(OUT / 'figures') + '/'), results, robust)\n"
         "else:\n"
         "    print('WRITEUP.md not attached; computed', len(expected(results, robust)), 'reported numbers')\n"
         "for name, ours in [('results.json', results), ('robustness.json', robust)]:\n"
         "    if (repo / name).exists():\n"
         "        assert json.loads((repo / name).read_text()) == ours, name + ' differs from repository'\n"
         "        print(name, 'matches the repository')"),
]
nb = nbf.v4.new_notebook(cells=cells, metadata=dict(kernelspec=dict(name='python3', display_name='Python 3', language='python')))
out = ROOT / 'notebooks' / 'motion-lab-bdb-2027.ipynb'
out.parent.mkdir(exist_ok=True)
nbf.write(nb, out)
print('wrote', out)
