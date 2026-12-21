import gzip
import hashlib
import json

import httpx
import pytest

from sies_portal.pipeline.descarga import DescargaInvalida, descargar
from sies_portal.pipeline.fuentes import Fuente

CONTENIDO = b"PK\x03\x04contenido-de-prueba"
FUENTE = Fuente(
    clave="matricula",
    nombre="Matrícula",
    url="https://www.mifuturo.cl/x/Matricula.zip",
    formato="zip",
    anio_desde=2007,
    anio_hasta=2026,
)


def _zip_ok():
    return httpx.Response(200, content=CONTENIDO, headers={"content-type": "application/zip"})


def _cliente(respuesta, llamadas):
    def manejar(request):
        llamadas.append(request.url)
        if callable(respuesta):
            return respuesta()
        # Respuesta nueva y en streaming en cada llamada, como un servidor real (cuenta bytes del cable).
        return httpx.Response(
            respuesta.status_code, headers=respuesta.headers, stream=httpx.ByteStream(respuesta.content)
        )

    return httpx.Client(transport=httpx.MockTransport(manejar))


def test_descarga_guarda_archivo_y_manifiesto_con_sha256(tmp_path):
    llamadas = []
    cliente = _cliente(_zip_ok(), llamadas)

    resultado = descargar(FUENTE, tmp_path, cliente=cliente)

    esperado = hashlib.sha256(CONTENIDO).hexdigest()
    assert resultado.ruta == tmp_path / "matricula.zip"
    assert resultado.ruta.read_bytes() == CONTENIDO
    assert resultado.sha256 == esperado
    assert resultado.descargado is True
    manifiesto = json.loads((tmp_path / "matricula.manifest.json").read_text(encoding="utf-8"))
    assert manifiesto["url"] == FUENTE.url
    assert manifiesto["sha256"] == esperado
    assert manifiesto["bytes"] == len(CONTENIDO)
    assert manifiesto["descargado_en"]
    assert len(llamadas) == 1


def test_archivo_ya_descargado_e_intacto_no_se_vuelve_a_bajar(tmp_path):
    llamadas = []
    cliente = _cliente(_zip_ok(), llamadas)
    descargar(FUENTE, tmp_path, cliente=cliente)

    segundo = descargar(FUENTE, tmp_path, cliente=cliente)

    assert segundo.descargado is False
    assert segundo.sha256 == hashlib.sha256(CONTENIDO).hexdigest()
    assert len(llamadas) == 1


def test_archivo_alterado_se_vuelve_a_bajar(tmp_path):
    llamadas = []
    cliente = _cliente(_zip_ok(), llamadas)
    descargar(FUENTE, tmp_path, cliente=cliente)
    (tmp_path / "matricula.zip").write_bytes(b"corrupto")

    tercero = descargar(FUENTE, tmp_path, cliente=cliente)

    assert tercero.descargado is True
    assert tercero.ruta.read_bytes() == CONTENIDO
    assert len(llamadas) == 2


def test_pagina_html_en_vez_del_archivo_se_rechaza(tmp_path):
    # mifuturo.cl sin `www` responde una página de Mineduc en lugar del archivo.
    cliente = _cliente(
        httpx.Response(200, content=b"<!DOCTYPE html>", headers={"content-type": "text/html"}), []
    )

    with pytest.raises(DescargaInvalida, match="HTML"):
        descargar(FUENTE, tmp_path, cliente=cliente)

    assert not (tmp_path / "matricula.zip").exists()
    assert not (tmp_path / "matricula.manifest.json").exists()


def test_respuesta_de_error_se_rechaza(tmp_path):
    cliente = _cliente(httpx.Response(404, content=b"no"), [])

    with pytest.raises(DescargaInvalida, match="404"):
        descargar(FUENTE, tmp_path, cliente=cliente)

    assert not (tmp_path / "matricula.zip").exists()


def test_respuesta_vacia_se_rechaza(tmp_path):
    cliente = _cliente(httpx.Response(200, content=b"", headers={"content-type": "application/zip"}), [])

    with pytest.raises(DescargaInvalida, match="vac"):
        descargar(FUENTE, tmp_path, cliente=cliente)

    assert not (tmp_path / "matricula.zip").exists()
    assert not (tmp_path / "matricula.manifest.json").exists()


def test_descarga_truncada_se_rechaza(tmp_path):
    respuesta = httpx.Response(
        200, content=CONTENIDO, headers={"content-type": "application/zip", "content-length": "999"}
    )

    with pytest.raises(DescargaInvalida, match="999"):
        descargar(FUENTE, tmp_path, cliente=_cliente(respuesta, []))

    assert not (tmp_path / "matricula.zip").exists()


def test_manifiesto_corrupto_provoca_nueva_descarga(tmp_path):
    llamadas = []
    cliente = _cliente(_zip_ok(), llamadas)
    descargar(FUENTE, tmp_path, cliente=cliente)
    (tmp_path / "matricula.manifest.json").write_text('{"url": "https://', encoding="utf-8")

    resultado = descargar(FUENTE, tmp_path, cliente=cliente)

    assert resultado.descargado is True
    assert json.loads((tmp_path / "matricula.manifest.json").read_text(encoding="utf-8"))["bytes"] == len(
        CONTENIDO
    )
    assert len(llamadas) == 2


def test_respuesta_comprimida_completa_se_acepta(tmp_path):
    # Content-Length cuenta bytes comprimidos; lo guardado son los bytes ya descomprimidos.
    comprimido = gzip.compress(CONTENIDO)
    respuesta = lambda: httpx.Response(  # noqa: E731
        200,
        stream=httpx.ByteStream(comprimido),
        headers={
            "content-type": "application/zip",
            "content-encoding": "gzip",
            "content-length": str(len(comprimido)),
        },
    )

    resultado = descargar(FUENTE, tmp_path, cliente=_cliente(respuesta, []))

    assert resultado.ruta.read_bytes() == CONTENIDO
    assert resultado.sha256 == hashlib.sha256(CONTENIDO).hexdigest()


def test_content_length_malformado_se_rechaza_con_error_claro(tmp_path):
    respuesta = httpx.Response(
        200, content=CONTENIDO, headers={"content-type": "application/zip", "content-length": "abc"}
    )

    with pytest.raises(DescargaInvalida, match="Content-Length"):
        descargar(FUENTE, tmp_path, cliente=_cliente(respuesta, []))

    assert not (tmp_path / "matricula.zip").exists()
