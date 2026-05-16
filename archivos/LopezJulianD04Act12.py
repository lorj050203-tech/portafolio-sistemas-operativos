import threading
import random
import time
import tkinter as tk
from tkinter import messagebox

TAM = 18

buffer = [" "] * TAM
in_pos = 0
out_pos = 0
ejecutando = True

espacios = threading.Semaphore(TAM)
productos = threading.Semaphore(0)
mutex = threading.Lock()
turno_productor = threading.Semaphore(1)
turno_consumidor = threading.Semaphore(0)

ventana = tk.Tk()
ventana.title("Productor - Consumidor")
ventana.geometry("700x500")
ventana.resizable(False, False)

# 👉 Salir con tecla ESC
def cerrar(event=None):
    global ejecutando
    ejecutando = False
    ventana.destroy()

ventana.bind("<Escape>", cerrar)

titulo = tk.Label(ventana, text="BUFFER ", font=("Arial", 16, "bold"))
titulo.pack(pady=10)

frame_buffer = tk.Frame(ventana)
frame_buffer.pack()

labels_buffer = []

for i in range(TAM):
    lbl = tk.Label(frame_buffer, text=f"{i+1}\n ", width=6, height=3,
                   borderwidth=2, relief="solid", font=("Arial", 10))
    lbl.grid(row=i//6, column=i%6, padx=5, pady=5)
    labels_buffer.append(lbl)

estado_productor = tk.Label(ventana, text="Productor: ---", font=("Arial", 12))
estado_productor.pack(pady=10)

estado_consumidor = tk.Label(ventana, text="Consumidor: ---", font=("Arial", 12))
estado_consumidor.pack(pady=5)

def actualizar_buffer():
    for i in range(TAM):
        labels_buffer[i].config(text=f"{i+1}\n{buffer[i]}")

def productor():
    global in_pos

    while ejecutando:

        turno_productor.acquire()

        estado_productor.config(text="Productor: Durmiendo...")
        time.sleep(random.randint(1, 3))

        cantidad = random.randint(3, 6)
        estado_productor.config(text=f"Productor: Produciendo {cantidad}")

        for i in range(cantidad):
            if not ejecutando:
                break

            espacios.acquire()
            mutex.acquire()

            elemento = random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ123456789@#$%")
            buffer[in_pos] = elemento
            in_pos = (in_pos + 1) % TAM

            mutex.release()
            productos.release()

            estado_productor.config(text=f"Productor: Produciendo ({i+1}/{cantidad})")
            actualizar_buffer()
            time.sleep(0.5)

        estado_productor.config(text="Productor: Trabajo completado")

        turno_consumidor.release()

def consumidor():
    global out_pos

    while ejecutando:

        turno_consumidor.acquire()

        estado_consumidor.config(text="Consumidor: Durmiendo...")
        time.sleep(random.randint(1, 3))

        disponibles = productos._value

        if disponibles < 3:
            estado_consumidor.config(text="Consumidor: Esperando mínimo 3 productos")
            turno_productor.release()
            continue

        cantidad = random.randint(3, 6)

        if cantidad > disponibles:
            cantidad = disponibles

        estado_consumidor.config(text=f"Consumidor: Consumiendo {cantidad}")

        for i in range(cantidad):
            if not ejecutando:
                break

            productos.acquire()
            mutex.acquire()

            buffer[out_pos] = " "
            out_pos = (out_pos + 1) % TAM

            mutex.release()
            espacios.release()

            estado_consumidor.config(
                text=f"Consumidor: Consumiendo ({i+1}/{cantidad})"
            )

            actualizar_buffer()
            time.sleep(0.5)

        estado_consumidor.config(text="Consumidor: Trabajo completado")

        turno_productor.release()

threading.Thread(target=productor, daemon=True).start()
threading.Thread(target=consumidor, daemon=True).start()

ventana.mainloop()