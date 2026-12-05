"""Asignación de tipo_curso a partir del nombre normalizado del curso.

El diccionario es editable: agrega nombres (o variantes) a la lista de su categoría.
Todo curso que no esté en el diccionario recibe "Revisar" y se clasifica a mano.
Las claves se comparan sin tildes, en minúsculas y sin espacios repetidos.
"""
import re
import unicodedata

REVISAR = "Revisar"

# Categoría -> nombres de curso (y variantes comunes).
TIPOS = {
    "programacion": [
        "Programación I", "Programación II", "Programación III",
        "Algoritmos y Estructuras de Datos", "Análisis y Diseño de Algoritmos",
        "Base de Datos", "Base de Datos 1", "Base de Datos 2",
        "Desarrollo Basado en Plataformas", "Arquitectura de Computadoras",
        "Cloud Computing", "Sistemas Operativos", "Redes", "Ingeniería de Software",
        "Machine Learning", "Introducción a la Ciencia de Datos",
        "Análisis Computacional de Datos",
    ],
    # Ciencias: matemática, estadística, ciencias básicas e ingeniería aplicada.
    "ciencias": [
        "Cálculo de una variable", "Cálculo vectorial", "Álgebra lineal",
        "Ecuaciones Diferenciales", "Ecuaciones Diferenciales Ordinarias",
        "Matemáticas discretas", "Métodos numéricos", "Optimización",
        "Estadística", "Estadística y Probabilidades", "Estadística II",
        "Física I", "Física II", "Óptica y Ondas", "Química general", "Biología",
        "Circuitos eléctricos", "Electrónica analógica", "Electrónica digital",
        "Analógicos", "Termodinámica", "Estática", "Mecánica de materiales", "Control",
    ],
    # Humanidades: formación general y gestión / negocios.
    "humanidades": [
        "Perú", "Economía", "HACKS", "Comunicación", "Arte y Tecnología", "Ética",
        "Empresa y Consumidor", "Finanzas", "Evaluación Financiera de Proyectos",
        "Contabilidad", "Marketing",
    ],
}


def _clave(nombre):
    """Minúsculas, sin tildes y sin espacios repetidos."""
    t = unicodedata.normalize("NFD", str(nombre))
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", t).strip().lower()


_INDICE = {_clave(n): tipo for tipo, nombres in TIPOS.items() for n in nombres}


def asignar_tipo(curso):
    """Devuelve el código de tipo_curso o "Revisar" si el curso no está en el diccionario."""
    return _INDICE.get(_clave(curso), REVISAR)
