#!/usr/bin/env python3
"""
build.py — genera los paquetes para las tiendas a partir del mismo código.

Uso:
    python3 build.py

Qué hace:
  1. Genera los íconos reales (16/48/128 px) en icons/ a partir de favicon.png
     (necesita Pillow: pip install pillow). También deja icons/store-logo-300.png
     para la ficha de Microsoft Edge Add-ons.
  2. Crea dist/grupos-meet-edge.zip     (manifest.json tal cual)
  3. Crea dist/grupos-meet-firefox.zip  (manifest.json + browser_specific_settings
     de Firefox: id y data_collection_permissions)

El código es JS/CSS plano (sin minificar ni empaquetar), así que en Mozilla no
hace falta subir código fuente aparte.
"""

import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
ICONS = ROOT / "icons"

# Archivos que van dentro del paquete (nada más: ni README, ni .md, ni build.py).
PACKAGE_FILES = [
    "content.js",
    "styles.css",
    "_locales/es/messages.json",
    "_locales/en/messages.json",
]
ICON_SIZES = [16, 48, 128]

# ID de la extensión en Firefox. Una vez publicada NO se puede cambiar.
FIREFOX_ID = "grupos-para-meet@mateorazquin"
# data_collection_permissions exige Firefox 140+ en escritorio y 142+ en Android.
FIREFOX_MIN_VERSION = "140.0"
FIREFOX_ANDROID_MIN_VERSION = "142.0"


def make_icons():
    try:
        from PIL import Image
    except ImportError:
        sys.exit("Falta Pillow para generar los íconos. Instalalo con: pip install pillow")

    source = ROOT / "favicon.png"
    if not source.exists():
        sys.exit("No encuentro favicon.png (el ícono original de 512x512).")

    ICONS.mkdir(exist_ok=True)
    img = Image.open(source).convert("RGBA")
    for size in ICON_SIZES:
        img.resize((size, size), Image.LANCZOS).save(ICONS / f"icon{size}.png")
    img.resize((300, 300), Image.LANCZOS).save(ICONS / "store-logo-300.png")
    print(f"Íconos generados en {ICONS}")


def write_zip(name, manifest):
    DIST.mkdir(exist_ok=True)
    target = DIST / name
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
        for f in PACKAGE_FILES:
            z.write(ROOT / f, f)
        for size in ICON_SIZES:
            z.write(ICONS / f"icon{size}.png", f"icons/icon{size}.png")
    print(f"Paquete creado: {target}")


def main():
    make_icons()
    base = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))

    # Edge (y Chromium en general): el manifest base sirve tal cual.
    write_zip("grupos-meet-edge.zip", base)

    # Firefox: mismo manifest + ajustes específicos.
    firefox = dict(base)
    firefox["browser_specific_settings"] = {
        "gecko": {
            "id": FIREFOX_ID,
            "strict_min_version": FIREFOX_MIN_VERSION,
            "data_collection_permissions": {"required": ["none"]},
        },
        "gecko_android": {"strict_min_version": FIREFOX_ANDROID_MIN_VERSION},
    }
    write_zip("grupos-meet-firefox.zip", firefox)


if __name__ == "__main__":
    main()
