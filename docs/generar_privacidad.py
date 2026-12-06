#!/usr/bin/env python3
"""
Genera docs/privacidad.html a partir de ../PRIVACY_POLICY.md (texto tal cual).

Uso (desde la raíz del repo):
    python3 docs/generar_privacidad.py

El .md tiene el texto en español, una línea '---', y luego el texto en inglés.
Editá PRIVACY_POLICY.md y volvé a correr este script: la página queda siempre
igual al documento fuente. No necesita librerías externas.
"""
import html
import re
from pathlib import Path

DOCS = Path(__file__).resolve().parent
SOURCE = DOCS.parent / "PRIVACY_POLICY.md"
TARGET = DOCS / "privacidad.html"


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", text)


def convert(block):
    out, para, in_ul = [], [], False

    def flush_para():
        nonlocal para
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para = []

    def close_ul():
        nonlocal in_ul
        if in_ul:
            out.append("</ul>")
            in_ul = False

    for raw in block.strip().splitlines():
        line = raw.strip()
        heading = re.match(r"(#{1,3})\s+(.*)", line)
        if not line:
            flush_para()
            close_ul()
        elif heading:
            flush_para()
            close_ul()
            n = len(heading.group(1))
            out.append(f"<h{n}>{inline(heading.group(2))}</h{n}>")
        elif line.startswith("- "):
            flush_para()
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{inline(line[2:])}</li>")
        else:
            close_ul()
            para.append(line)
    flush_para()
    close_ul()
    return "\n".join(out)


PAGE = """<!DOCTYPE html>
<html lang="es" data-title-es="Política de privacidad — Grupos para Meet" data-title-en="Privacy Policy — Groups for Meet" data-desc-es="Política de privacidad de la extensión Grupos para Meet." data-desc-en="Privacy policy of the Groups for Meet extension.">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Política de privacidad — Grupos para Meet</title>
<meta name="description" content="Política de privacidad de la extensión Grupos para Meet.">
<link rel="canonical" href="https://razquinmateo.github.io/CreateRooms/privacidad.html">
<link rel="icon" type="image/png" href="img/icon128.png">
<link rel="stylesheet" href="css/style.css">
</head>
<body>
<a class="skip" href="#contenido"><span lang="es">Saltar al contenido</span><span lang="en">Skip to content</span></a>
<header class="site-header"><div class="wrap bar">
  <a class="brand" href="index.html"><img src="img/icon128.png" alt="" width="36" height="36"><span lang="es">Grupos para Meet</span><span lang="en">Groups for Meet</span></a>
  <div class="lang" role="group" aria-label="Idioma / Language">
    <button type="button" data-set-lang="es" aria-pressed="true" title="Español">ES</button>
    <button type="button" data-set-lang="en" aria-pressed="false" title="English">EN</button>
  </div>
</div></header>
<main id="contenido" class="wrap">
<article class="policy" lang="es">
{ES}
</article>
<article class="policy" lang="en">
{EN}
</article>
<p><a href="index.html"><span lang="es">← Volver al inicio</span><span lang="en">← Back to home</span></a></p>
</main>
<footer><div class="wrap">
  <p><span lang="es">Contacto:</span><span lang="en">Contact:</span> <a href="mailto:razquinm@gmail.com">razquinm@gmail.com</a></p>
  <p><a href="https://github.com/razquinmateo/CreateRooms/blob/HEAD/LICENSE" rel="noopener"><span lang="es">Licencia MIT</span><span lang="en">MIT License</span></a> · <a href="https://github.com/razquinmateo/CreateRooms" rel="noopener"><span lang="es">Código en GitHub</span><span lang="en">Source on GitHub</span></a></p>
</div></footer>
<script src="js/main.js"></script>
</body>
</html>
"""


def main():
    parts = [p.strip() for p in re.split(r"^---\s*$", SOURCE.read_text(encoding="utf-8"), flags=re.M) if p.strip()]
    if len(parts) < 2:
        raise SystemExit("PRIVACY_POLICY.md debe tener el texto en español, una línea '---' y el texto en inglés.")
    TARGET.write_text(PAGE.replace("{ES}", convert(parts[0])).replace("{EN}", convert(parts[1])), encoding="utf-8")
    print(f"Generado: {TARGET}")


if __name__ == "__main__":
    main()
