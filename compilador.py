from pathlib import Path
import shutil
import subprocess
import tempfile


def compile_pdf(tex: Path, progress=None) -> Path:
    engine = shutil.which("pdflatex")
    if not engine:
        raise RuntimeError("pdfLaTeX não encontrado. Verifique a instalação do TeX Live e o PATH.")
    pdf = tex.with_suffix(".pdf")
    with tempfile.TemporaryDirectory(prefix="texame-") as temp:
        for pass_number in (1, 2):
            if progress:
                progress(10 if pass_number == 1 else 55, f"Compilando a prova • etapa {pass_number} de 2")
            try:
                result = subprocess.run(
                    [engine, "-no-shell-escape", "-interaction=nonstopmode",
                     "-halt-on-error", "-file-line-error", f"-output-directory={temp}", tex.name],
                    cwd=tex.parent, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    timeout=120, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
            except subprocess.TimeoutExpired as exc:
                raise RuntimeError("A compilação excedeu 120 segundos.") from exc
            if result.returncode:
                break
        built = Path(temp) / pdf.name
        if result.returncode or not built.is_file():
            raise RuntimeError(result.stdout.decode("utf8", errors="replace")[-1500:])
        if progress:
            progress(95, "Salvando o PDF…")
        with built.open("rb") as src, pdf.open("xb") as dst:
            shutil.copyfileobj(src, dst)
    return pdf
