#!/usr/bin/env python3
"""
Bereitet ein von free3d.com heruntergeladenes 3D-Modell für BambuLab Studio vor
und öffnet es direkt darin.

Verwendung:
    python open_in_bambu.py <heruntergeladene_datei.zip>
    python open_in_bambu.py <modell.obj>

Schritte für das Cute Fat Cat Modell:
    1. https://free3d.com/3d-model/cute-fat-cat-obj-997368.html aufrufen
    2. Kostenlos bei free3d.com registrieren / einloggen
    3. Auf "Download" klicken und die ZIP-Datei speichern
    4. Dieses Script mit der ZIP-Datei ausführen
"""

import sys
import os
import zipfile
import subprocess
from pathlib import Path


SUPPORTED_FORMATS = [".obj", ".stl", ".3mf", ".step", ".stp", ".amf"]

BAMBU_SEARCH_PATHS = [
    # Linux AppImage (häufigste Installation)
    *Path(os.path.expanduser("~")).glob("BambuStudio*.AppImage"),
    *Path(os.path.expanduser("~")).glob("bambu-studio*.AppImage"),
    *Path("/opt").glob("BambuStudio*.AppImage"),
    # Linux installiert
    Path("/opt/bambu-studio/bambu-studio"),
    Path("/usr/bin/bambu-studio"),
    Path(os.path.expanduser("~/BambuStudio/bambu-studio")),
    Path(os.path.expanduser("~/.local/bin/bambu-studio")),
    # Windows (falls über WSL aufgerufen)
    Path("C:/Program Files/Bambu Studio/bambu-studio.exe"),
    Path("C:/Program Files (x86)/Bambu Studio/bambu-studio.exe"),
    # macOS
    Path("/Applications/BambuStudio.app/Contents/MacOS/BambuStudio"),
]


def find_bambu_studio() -> Path | None:
    for path in BAMBU_SEARCH_PATHS:
        if path.exists():
            return path
    return None


def extract_zip(zip_path: Path) -> Path:
    """Entpackt die ZIP und gibt das Verzeichnis zurück."""
    extract_dir = zip_path.parent / zip_path.stem
    extract_dir.mkdir(exist_ok=True)
    print(f"Entpacke {zip_path.name} nach {extract_dir} ...")
    with zipfile.ZipFile(zip_path, "r") as z:
        z.extractall(extract_dir)
    return extract_dir


def find_model_file(directory: Path) -> Path | None:
    """Sucht die beste 3D-Modelldatei im Verzeichnis."""
    found = []
    for fmt in SUPPORTED_FORMATS:
        found.extend(directory.rglob(f"*{fmt}"))
        found.extend(directory.rglob(f"*{fmt.upper()}"))

    if not found:
        return None

    # Bevorzuge OBJ (wie das Modell auf free3d.com), dann STL, dann andere
    for preferred in [".obj", ".stl", ".3mf"]:
        matches = [f for f in found if f.suffix.lower() == preferred]
        if matches:
            return matches[0]

    return found[0]


def open_in_bambu(model_path: Path):
    """Öffnet das Modell in BambuLab Studio."""
    model_path = model_path.resolve()
    bambu = find_bambu_studio()

    if bambu:
        print(f"Öffne in BambuLab Studio: {bambu}")
        print(f"Modell: {model_path}")
        subprocess.Popen([str(bambu), str(model_path)])
        print("BambuLab Studio wird gestartet...")
    else:
        print("\nBambuLab Studio nicht automatisch gefunden.")
        print("Bitte Modell manuell öffnen:")
        print("  1. BambuLab Studio starten")
        print("  2. Datei per Drag & Drop ins Fenster ziehen  ODER")
        print("     Datei > Importieren wählen")
        print(f"\nModelldatei: {model_path}")


def process(file_input: str):
    path = Path(file_input)

    if not path.exists():
        print(f"Fehler: Datei nicht gefunden: {path}")
        sys.exit(1)

    if path.suffix.lower() == ".zip":
        extract_dir = extract_zip(path)
        model = find_model_file(extract_dir)
        if not model:
            print("Keine unterstützte 3D-Datei in der ZIP gefunden.")
            print(f"Inhalt: {list(extract_dir.iterdir())}")
            sys.exit(1)
        print(f"Modell gefunden: {model.name}")
        open_in_bambu(model)

    elif path.suffix.lower() in SUPPORTED_FORMATS:
        open_in_bambu(path)

    else:
        print(f"Nicht unterstütztes Dateiformat: {path.suffix}")
        print(f"Unterstützt: {', '.join(SUPPORTED_FORMATS)}")
        sys.exit(1)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(0)

    process(sys.argv[1])


if __name__ == "__main__":
    main()
