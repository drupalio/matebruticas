from typing import List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.gridspec import GridSpec
from matplotlib.textpath import TextPath
from matplotlib.patches import FancyBboxPatch

from . import analizar

EXPR_POR_PAGINA = 10

COLORS = {
    "suma":            {"bg": "#E3F2FD", "header": "#1565C0", "accent": "#42A5F5"},
    "resta":           {"bg": "#FFEBEE", "header": "#C62828", "accent": "#EF5350"},
    "multiplicacion":  {"bg": "#E8F5E9", "header": "#2E7D32", "accent": "#66BB6A"},
    "division":        {"bg": "#FFF3E0", "header": "#E65100", "accent": "#FFA726"},
}

NOMBRES = {
    "suma": "Sumas",
    "resta": "Restas",
    "multiplicacion": "Multiplicaciones",
    "division": "Divisiones",
}

EMOJIS = {
    "suma": "+",
    "resta": "\u2212",
    "multiplicacion": "\u00d7",
    "division": "\u00f7",
}


def _set_ax(ax):
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")


def _pts_a_eje(ax, pts):
    fig = ax.figure
    fig_w, _ = fig.get_size_inches()
    fig_pts = fig_w * 72
    ax_frac = (0.96 - 0.06) / (2 + 0.10)
    return pts / (ax_frac * fig_pts)


def _ancho_texto(texto, fontsize=26):
    prop = matplotlib.font_manager.FontProperties(
        family="sans-serif", weight="bold"
    )
    tp = TextPath((0, 0), texto, size=fontsize, prop=prop)
    return tp.get_extents().width


def _render_caja(ax, color_bg):
    rect = FancyBboxPatch(
        (0.02, 0.02), 0.96, 0.96,
        boxstyle="round,pad=0.05",
        facecolor=color_bg, edgecolor="none",
        transform=ax.transAxes, zorder=0,
    )
    ax.add_patch(rect)


def _render_numero(ax, num, color):
    circle = plt.Circle(
        (0.10, 0.86), 0.06,
        color=color, transform=ax.transAxes, zorder=2,
    )
    ax.add_patch(circle)
    ax.text(
        0.10, 0.86, str(num),
        fontsize=11, ha="center", va="center",
        color="white", weight="bold",
        transform=ax.transAxes, zorder=3,
    )






def _render_tabla_interior(ax):
    rect = FancyBboxPatch(
        (0.04, 0.10), 0.92, 0.72,
        boxstyle="round,pad=0.03",
        facecolor="white", edgecolor="#E0E0E0", lw=1.5,
        transform=ax.transAxes, zorder=1,
    )
    ax.add_patch(rect)


def _render_vertical(ax, a, b, signo, color_accent):
    _set_ax(ax)

    _render_tabla_interior(ax)

    ax.plot(
        [0.24, 0.24], [0.14, 0.78],
        color="#E0E0E0", lw=1.5, ls="--",
        transform=ax.transAxes, clip_on=False,
    )

    ax.text(
        0.14, 0.58, signo,
        fontsize=30, va="center", ha="center",
        family="sans-serif", weight="bold", color=color_accent,
        transform=ax.transAxes,
    )

    col2_l = 0.28
    col2_r = 0.90

    max_len = max(len(a), len(b))
    a_pad = a.rjust(max_len)
    b_pad = b.rjust(max_len)

    ax.text(
        col2_r, 0.75, a_pad,
        fontsize=26, va="top", ha="right",
        family="sans-serif", weight="bold", color="#333333",
        transform=ax.transAxes,
    )

    ax.text(
        col2_r, 0.52, b_pad,
        fontsize=26, va="top", ha="right",
        family="sans-serif", weight="bold", color="#333333",
        transform=ax.transAxes,
    )

    ax.plot(
        [col2_l, col2_r], [0.28, 0.28],
        color="#9E9E9E", lw=1.5,
        transform=ax.transAxes, clip_on=False,
    )


def _render_galera(ax, a, b, color_accent):
    _set_ax(ax)
    ad = _pts_a_eje(ax, _ancho_texto("0"))
    x0 = len(a) * ad + 0.02
    cy = 0.64
    w = (0.015 * max(len(a), len(b)) + 0.05) * 1.8
    h = 0.22

    ax.plot(
        [x0, x0 + w], [cy, cy],
        color=color_accent, lw=2.5,
        transform=ax.transAxes, clip_on=False,
    )
    ax.plot(
        [x0, x0], [cy, cy - h],
        color=color_accent, lw=2.5,
        transform=ax.transAxes, clip_on=False,
    )

    ax.text(
        x0 - 0.02, cy - h / 2, a,
        fontsize=26, va="center", ha="right",
        family="sans-serif", weight="bold", color="#333333",
        transform=ax.transAxes,
    )
    ax.text(
        x0 + 0.005, cy - h / 2, b,
        fontsize=26, va="center", ha="left",
        family="sans-serif", weight="bold", color="#333333",
        transform=ax.transAxes,
    )


def _render_operacion(ax, info, color_accent):
    tipo = info["tipo"]
    a = info["a"]
    b = info["b"]

    if tipo == "suma":
        _render_vertical(ax, a, b, "+", color_accent)
    elif tipo == "resta":
        _render_vertical(ax, a, b, "\u2212", color_accent)
    elif tipo == "multiplicacion":
        _render_vertical(ax, a, b, "\u00d7", color_accent)
    elif tipo == "division":
        _render_galera(ax, a, b, color_accent)
    else:
        _set_ax(ax)
        ax.text(
            0.5, 0.5, a,
            fontsize=26, va="center", ha="center",
            family="sans-serif", weight="bold",
            transform=ax.transAxes,
        )


def _agrupar_por_tipo(expresiones):
    grupos = {}
    for expr in expresiones:
        info = analizar(expr)
        tipo = info["tipo"]
        if tipo not in grupos:
            grupos[tipo] = []
        grupos[tipo].append(info)
    return grupos


def _pagina_portada(pdf):
    fig = plt.figure(figsize=(8.5, 11), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    rect = FancyBboxPatch(
        (0.05, 0.05), 0.90, 0.90,
        boxstyle="round,pad=0.08",
        facecolor="#FFF8E1", edgecolor="#FFB300", lw=4,
        transform=ax.transAxes,
    )
    ax.add_patch(rect)

    ax.text(
        0.5, 0.78, "Matebr\u00faticas",
        fontsize=48, ha="center", va="center",
        family="sans-serif", weight="bold", color="#E65100",
        transform=ax.transAxes,
    )

    ax.text(
        0.5, 0.64, "\u00a1A practicar!",
        fontsize=26, ha="center", va="center",
        family="sans-serif", color="#FF8F00",
        transform=ax.transAxes,
    )

    symbols = ["+", "\u2212", "\u00d7", "\u00f7"]
    for i, s in enumerate(symbols):
        ax.text(
            0.25 + i * 0.18, 0.54, s,
            fontsize=40, ha="center", va="center",
            family="sans-serif", weight="bold", color="#FFB300",
            transform=ax.transAxes, alpha=0.5,
        )

    ax.text(
        0.5, 0.35, "Nombre:",
        fontsize=18, ha="center", va="center",
        family="sans-serif", color="#757575",
        transform=ax.transAxes,
    )
    ax.plot(
        [0.30, 0.70], [0.31, 0.31],
        color="#BDBDBD", lw=2,
        transform=ax.transAxes,
    )

    ax.text(
        0.5, 0.20, "Fecha:",
        fontsize=16, ha="center", va="center",
        family="sans-serif", color="#9E9E9E",
        transform=ax.transAxes,
    )
    ax.plot(
        [0.40, 0.60], [0.17, 0.17],
        color="#BDBDBD", lw=2,
        transform=ax.transAxes,
    )

    pdf.savefig(fig, facecolor="white")
    plt.close(fig)


def _pagina_seccion(pdf, tipo, num_ops):
    colors = COLORS[tipo]
    nombre = NOMBRES[tipo]

    fig = plt.figure(figsize=(8.5, 11), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    rect = FancyBboxPatch(
        (0.08, 0.08), 0.84, 0.84,
        boxstyle="round,pad=0.10",
        facecolor=colors["bg"], edgecolor=colors["header"], lw=4,
        transform=ax.transAxes,
    )
    ax.add_patch(rect)

    ax.text(
        0.5, 0.68, EMOJIS[tipo],
        fontsize=72, ha="center", va="center",
        family="sans-serif", weight="bold", color=colors["header"],
        transform=ax.transAxes,
    )

    ax.text(
        0.5, 0.55, nombre,
        fontsize=40, ha="center", va="center",
        family="sans-serif", weight="bold", color=colors["header"],
        transform=ax.transAxes,
    )

    ax.text(
        0.5, 0.38, f"{num_ops} ejercicio{'s' if num_ops != 1 else ''}",
        fontsize=20, ha="center", va="center",
        family="sans-serif", color=colors["header"],
        transform=ax.transAxes,
    )

    pdf.savefig(fig, facecolor="white")
    plt.close(fig)


def generar_pdf(expresiones: List[str], output: str) -> str:
    if not output.endswith(".pdf"):
        output += ".pdf"

    grupos = _agrupar_por_tipo(expresiones)
    orden = ["suma", "resta", "multiplicacion", "division"]

    with PdfPages(output) as pdf:
        # _pagina_portada(pdf)

        num_global = 1

        for tipo in orden:
            if tipo not in grupos:
                continue
            grupo = grupos[tipo]
            colors = COLORS[tipo]

            # _pagina_seccion(pdf, tipo, len(grupo))

            for inicio in range(0, len(grupo), EXPR_POR_PAGINA):
                pagina = grupo[inicio:inicio + EXPR_POR_PAGINA]

                fig = plt.figure(figsize=(8.5, 11), facecolor="white")
                gs = GridSpec(
                    5, 2, figure=fig,
                    hspace=0.12, wspace=0.08,
                    left=0.05, right=0.95,
                    top=0.95, bottom=0.05,
                )

                for i, info in enumerate(pagina):
                    row = i // 2
                    col = i % 2
                    ax = fig.add_subplot(gs[row, col])

                    _render_caja(ax, colors["bg"])
                    _render_numero(ax, num_global, colors["header"])
                    _render_operacion(ax, info, colors["accent"])

                    num_global += 1

                pdf.savefig(fig, facecolor="white")
                plt.close(fig)

    return output
