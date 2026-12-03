"""Análisis descriptivo a partir del CSV en formato largo (salida de limpieza.py).

Genera en figures/:
  - <prefijo>_frecuencia_metodos.png : % de filas que usan cada método
  - <prefijo>_nota_por_metodo.png    : nota promedio de las filas que usan cada método
  - <prefijo>_candado.png            : % de uso por método, candado vs no candado
  - <prefijo>_horas.png              : distribución de horas de estudio por semana

Regla de privacidad: ningún grupo con menos de 5 filas se muestra; se escribe "n<5".

Uso:
    python src/descriptivo.py [entrada_largo.csv]
Por defecto usa data/processed/piloto_largo.csv. El prefijo es el nombre del archivo
sin "_largo" (por ejemplo "piloto").
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from limpieza import METODOS

RAIZ = Path(__file__).resolve().parent.parent
MIN_N = 5  # tamaño mínimo de grupo para mostrar resultados

ETIQUETAS = {
    "m_feynman": "Explicar (Feynman)",
    "m_recuerdo": "Recuerdo activo",
    "m_practica": "Práctica tipo examen",
    "m_espaciada": "Repaso espaciado",
    "m_flashcards": "Flashcards",
    "m_intercalada": "Práctica intercalada",
    "m_mapas": "Mapas / esquemas",
    "m_resumen": "Resúmenes",
    "m_relectura": "Relectura",
    "m_subrayado": "Subrayado",
    "m_videos": "Videos",
    "m_grupo": "Estudio en grupo",
    "m_ia": "Uso de IA",
    "m_ultimo": "Último momento",
}
ORDEN_HORAS = ["0 horas", "1 a 2 horas", "3 a 5 horas", "6 a 8 horas", "9 horas o más"]


def barras(ax, nombres, valores, ns, formato, xlabel):
    """Barras horizontales; si el grupo tiene n<5 no se muestra el valor."""
    y = np.arange(len(nombres))
    visibles = [v if n >= MIN_N else 0 for v, n in zip(valores, ns)]
    ax.barh(y, visibles, color="#4C72B0")
    for i, (v, n) in enumerate(zip(valores, ns)):
        texto = "n<5" if n < MIN_N or pd.isna(v) else formato.format(v) + f"  (n={n})"
        ax.text(max(visibles[i], 0) + 0.01 * max(max(visibles), 1), i, texto, va="center",
                fontsize=8)
    ax.set_yticks(y)
    ax.set_yticklabels(nombres)
    ax.invert_yaxis()
    ax.set_xlabel(xlabel)


def guardar(fig, ruta):
    fig.tight_layout()
    fig.savefig(ruta, dpi=150)
    plt.close(fig)
    print(f"Guardado: {ruta}")


def frecuencia_metodos(df, ruta):
    n = len(df)
    if n < MIN_N:
        print(f"Frecuencia de métodos: n<5 ({n} filas), no se muestra")
        return
    pct = [100 * df[c].mean() for c in METODOS]
    fig, ax = plt.subplots(figsize=(8, 5))
    barras(ax, [ETIQUETAS[c] for c in METODOS], pct, [n] * len(pct), "{:.0f}%",
           "% de filas que usan el método")
    ax.set_title(f"Frecuencia de uso de cada método (n={n} filas)")
    guardar(fig, ruta)


def nota_por_metodo(df, ruta):
    medias, ns = [], []
    for c in METODOS:
        usa = df[df[c] == 1]["nota"].dropna()
        ns.append(len(usa))
        medias.append(usa.mean() if len(usa) >= MIN_N else np.nan)
    fig, ax = plt.subplots(figsize=(8, 5))
    barras(ax, [ETIQUETAS[c] for c in METODOS], medias, ns, "{:.1f}", "Nota promedio (0-20)")
    ax.set_title("Nota promedio de quienes usan cada método (asociación, no causa)")
    guardar(fig, ruta)


def candado(df, ruta):
    grupos = [g for g in ["Sí", "No"] if g in set(df["candado"])]
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ancho = 0.4
    y = np.arange(len(METODOS))
    for k, g in enumerate(grupos):
        sub = df[df["candado"] == g]
        n = len(sub)
        etiqueta = "Candado" if g == "Sí" else "No candado"
        if n < MIN_N:
            ax.barh(y + (k - 0.5) * ancho, 0, ancho, label=f"{etiqueta} (n<5)")
            continue
        pct = [100 * sub[c].mean() for c in METODOS]
        ax.barh(y + (k - 0.5) * ancho, pct, ancho, label=f"{etiqueta} (n={n})")
    ax.set_yticks(y)
    ax.set_yticklabels([ETIQUETAS[c] for c in METODOS])
    ax.invert_yaxis()
    ax.set_xlabel("% de filas que usan el método")
    ax.set_title("Uso de métodos: candado vs no candado (grupos con n<5 no se muestran)")
    ax.legend()
    guardar(fig, ruta)


def horas(df, ruta):
    conteos = df["horas"].value_counts().reindex(ORDEN_HORAS, fill_value=0)
    fig, ax = plt.subplots(figsize=(7, 4))
    barras(ax, ORDEN_HORAS, conteos.values.astype(float), conteos.values.astype(int), "{:.0f}",
           "Número de filas")
    ax.set_title("Horas de estudio fuera de clase por semana")
    guardar(fig, ruta)


def main():
    entrada = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "data/processed/piloto_largo.csv"
    prefijo = entrada.stem.replace("_largo", "")
    df = pd.read_csv(entrada)
    (RAIZ / "figures").mkdir(exist_ok=True)
    print(f"Filas: {len(df)} | Estudiantes: {df['id_estudiante'].nunique()}")

    frecuencia_metodos(df, RAIZ / f"figures/{prefijo}_frecuencia_metodos.png")
    nota_por_metodo(df, RAIZ / f"figures/{prefijo}_nota_por_metodo.png")
    candado(df, RAIZ / f"figures/{prefijo}_candado.png")
    horas(df, RAIZ / f"figures/{prefijo}_horas.png")


if __name__ == "__main__":
    main()
