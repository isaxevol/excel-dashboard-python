import os
import sys
from datetime import datetime

import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Rectangle as MplRect

# ── Paleta de colores ──────────────────────────────────────────────────────────
BG        = "#f1f5f9"
NAVY      = "#1e3a5f"
BLUE      = "#3b82f6"
GREEN     = "#10b981"
AMBER     = "#f59e0b"
RED       = "#ef4444"
PURPLE    = "#8b5cf6"
PINK      = "#ec4899"
WHITE     = "#ffffff"
GRAY      = "#64748b"
LIGHTGRAY = "#e2e8f0"
DARKTEXT  = "#1e293b"

CHART_COLORS = [BLUE, GREEN, AMBER, RED, PURPLE, PINK]


# ── Helpers ───────────────────────────────────────────────────────────────────
def _style_axis(ax):
    ax.set_facecolor(WHITE)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(LIGHTGRAY)
    ax.tick_params(labelsize=8, colors=GRAY)
    ax.yaxis.grid(True, color="#f1f5f9", linewidth=0.8)
    ax.set_axisbelow(True)


def _kpi_card(fig, pos, titulo, valor, subtexto, color):
    """Dibuja una tarjeta KPI usando parches directos sobre la figura."""
    l, b, w, h = pos

    # Fondo blanco de la tarjeta
    fig.patches.append(MplRect(
        (l, b), w, h,
        facecolor=WHITE, edgecolor=LIGHTGRAY, linewidth=1,
        transform=fig.transFigure, figure=fig, zorder=3,
    ))
    # Franja de color superior (25% de la altura de la tarjeta)
    fig.patches.append(MplRect(
        (l, b + h * 0.75), w, h * 0.25,
        facecolor=color,
        transform=fig.transFigure, figure=fig, zorder=4,
    ))

    cx = l + w / 2  # centro x en coordenadas de figura
    fig.text(cx, b + h * 0.875, titulo, color=WHITE, fontsize=8,
             fontweight="bold", ha="center", va="center", zorder=5)
    fig.text(cx, b + h * 0.45, valor, color=DARKTEXT, fontsize=13,
             fontweight="bold", ha="center", va="center", zorder=5)
    fig.text(cx, b + h * 0.13, subtexto, color=GRAY, fontsize=7.5,
             ha="center", va="center", zorder=5)


# ── Generador principal ───────────────────────────────────────────────────────
def generar_dashboard(ruta_excel, ruta_salida):
    df_m = pd.read_excel(ruta_excel, sheet_name="Mensual")
    df_c = pd.read_excel(ruta_excel, sheet_name="Categorias")

    # KPIs
    total_ing   = df_m["Ingresos"].sum()
    total_uni   = df_m["Unidades"].sum()
    total_cost  = df_m["Costos"].sum()
    ganancia    = total_ing - total_cost
    margen      = ganancia / total_ing * 100
    mejor_mes   = df_m.loc[df_m["Ingresos"].idxmax(), "Mes"]
    mejor_val   = df_m["Ingresos"].max()
    meses_abrev = [m[:3] for m in df_m["Mes"]]
    gan_mensual = df_m["Ingresos"] - df_m["Costos"]

    # ── Figura ────────────────────────────────────────────────────────────────
    fig = plt.figure(figsize=(11.69, 16.54), facecolor=BG)  # A4 portrait

    # ── Header (parche directo sobre la figura para que renderice en PDF) ────
    fig.patches.append(MplRect(
        (0, 0.935), 1, 0.065,
        facecolor=NAVY,
        transform=fig.transFigure,
        figure=fig,
        zorder=5,
    ))
    fig.text(0.025, 0.966, "DASHBOARD DE VENTAS 2024",
             color=WHITE, fontsize=17, fontweight="bold", va="center", zorder=6)
    fig.text(0.025, 0.943,
             "Reporte ejecutivo anual  \u00b7  Generado automaticamente con Python",
             color="#94a3b8", fontsize=8.5, va="center", zorder=6)
    fig.text(0.975, 0.955,
             datetime.now().strftime("%d / %m / %Y"),
             color="#94a3b8", fontsize=9, va="center", ha="right", zorder=6)

    # ── KPI cards ────────────────────────────────────────────────────────────
    card_w, card_h = 0.215, 0.095
    card_y = 0.825
    gap    = 0.025
    starts = [0.025 + i * (card_w + gap) for i in range(4)]

    kpis = [
        ("Ingresos Totales",  f"${total_ing:,.0f}",   "+12.4 % vs 2023", BLUE),
        ("Unidades Vendidas", f"{total_uni:,}",        "+8.7 % vs 2023",  GREEN),
        ("Ganancia Neta",     f"${ganancia:,.0f}",     f"Margen: {margen:.1f} %", AMBER),
        ("Mejor Mes",         mejor_mes,               f"${mejor_val:,.0f}", RED),
    ]

    for (titulo, valor, sub, color), x in zip(kpis, starts):
        _kpi_card(fig, [x, card_y, card_w, card_h], titulo, valor, sub, color)

    # ── Gráfica de barras — Ingresos mensuales ───────────────────────────────
    ax_bar = fig.add_axes([0.06, 0.555, 0.58, 0.245])
    _style_axis(ax_bar)
    ax_bar.set_title("Ingresos Mensuales", fontsize=11, fontweight="bold",
                      color=DARKTEXT, pad=8, loc="left")

    bar_colors = [RED if v == mejor_val else BLUE for v in df_m["Ingresos"]]
    ax_bar.bar(meses_abrev, df_m["Ingresos"], color=bar_colors,
               width=0.62, zorder=3, alpha=0.9)
    ax_bar.plot(meses_abrev, df_m["Costos"], color=AMBER, marker="o",
                linewidth=2, markersize=5, label="Costos", zorder=4)
    ax_bar.yaxis.set_major_formatter(
        plt.FuncFormatter(lambda x, _: f"${x/1000:.0f}k"))

    legend = [
        mpatches.Patch(color=BLUE, label="Ingresos"),
        mpatches.Patch(color=RED,  label="Mejor mes"),
        plt.Line2D([0], [0], color=AMBER, marker="o",
                   linewidth=2, markersize=5, label="Costos"),
    ]
    ax_bar.legend(handles=legend, fontsize=8, frameon=False, loc="upper left")

    # ── Pie — Ingresos por categoría ─────────────────────────────────────────
    ax_pie = fig.add_axes([0.67, 0.555, 0.30, 0.245])
    ax_pie.set_facecolor(WHITE)
    ax_pie.set_title("Por Categoría", fontsize=11, fontweight="bold",
                      color=DARKTEXT, pad=8, loc="left")

    wedges, texts, autotexts = ax_pie.pie(
        df_c["Ingresos"],
        labels=df_c["Categoria"],
        autopct="%1.0f%%",
        colors=CHART_COLORS[: len(df_c)],
        startangle=90,
        pctdistance=0.72,
        wedgeprops=dict(width=0.55, edgecolor=WHITE, linewidth=2),
    )
    for t in texts:
        t.set_fontsize(7.5)
    for at in autotexts:
        at.set_fontsize(7.5)
        at.set_color(WHITE)
        at.set_fontweight("bold")

    # ── Línea — Ganancia neta mensual ────────────────────────────────────────
    ax_line = fig.add_axes([0.06, 0.31, 0.91, 0.215])
    _style_axis(ax_line)
    ax_line.set_title("Ganancia Neta Mensual", fontsize=11, fontweight="bold",
                       color=DARKTEXT, pad=8, loc="left")

    ax_line.fill_between(meses_abrev, gan_mensual, alpha=0.12, color=GREEN)
    ax_line.plot(meses_abrev, gan_mensual, color=GREEN, linewidth=2.5,
                 marker="o", markersize=6, zorder=4)

    for x, y in zip(meses_abrev, gan_mensual):
        ax_line.annotate(
            f"${y/1000:.1f}k", (x, y),
            textcoords="offset points", xytext=(0, 9),
            ha="center", fontsize=7.5, color=DARKTEXT,
        )

    ax_line.yaxis.set_major_formatter(
        plt.FuncFormatter(lambda x, _: f"${x/1000:.0f}k"))

    # ── Tabla — Resumen por categoría ────────────────────────────────────────
    ax_tab = fig.add_axes([0.06, 0.05, 0.91, 0.235])
    ax_tab.axis("off")
    ax_tab.set_title("Resumen por Categoria", fontsize=11, fontweight="bold",
                      color=DARKTEXT, pad=8, loc="left")

    df_sorted = df_c.sort_values("Ingresos", ascending=False).reset_index(drop=True)
    cell_data = [
        [
            row["Categoria"],
            f"${row['Ingresos']:,.0f}",
            f"{row['Unidades']:,}",
            f"{row['Margen']:.1f}%",
        ]
        for _, row in df_sorted.iterrows()
    ]
    col_labels = ["Categoria", "Ingresos", "Unidades", "Margen"]

    tabla = ax_tab.table(
        cellText=cell_data,
        colLabels=col_labels,
        cellLoc="center",
        loc="upper center",
        bbox=[0, -0.05, 1, 0.88],
    )
    tabla.auto_set_font_size(False)
    tabla.set_fontsize(9.5)

    for (row, col), cell in tabla.get_celld().items():
        cell.set_edgecolor(LIGHTGRAY)
        if row == 0:
            cell.set_facecolor(NAVY)
            cell.set_text_props(color=WHITE, fontweight="bold")
        elif row % 2 == 0:
            cell.set_facecolor("#f8fafc")
        else:
            cell.set_facecolor(WHITE)
        cell.set_height(0.13)

    # ── Guardar ───────────────────────────────────────────────────────────────
    plt.savefig(ruta_salida, format="pdf", facecolor=BG)
    plt.close()
    print(f"\nDashboard generado: {ruta_salida}")


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    ruta = sys.argv[1] if len(sys.argv) > 1 else "ventas_2024.xlsx"
    if not os.path.exists(ruta):
        print(f"Error: no se encontro '{ruta}'")
        sys.exit(1)
    nombre = os.path.splitext(os.path.basename(ruta))[0]
    generar_dashboard(ruta, f"dashboard_{nombre}.pdf")
