"""Limpieza de las respuestas de la encuesta: de formato ancho a largo.

Entrada : CSV exportado de Google Forms (un estudiante por fila, hasta 4 cursos).
Salida  : CSV con una fila por estudiante x curso y 14 columnas m_* binarias.

Uso:
    python src/limpieza.py [entrada.csv] [salida.csv]
Por defecto usa data/raw/piloto.csv y data/processed/piloto_largo.csv.
"""
import re
import sys
from pathlib import Path

import pandas as pd

from tipo_curso import asignar_tipo

RAIZ = Path(__file__).resolve().parent.parent

# --- Diccionario editable de nombres de curso (clave en minúsculas, sin espacios extra) ---
CURSOS = {
    "edo": "Ecuaciones Diferenciales Ordinarias",
    "progra 3": "Programación III",
}

# --- Los 14 métodos: código -> texto COMPLETO de la opción en el formulario ---
# Las opciones contienen comas, por eso se buscan completas y nunca con split(",").
METODOS = {
    "m_feynman": "Explicaba los temas con mis palabras, en voz alta o a otra persona",
    "m_recuerdo": "Me hacía preguntas o intentaba recordar sin mirar los apuntes",
    "m_practica": "Resolvía ejercicios o exámenes pasados",
    "m_espaciada": "Estudiaba un poco cada semana, repasando lo anterior",
    "m_flashcards": "Usaba tarjetas de pregunta y respuesta (Anki, Quizlet o en papel)",
    "m_intercalada": "Mezclaba ejercicios de distintos temas en una misma sesión",
    "m_mapas": "Hacía mapas mentales, diagramas o esquemas",
    "m_resumen": "Hacía resúmenes escritos del contenido",
    "m_relectura": "Releía mis apuntes, diapositivas o el libro",
    "m_subrayado": "Subrayaba o resaltaba el material",
    "m_videos": "Veía videos o tutoriales del tema",
    "m_grupo": "Estudiaba con compañeros",
    "m_ia": "Le pedía a una IA que me explicara o me hiciera preguntas",
    "m_ultimo": "Casi no estudié / solo la noche antes",
}

# --- Estructura del CSV por posición (las columnas por curso se repiten con el mismo nombre) ---
PERFIL = ["marca_temporal", "consentimiento", "carrera", "ciclo", "promedio_rango",
          "organizacion_tiempo"]
CAMPOS_CURSO = ["curso", "candado", "primera_vez", "nota", "horas", "asistencia", "inicio",
                "metodos", "metodo_principal", "texto", "aprendizaje"]
N_CURSOS = 4
# Cursos 1 a 3 llevan una columna extra ("¿Quieres responder sobre otro curso?").
ANCHO_BLOQUE = [len(CAMPOS_CURSO) + 1] * 3 + [len(CAMPOS_CURSO)]

INICIO_CONTINUO = "Estudiaba de forma continua durante el ciclo"
HORAS_CERO = "0 horas"


def nombres_columnas():
    """Nombres cortos por posición: perfil, c1_*, c2_*, c3_*, c4_* y comentario final."""
    nombres = list(PERFIL)
    for i in range(N_CURSOS):
        nombres += [f"c{i + 1}_{c}" for c in CAMPOS_CURSO]
        if i < N_CURSOS - 1:
            nombres.append(f"c{i + 1}_otro_curso")
    nombres.append("comentario_final")
    return nombres


def normalizar_curso(nombre):
    limpio = re.sub(r"\s+", " ", str(nombre)).strip()
    return CURSOS.get(limpio.lower(), limpio)


def limpiar_texto(texto):
    """Texto sin contenido (<=3 caracteres, solo emojis/símbolos, 'no') -> vacío."""
    t = str(texto).strip()
    if len(t) <= 3 or not re.search(r"[A-Za-zÁÉÍÓÚáéíóúÑñ0-9]", t):
        return ""
    if t.lower() in {"no", "nada", "ninguno", "ninguna"}:
        return ""
    return t


def detectar_metodos(marcados):
    """Binarias m_*: busca el texto completo de cada opción dentro de la celda."""
    marcados = str(marcados)
    return {cod: int(txt in marcados) for cod, txt in METODOS.items()}


def a_largo(df):
    filas = []
    for idx, fila in df.reset_index(drop=True).iterrows():
        if not str(fila["consentimiento"]).startswith("Sí"):
            continue
        for i in range(1, N_CURSOS + 1):
            curso = str(fila[f"c{i}_curso"]).strip()
            if not curso:
                continue
            reg = {
                "id_estudiante": idx + 1,
                "carrera": fila["carrera"],
                "ciclo": fila["ciclo"],
                "promedio_rango": fila["promedio_rango"],
                "organizacion_tiempo": fila["organizacion_tiempo"],
                "n_curso": i,
                "curso": normalizar_curso(curso),
            }
            reg["tipo_curso"] = asignar_tipo(reg["curso"])
            for campo in ["candado", "primera_vez", "horas", "asistencia", "inicio",
                          "metodo_principal", "aprendizaje"]:
                reg[campo] = fila[f"c{i}_{campo}"]
            reg["nota"] = pd.to_numeric(str(fila[f"c{i}_nota"]).replace(",", "."),
                                        errors="coerce")
            reg["texto"] = limpiar_texto(fila[f"c{i}_texto"])
            reg.update(detectar_metodos(fila[f"c{i}_metodos"]))
            filas.append(reg)
    largo = pd.DataFrame(filas)

    # Regla de coherencia: "Casi no estudié" + estudio continuo, o 0 horas + métodos activos.
    otros = [c for c in METODOS if c != "m_ultimo"]
    ultimo_y_continuo = (largo["m_ultimo"] == 1) & (largo["inicio"] == INICIO_CONTINUO)
    cero_con_metodos = (largo["horas"] == HORAS_CERO) & (largo[otros].sum(axis=1) > 0)
    largo["flag_incoherente"] = (ultimo_y_continuo | cero_con_metodos).astype(int)
    return largo


def main():
    entrada = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "data/raw/piloto.csv"
    salida = Path(sys.argv[2]) if len(sys.argv) > 2 else RAIZ / "data/processed/piloto_largo.csv"

    ancho = pd.read_csv(entrada, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    nombres = nombres_columnas()
    ancho = ancho.iloc[:, :len(nombres)]
    ancho.columns = nombres[:ancho.shape[1]]
    for c in nombres[ancho.shape[1]:]:
        ancho[c] = ""
    ancho = ancho.fillna("")

    largo = a_largo(ancho)
    salida.parent.mkdir(parents=True, exist_ok=True)
    largo.to_csv(salida, index=False, encoding="utf-8-sig")

    print(f"Estudiantes: {largo['id_estudiante'].nunique()}")
    print(f"Filas (estudiante x curso): {len(largo)}")
    print("Conteo por método:")
    for cod in METODOS:
        print(f"  {cod}: {int(largo[cod].sum())}")
    marcadas = largo[largo["flag_incoherente"] == 1]
    print("Tipo de curso:")
    print(largo["tipo_curso"].value_counts().to_string())
    por_revisar = sorted(largo.loc[largo["tipo_curso"] == "Revisar", "curso"].unique())
    if por_revisar:
        print(f"Cursos por clasificar a mano: {por_revisar}")
    print(f"Filas marcadas como incoherentes: {len(marcadas)}")
    if len(marcadas):
        print(marcadas[["id_estudiante", "curso"]].to_string(index=False))
    print(f"Guardado en: {salida}")


if __name__ == "__main__":
    main()
