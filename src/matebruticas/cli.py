import argparse
import sys

from . import convertir
from .pdf import generar_pdf


def main() -> None:
    parser = argparse.ArgumentParser(description="Convierte operaciones aritméticas a LaTeX")
    parser.add_argument("expr", nargs="?",
                        help="Expresión aritmética (ej. '2 + 3 * 4')")
    parser.add_argument("-o", "--output", help="Archivo de salida")
    parser.add_argument("--pdf", action="store_true",
                        help="Generar PDF en lugar de texto LaTeX")
    args = parser.parse_args()

    if args.expr:
        exps = [args.expr]
    else:
        exps = [line.strip() for line in sys.stdin if line.strip()]

    if not exps:
        print("No se proporcionaron expresiones.", file=sys.stderr)
        sys.exit(1)

    if args.pdf:
        output = args.output or "ejercicios.pdf"
        generar_pdf(exps, output)
        print(f"PDF generado: {output}")
        return

    resultados = [convertir(e) for e in exps]
    salida = "\n".join(resultados)

    if args.output:
        with open(args.output, "w") as f:
            f.write(salida)
    else:
        print(salida)


if __name__ == "__main__":
    main()
