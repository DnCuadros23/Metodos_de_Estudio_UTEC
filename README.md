# Métodos de estudio y notas en estudiantes de UTEC

Proyecto de data science que analiza, a partir de una encuesta propia a estudiantes de UTEC, qué métodos de estudio se asocian con mejores notas finales. Compara cursos candado y no candado, y distingue tipos de curso (programación, ciencias, humanidades). Se controla por horas de estudio, asistencia y anticipación al examen. Los resultados hablan de asociaciones, no de causas, y se publican solo de forma agregada.

**Autor:** Denilson Cuadros Villegas

## Encuesta

[Responder la encuesta](https://docs.google.com/forms/d/e/1FAIpQLSd4DzXlPJYFjeA4QIZ-DlCAId9DQcH9qNNYd1CdZwcq2Au29g/viewform)

## Estado

Recolección de datos en curso.

## Estructura

```
data/
  raw/          datos originales (no se suben)
  processed/    datos limpios (no se suben)
src/            scripts de Python (limpieza, análisis, gráficos)
figures/        gráficos agregados del informe
informe.qmd     informe en Quarto
_quarto.yml     configuración de Quarto
docs/           HTML publicado en GitHub Pages
requirements.txt
```

## Cómo reproducir

1. Crear y activar un entorno virtual e instalar dependencias:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Colocar los datos de la encuesta en `data/raw/` (no incluidos en el repositorio).
3. Ejecutar los scripts de `src/` en orden.
4. Abrir `informe.qmd` en RStudio y presionar Render (o usar `quarto render` si Quarto ya está instalado).

## Privacidad

Las respuestas individuales de la encuesta no se publican. Solo se muestran resultados agregados y nunca de grupos con menos de 5 personas.
