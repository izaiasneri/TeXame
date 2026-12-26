from pathlib import Path
import random
import re
import os

ROOT = Path(__file__).resolve().parent
BANK = ROOT / "questões"
BASE = ROOT / "Base_provas"
OUT = ROOT / "Provas"
TOPICS = {
    "processos-iterativos": "Processos iterativos",
    "bases-numericas": "Bases numéricas",
    "erros-numericos": "Erros numéricos",
    "newton-rapshon": "Newton-Raphson",
    "bissecção": "Bissecção",
    "secantes": "Secantes",
    "sistemas-lineares": "Sistemas lineares",
    "Lagrange": "Interpolação de Lagrange",
    "polinomio-newton": "Polinômio de Newton",
    "derivadas-numericas": "Derivadas numéricas",
    "trapézios": "Regra dos trapézios",
    "simpson13": "Simpson 1/3",
    "simpson38": "Simpson 3/8",
}


def catalog():
    for name in TOPICS:
        (BANK / name).mkdir(parents=True, exist_ok=True)
    folders = [p for p in BANK.iterdir() if p.is_dir() and not p.name.startswith(".")]
    result = {}
    for folder in sorted(folders, key=lambda p: TOPICS.get(p.name, p.name).casefold()):
        groups = {"d": [], "o": []}
        (folder / "img").mkdir(exist_ok=True)
        for file in folder.iterdir():
            kind = file.name[0].lower()
            if kind in groups and file.suffix.lower() == ".tex" and file.is_file() and file.stat().st_size:
                groups[kind].append(file)
        result[folder.name] = groups
    return result


def validate(bank, counts, total, written, distribution=None):
    if not 5 <= total <= 10 or not 0 <= written <= total or sum(counts.values()) != total:
        raise ValueError("Confira o total e a distribuição das questões.")
    if distribution is not None:
        if set(distribution) != set(counts) or sum(d for d, o in distribution.values()) != written:
            raise ValueError("Confira a distribuição por tipo e assunto.")
    # Cada assunto permite um intervalo inteiro de quantidades dissertativas.
    slots = []
    for name, n in counts.items():
        if name not in bank or n < 1:
            raise ValueError("Atualize o banco e confira os assuntos selecionados.")
        group = bank[name]
        low = max(0, n - len(group["o"]))
        high = min(n, len(group["d"]))
        if low > high:
            raise ValueError(f"{TOPICS.get(name,name)} tem apenas {len(group['o']) + len(group['d'])} questões. Você pediu {n}.")
        if distribution is not None:
            d, o = distribution[name]
            if d + o != n or not low <= d <= high:
                raise ValueError(f"Confira a disponibilidade de cada tipo em {TOPICS.get(name, name)}.")
            low = high = d
        slots.append((group, n, low, high))
    minimum = sum(s[2] for s in slots)
    maximum = sum(s[3] for s in slots)
    if not minimum <= written <= maximum:
        raise ValueError(f"Com esses assuntos e quantidades, o mínimo de dissertativas é {minimum} e o máximo é {maximum}. Ajuste a seleção ou adicione questões ao banco.")
    return slots, minimum, maximum


def draw(bank, counts, total, written, distribution=None):
    slots, minimum, maximum = validate(bank, counts, total, written, distribution)
    random.shuffle(slots)
    chosen = {"o": [], "d": []}
    for group, n, low, high in slots:
        minimum -= low
        maximum -= high
        d = random.randint(max(low, written - maximum), min(high, written - minimum))
        written -= d
        for kind, size in (("d", d), ("o", n-d)):
            chosen[kind].extend(random.sample(group[kind], size))
    for files in chosen.values():
        random.shuffle(files)
    return chosen["o"] + chosen["d"]


def generate(counts, total, written, output=OUT, *, distribution=None):
    files = draw(catalog(), counts, total, written, distribution)
    obj = total - written
    model = "alternativas" if obj else "dissertativas"
    source = (BASE / f"base_prova_{model}.tex").read_text(encoding="utf-8-sig")
    first = source.index(r"\begin{questao}")
    last = source.rindex(r"\end{questao}") + len(r"\end{questao}")
    header = source[:first].replace("NOME DA DISCIPLINA", "Cálculo Numérico")
    header = header.replace("10 questões", f"{total} questões").replace("10 QUESTÕES", f"{total} QUESTÕES")
    header = header.replace(r"\def\qtdquestoes{10}", rf"\def\qtdquestoes{{{obj}}}")
    header = header.replace(f"para {total} questões", f"para {obj} questões")
    if obj and written:
        scope = "a primeira questão (objetiva)" if obj == 1 else f"as {obj} primeiras questões (objetivas)"
        header = header.replace("Leia atentamente", f"Preencha a folha apenas para {scope}. Leia atentamente")
    def relative(path):
        return Path(os.path.relpath(path, output)).as_posix()

    base = relative(BASE)
    header = header.replace(r"\input{", rf"\input{{{base}/")
    structure = rf"\input{{{base}/new_estrutura}}"
    header = header.replace(structure, structure + "\n" + rf"\graphicspath{{{{{base}/img/}}{{./}}}}")
    parts = []
    for file in files:
        content = file.read_text(encoding="utf-8-sig")
        clean = re.sub(r"(?m)^\s*%.*$", "", content).strip()
        if not clean:
            raise ValueError(f"Questão vazia em {file.name}.")
        include = rf"\input{{{relative(file)}}}"
        if not clean.startswith(r"\begin{questao}"):
            include = "\\begin{questao}\n" + include + "\n\\end{questao}"
        topic = relative(file.parent)
        paths = rf"\graphicspath{{{{{topic}/img/}}{{{topic}/}}{{{base}/img/}}{{./}}}}"
        include = "\\begingroup\n" + paths + "\n" + include + "\n\\endgroup"
        parts.append(f"% {file.relative_to(BANK).as_posix()}\n{include}")
    output.mkdir(parents=True, exist_ok=True)
    number = 1 + max((int(m[1]) for p in output.iterdir()
                      if (m := re.fullmatch(r"prova(\d+)(?:\.(?:tex|pdf))?", p.name, re.I))), default=0)
    tag = f"prova{number:02}"
    header = re.sub("Avaliação (PXX|Oficial 1)", f"Avaliação P{number:02}", header)
    target = output / (tag + ".tex")
    with target.open("x", encoding="utf-8") as stream:
        stream.write(header + "\n\n".join(parts) + source[last:])
    return target
