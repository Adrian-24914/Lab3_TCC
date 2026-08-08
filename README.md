# Problema 1: árbol sintáctico de expresiones regulares

El programa lee una expresión regular por línea desde `expresiones.txt`, aplica
las simplificaciones de `+` y `?`, agrega la concatenación explícita `·`,
produce la expresión postfix y construye un árbol sintáctico con objetos
`Nodo`. La conversión se reutiliza desde `shunting_yard.py` y la construcción y
visualización del árbol se encuentra en `syntax_tree.py`.

## Ejecución

```powershell
python syntax_tree.py
```

Se imprime la ejecución completa en consola y se abre una ventana de `tkinter`
con una pestaña para cada árbol. Para procesar otro archivo:

```powershell
python syntax_tree.py ruta\otro_archivo.txt
```

Para ejecutar únicamente en consola (útil en un entorno sin pantalla):

```powershell
python syntax_tree.py --sin-gui
```

Se admiten `|`, concatenación implícita, `*`, `+`, `?`, paréntesis, `ε`, escapes
y clases de caracteres. El operador `·` es interno y no debe escribirse en el
archivo de entrada.
