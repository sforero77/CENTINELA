"""«El de Venezuela llegó a v14» estaba escrito a mano, y el reporte iba por v15.

Dos documentos publicados —el visor y la página de estado— usan la versión
más alta de ShakeMap del catálogo como ejemplo de que **un
ShakeMap se revisa muchas veces**. Es un buen ejemplo y por eso está en dos
sitios; el problema es que la cifra la mantiene una persona y el catálogo la
mueve solo: `us6000t7zp` se re-emitió hasta la v15 y las tres seguían diciendo
v14.

No es una errata: es el argumento entero. La frase existe para decir «esto no se
queda quieto», y quedarse quieta es la única forma de desmentirse.

El guardia lee la versión más alta de `reports/*/report.json` y exige que sea la
que citan. Si mañana sale una v16, esta prueba se pone roja y el texto se
actualiza con ella.

EL PAÍS TAMBIÉN LO PONE EL CATÁLOGO (20-dic-2026). La plantilla decía
«Venezuela» a mano, y el 11-dic el de Panamá (`pt26282000`) pasó a v17 y dejó
atrás al de Venezuela (v16). La prueba exigía «el de Venezuela llegó a v17»,
una frase falsa: obedecerla habría publicado un error para ponerla en verde.
Ahora el país sale del `lugar` del mismo evento que da la versión.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]

#: Dónde se cita la versión más alta como ejemplo, y con qué frase.
#:
#: Se guarda la frase entera y no solo el número: `v15` suelto aparecería
#: también en una ruta o en un identificador, y un guardia que empareje eso
#: aprueba por cualquier coincidencia.
CITAS: tuple[tuple[str, str], ...] = (
    ("site/index.html", "el de {pais} llegó a v{v}"),
    ("site/status.html", "el de {pais} a v{v}"),
)


def _version_mas_alta() -> tuple[int, str]:
    """La versión de ShakeMap más alta del catálogo publicado, y de qué evento."""
    mejor = (0, "")
    for ruta in sorted((RAIZ / "reports").glob("*/report.json")):
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        version = int(datos.get("inputs", {}).get("shakemap_version") or 0)
        if version > mejor[0]:
            mejor = (version, ruta.parent.name)
    return mejor


def _pais_del_evento(evento: str) -> str:
    """El país del `lugar` publicado: lo que va tras la última coma.

    «15 km al OSO de Pitaloza Arriba, Panamá» → «Panamá». Un lugar sin coma
    —mar abierto— no es de ningún país y no sirve de ejemplo: devuelve "".
    """
    datos = json.loads((RAIZ / "reports" / evento / "report.json").read_text(encoding="utf-8"))
    lugar = str(datos.get("event", {}).get("lugar") or "")
    return lugar.rsplit(",", 1)[1].strip() if "," in lugar else ""


def test_hay_catalogo_que_leer() -> None:
    """La red de seguridad: sin reportes, las citas de abajo no comprobarían nada.

    Si `reports/` desapareciera o cambiara de forma, `_version_mas_alta`
    devolvería 0 y las tres pruebas de abajo pasarían a comparar contra «v0», que
    no está en ningún texto: fallarían, pero por el motivo equivocado. Esto lo
    dice antes y con su nombre.
    """
    version, evento = _version_mas_alta()
    assert version > 0, "ningún report.json declara shakemap_version"
    assert evento, "la versión más alta no viene de ningún evento"


@pytest.mark.parametrize(("documento", "plantilla"), CITAS, ids=[c[0] for c in CITAS])
def test_la_version_citada_es_la_del_catalogo(documento: str, plantilla: str) -> None:
    """Y si el catálogo avanza, el texto avanza con él."""
    version, evento = _version_mas_alta()
    pais = _pais_del_evento(evento)
    assert pais, (
        f"el evento {evento} (v{version}) no trae país en su lugar: la frase de "
        f"{documento} necesita otro ejemplo"
    )
    texto = (RAIZ / documento).read_text(encoding="utf-8")
    esperada = plantilla.format(pais=pais, v=version)

    assert esperada in texto, (
        f"{documento} no dice «{esperada}». La versión más alta publicada es la "
        f"v{version} (evento {evento}), y esa frase existe para enseñar que un "
        f"ShakeMap se revisa muchas veces: citarla desactualizada la desmiente. "
        f"Encontrado: {re.findall(r'v[0-9]+', texto)[:6]}"
    )
