"""Lee expresiones regulares, las convierte a postfix y dibuja sus árboles."""

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

from shunting_yard import BINARIOS, ErrorRegex, convertir, es_operando, mostrar


@dataclass
class Nodo:
    """Nodo del árbol sintáctico de una expresión regular."""

    valor: str
    izquierdo: "Nodo | None" = None
    derecho: "Nodo | None" = None


def construir_arbol(postfix):
    """Construye el árbol sintáctico consumiendo tokens postfix."""
    pila = []
    pasos = []

    for numero, token in enumerate(postfix, 1):
        if es_operando(token):
            pila.append(Nodo(token))
            accion = f"crear hoja '{token}'"
        elif token == "*":
            if not pila:
                raise ErrorRegex("postfix inválido: '*' no tiene operando")
            pila.append(Nodo(token, izquierdo=pila.pop()))
            accion = "crear nodo unario '*'"
        elif token in BINARIOS:
            if len(pila) < 2:
                raise ErrorRegex(f"postfix inválido: '{token}' no tiene dos operandos")
            derecho = pila.pop()
            izquierdo = pila.pop()
            pila.append(Nodo(token, izquierdo, derecho))
            accion = f"crear nodo binario '{token}'"
        else:
            raise ErrorRegex(f"operador postfix desconocido: '{token}'")
        pasos.append(f"{numero:02}. {token} → {accion}; nodos en pila={len(pila)}")

    if len(pila) != 1:
        raise ErrorRegex("postfix inválido: no produce un único árbol")
    return pila[0], pasos


def arbol_como_texto(raiz):
    """Representación textual para consola y entornos sin interfaz gráfica."""
    lineas = []

    def recorrer(nodo, prefijo="", ultimo=True):
        lineas.append(prefijo + ("└── " if ultimo else "├── ") + nodo.valor)
        hijos = [hijo for hijo in (nodo.izquierdo, nodo.derecho) if hijo]
        for i, hijo in enumerate(hijos):
            recorrer(
                hijo,
                prefijo + ("    " if ultimo else "│   "),
                i == len(hijos) - 1,
            )

    recorrer(raiz)
    return "\n".join(lineas)


def altura(nodo):
    if nodo is None:
        return 0
    return 1 + max(altura(nodo.izquierdo), altura(nodo.derecho))


def contar_hojas(nodo):
    if nodo is None:
        return 0
    if nodo.izquierdo is None and nodo.derecho is None:
        return 1
    return contar_hojas(nodo.izquierdo) + contar_hojas(nodo.derecho)


def dibujar_arbol(canvas, raiz):
    """Dibuja un árbol en un Canvas de tkinter."""
    ancho = max(900, contar_hojas(raiz) * 85)
    alto = max(500, altura(raiz) * 100)
    canvas.configure(scrollregion=(0, 0, ancho, alto))

    posiciones = {}
    siguiente_x = [55]

    def posicionar(nodo, nivel=0):
        if nodo is None:
            return None
        izquierda = posicionar(nodo.izquierdo, nivel + 1)
        derecha = posicionar(nodo.derecho, nivel + 1)
        if izquierda is None and derecha is None:
            x = siguiente_x[0]
            siguiente_x[0] += 85
        elif derecha is None:
            x = izquierda[0]
        elif izquierda is None:
            x = derecha[0]
        else:
            x = (izquierda[0] + derecha[0]) / 2
        posiciones[id(nodo)] = (x, 55 + nivel * 95)
        return posiciones[id(nodo)]

    posicionar(raiz)

    def dibujar_conexiones(nodo):
        x, y = posiciones[id(nodo)]
        for hijo in (nodo.izquierdo, nodo.derecho):
            if hijo:
                hx, hy = posiciones[id(hijo)]
                canvas.create_line(x, y + 22, hx, hy - 22, width=2, fill="#64748b")
                dibujar_conexiones(hijo)

    def dibujar_nodos(nodo):
        x, y = posiciones[id(nodo)]
        radio = 23
        color = "#dbeafe" if es_operando(nodo.valor) else "#fef3c7"
        canvas.create_oval(
            x - radio,
            y - radio,
            x + radio,
            y + radio,
            fill=color,
            outline="#1e3a5f",
            width=2,
        )
        canvas.create_text(x, y, text=nodo.valor, font=("Segoe UI", 12, "bold"))
        for hijo in (nodo.izquierdo, nodo.derecho):
            if hijo:
                dibujar_nodos(hijo)

    dibujar_conexiones(raiz)
    dibujar_nodos(raiz)


def mostrar_ventana(resultados):
    """Abre una pestaña desplazable por cada expresión procesada."""
    import tkinter as tk
    from tkinter import ttk

    ventana = tk.Tk()
    ventana.title("Problema 1 - Árboles sintácticos")
    ventana.geometry("1100x700")
    cuaderno = ttk.Notebook(ventana)
    cuaderno.pack(fill="both", expand=True)

    for numero, regex, raiz in resultados:
        marco = ttk.Frame(cuaderno)
        cuaderno.add(marco, text=f"Línea {numero}")
        ttk.Label(marco, text=regex, font=("Segoe UI", 12, "bold")).pack(pady=8)
        contenedor = ttk.Frame(marco)
        contenedor.pack(fill="both", expand=True)
        canvas = tk.Canvas(contenedor, background="white")
        barra_x = ttk.Scrollbar(contenedor, orient="horizontal", command=canvas.xview)
        barra_y = ttk.Scrollbar(contenedor, orient="vertical", command=canvas.yview)
        canvas.configure(xscrollcommand=barra_x.set, yscrollcommand=barra_y.set)
        barra_x.pack(side="bottom", fill="x")
        barra_y.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        dibujar_arbol(canvas, raiz)

    ventana.mainloop()


def procesar(lineas):
    """Procesa las líneas y devuelve el reporte y los árboles válidos."""
    bloques = []
    resultados = []
    hubo_error = False

    for numero, regex in enumerate(lineas, 1):
        regex = regex.strip()
        if not regex or regex.startswith("#"):
            continue
        try:
            normalizada, postfix, cambios, pasos_conversion = convertir(regex)
            raiz, pasos_arbol = construir_arbol(postfix)
            bloque = [
                "=" * 72,
                f"EXPRESIÓN {numero}: {regex}",
                f"INFIX NORMALIZADA: {mostrar(normalizada)}",
            ]
            if cambios:
                bloque.extend(["SIMPLIFICACIONES:", *[f"  {c}" for c in cambios]])
            bloque.extend(
                [
                    "CONVERSIÓN A POSTFIX:",
                    *[f"  {paso}" for paso in pasos_conversion],
                    f"POSTFIX: {mostrar(postfix)}",
                    "CONSTRUCCIÓN DEL ÁRBOL:",
                    *[f"  {paso}" for paso in pasos_arbol],
                    "ÁRBOL SINTÁCTICO:",
                    arbol_como_texto(raiz),
                ]
            )
            resultados.append((numero, regex, raiz))
        except ErrorRegex as error:
            hubo_error = True
            bloque = ["=" * 72, f"EXPRESIÓN {numero}: {regex}", f"ERROR: {error}"]
        bloques.append("\n".join(bloque))

    if not bloques:
        return "El archivo no contiene expresiones.", [], True
    return "\n\n".join(bloques), resultados, hubo_error


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(
        description="Convierte regex infix a postfix y genera sus árboles sintácticos."
    )
    parser.add_argument(
        "archivo",
        nargs="?",
        type=Path,
        default=Path(__file__).with_name("expresiones.txt"),
        help="archivo de texto con una expresión regular por línea",
    )
    parser.add_argument(
        "--sin-gui", action="store_true", help="no abrir la ventana de árboles"
    )
    args = parser.parse_args()

    try:
        lineas = args.archivo.read_text(encoding="utf-8").splitlines()
    except OSError as error:
        parser.error(str(error))

    reporte, resultados, hubo_error = procesar(lineas)
    print(reporte)
    if resultados and not args.sin_gui:
        try:
            mostrar_ventana(resultados)
        except Exception as error:
            print(f"\nNo se pudo abrir la ventana: {error}", file=sys.stderr)
            print("Los árboles se mostraron en formato de texto.", file=sys.stderr)
            return 1
    return int(hubo_error)


if __name__ == "__main__":
    raise SystemExit(main())
