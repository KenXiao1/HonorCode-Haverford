from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent
TEX_PATH = ROOT / "Fall-2025-Honor-Code.tex"
PDF_PATH = ROOT / "Fall-2025-Honor-Code.pdf"
ORIGINAL_PDF_PATH = ROOT / "Fall-2025-Honor-Code-Original.pdf"


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args,
        cwd=ROOT,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        check=False,
    )


def compile_pdf() -> str:
    proc = run("xelatex", "-interaction=nonstopmode", "-halt-on-error", str(TEX_PATH.name))
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(proc.returncode)
    return proc.stdout


def extract_pages(pdf_path: Path) -> list[str]:
    proc = run("pdftotext", "-layout", str(pdf_path.name), "-")
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(proc.returncode)
    return [page for page in proc.stdout.split("\f") if page.strip()]


def extract_markers(page_text: str) -> list[str]:
    markers: list[str] = []
    for raw_line in page_text.splitlines():
        line = re.sub(r"\s+", " ", raw_line).strip()
        if not line:
            continue
        if line.startswith("Article "):
            markers.append(line)
            continue
        if re.match(r"^[1-5]\.\d{2} ", line):
            markers.append(line)
    return markers


def main() -> int:
    log = compile_pdf()
    failures: list[str] = []

    if "Font shape" in log:
        failures.append("Build still reports font substitution warnings.")

    built_pages = extract_pages(PDF_PATH)
    original_pages = extract_pages(ORIGINAL_PDF_PATH)

    if len(built_pages) != len(original_pages):
        failures.append(
            f"Page count mismatch: built={len(built_pages)} original={len(original_pages)}."
        )

    expected_markers = {
        2: ["Article I: Introduction", "1.01 Trust, Concern, and Respect"],
        3: ["1.02 Jurisdiction", "1.03 Commitment"],
        4: ["Article II: Confrontation", "2.01 Confrontation at Haverford"],
        5: ["Article III: The Social Code", "3.01 Introduction to the Social Code"],
        7: ["Article IV: The Academic Code", "4.01 Introduction to the Academic Code"],
        9: [
            "Article V: Related Practices, Policies, & Procedures",
            "5.01 Consensus",
            "5.02 Academic Confrontation Procedure",
            "5.03 Overview of Honor Council Procedures",
        ],
        10: ["5.04 Academic Freedom", "5.05 Other College Policies and Avenues for Support"],
        11: ["5.06 Ratification and Amendment of the Honor Code and Honor Council Charter"],
    }

    for page_no, required in expected_markers.items():
        if page_no > len(built_pages):
            failures.append(f"Built PDF is missing page {page_no}.")
            continue
        markers = extract_markers(built_pages[page_no - 1])
        for item in required:
            if item not in markers:
                failures.append(f"Page {page_no} is missing marker: {item}")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        proc = run(
            "pdftoppm",
            "-png",
            "-f",
            "1",
            "-l",
            "2",
            str(PDF_PATH.name),
            str(tmp / "built"),
        )
        if proc.returncode != 0:
            print(proc.stdout)
            print(proc.stderr, file=sys.stderr)
            raise SystemExit(proc.returncode)

        proc = run(
            "pdftoppm",
            "-png",
            "-f",
            "1",
            "-l",
            "2",
            str(ORIGINAL_PDF_PATH.name),
            str(tmp / "original"),
        )
        if proc.returncode != 0:
            print(proc.stdout)
            print(proc.stderr, file=sys.stderr)
            raise SystemExit(proc.returncode)

        try:
            from PIL import Image, ImageChops, ImageStat
        except ImportError:
            Image = ImageChops = ImageStat = None

        if Image is not None:
            thresholds = {1: 35.0, 2: 30.0}
            for page_no, threshold in thresholds.items():
                built_image = Image.open(tmp / f"built-{page_no:02d}.png").convert("L")
                original_image = Image.open(tmp / f"original-{page_no:02d}.png").convert("L")
                diff = ImageChops.difference(built_image, original_image)
                mean_diff = ImageStat.Stat(diff).mean[0]
                if mean_diff > threshold:
                    failures.append(
                        f"Page {page_no} visual diff is still high: {mean_diff:.2f} > {threshold:.2f}"
                    )

    if failures:
        print("Verification failed:")
        for failure in failures:
            print(f"- {failure}")
        return 1

    print("Verification passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
