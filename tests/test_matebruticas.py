import os
import tempfile

import pytest
from matebruticas import convertir, analizar
from matebruticas.pdf import generar_pdf


def test_suma():
    assert convertir("2 + 3") == "$ 2 + 3 $"


def test_resta():
    assert convertir("5 - 3") == "$ 5 - 3 $"


def test_multiplicacion():
    assert convertir("4 * 5") == "$ 4 \\times 5 $"


def test_division():
    assert convertir("10 / 2") == "$ \\frac{10}{2} $"


def test_potencia():
    assert convertir("2 ^ 3") == "$ 2^{3} $"


def test_expresion_compuesta():
    assert convertir("2 + 3 * 4") == "$ 2 + 3 \\times 4 $"


def test_parentesis():
    assert convertir("(2 + 3) * 4") == "$ \\left(2 + 3\\right) \\times 4 $"


def test_unario_menos():
    assert convertir("-5") == "$ -5 $"


def test_analizar_suma():
    r = analizar("3 + 5")
    assert r["tipo"] == "suma"
    assert r["a"] == "3"
    assert r["b"] == "5"


def test_analizar_resta():
    r = analizar("10 - 3")
    assert r["tipo"] == "resta"


def test_analizar_multiplicacion():
    r = analizar("4 * 5")
    assert r["tipo"] == "multiplicacion"


def test_analizar_division():
    r = analizar("15 / 3")
    assert r["tipo"] == "division"
    assert r["a"] == "15"
    assert r["b"] == "3"


def test_pdf_genera_archivo():
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        path = f.name
    try:
        resultado = generar_pdf(["2+3", "4*5"], path)
        assert resultado == path
        assert os.path.getsize(path) > 0
    finally:
        if os.path.exists(path):
            os.unlink(path)


def test_pdf_agrega_extension():
    with tempfile.NamedTemporaryFile(suffix="", delete=False) as f:
        path = f.name
    try:
        resultado = generar_pdf(["2+3"], path)
        assert resultado == path + ".pdf"
    finally:
        if os.path.exists(path + ".pdf"):
            os.unlink(path + ".pdf")
