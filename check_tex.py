from pathlib import Path
from collections import Counter
import re
from compilador import compile_pdf
import tempfile

import gerador
from gerador import ROOT, TOPICS, catalog, generate
from unittest.mock import patch


def compile_tex(path):
    before = set(path.parent.iterdir())
    pdf = compile_pdf(path)
    assert pdf.read_bytes().startswith(b"%PDF-")
    assert set(path.parent.iterdir()) - before == {pdf}
    print(path.name, "OK", flush=True)


with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
    output = Path(tmp)
    with patch.object(gerador, "BANK", output / "banco"):
        catalog()
        for topic in TOPICS:
            for kind in "do":
                for i in range(3):
                    file = gerador.BANK / topic / f"{kind}{i}.tex"
                    file.write_text("Teste de compilação.", encoding="utf8")
        (output / "prova03").mkdir()
        for number, (total, d) in enumerate([(5, 5), (10, 0), (6, 3)], 4):
            before = set(output.iterdir())
            if 0 < d < total:
                split = {"bissecção": (1, 2), "bases-numericas": (2, 0), "secantes": (0, 1)}
                counts = {name: sum(pair) for name, pair in split.items()}
                path = generate(counts, total, d, output, distribution=split)
                files = re.findall(r"^\s*% ([^/\n]+)/([do]).*\.tex", path.read_text(encoding="utf8"), re.M)
                assert Counter(files) == Counter({(name, kind): size for name, pair in split.items()
                                                  for kind, size in zip("do", pair) if size})
                assert "".join(kind for _, kind in files) == "oooddd"
            else:
                path = generate(dict.fromkeys(list(TOPICS)[:total], 1), total, d, output)
            assert path == output / f"prova{number:02}.tex"
            assert set(output.iterdir()) - before == {path}
            compile_tex(path)
