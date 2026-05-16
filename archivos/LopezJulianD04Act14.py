import random
import time
import os
import math
import msvcrt

MEMORIA_TOTAL = 240
TAM_MARCO = 5
NUM_MARCOS = MEMORIA_TOTAL // TAM_MARCO
MARCOS_SO = 4

marcos = [None] * NUM_MARCOS

# Reservar memoria para el SO
for i in range(NUM_MARCOS - MARCOS_SO, NUM_MARCOS):
    marcos[i] = "SO"


class Proceso:
    def __init__(self, pid):

        self.pid = pid

        self.tme = random.randint(6, 20)

        # Tamaño del proceso
        self.tamano = random.randint(6, 30)

        # Número de páginas
        self.paginas = math.ceil(self.tamano / TAM_MARCO)

        # Fragmentación interna
        self.fragmentacion = (self.paginas * TAM_MARCO) - self.tamano

        # Marcos asignados
        self.marcos = []

        self.transcurrido = 0
        self.estado = "Nuevo"

        self.resultado = None
        self.error = False

        # Tiempos
        self.t_llegada = None
        self.t_finalizacion = None
        self.t_retorno = None
        self.t_respuesta = None
        self.t_servicio = 0
        self.t_espera = 0

        self.primera = True

        self.tiempo_bloqueado = 0

        self.quantum = 0

        self.op, self.a, self.b = self.generar_operacion()

    def generar_operacion(self):

        operaciones = ['+', '-', '*', '/', '%', '**']

        op = random.choice(operaciones)

        a = random.randint(1, 20)
        b = random.randint(1, 20)

        if op in ['/', '%']:
            b = random.randint(1, 20)

        return op, a, b

    def calcular(self):

        try:
            return eval(f"{self.a}{self.op}{self.b}")
        except:
            return "ERROR"


# =========================
# MEMORIA
# =========================

def marcos_libres():

    return [i for i in range(NUM_MARCOS) if marcos[i] is None]


def asignar_memoria(proceso):

    libres = marcos_libres()

    if len(libres) >= proceso.paginas:

        for i in range(proceso.paginas):

            marco = libres[i]

            marcos[marco] = proceso.pid

            proceso.marcos.append(marco)

        return True

    return False


def liberar_memoria(proceso):

    for m in proceso.marcos:
        marcos[m] = None

    proceso.marcos.clear()


# =========================
# VISUAL
# =========================

def limpiar():
    os.system("cls")


def mostrar_memoria():

    print("\n================ MEMORIA =================\n")

    for i in range(NUM_MARCOS):

        contenido = marcos[i]

        if contenido == "SO":

            txt = "SO"

        elif contenido is None:

            txt = "Libre"

        else:

            proceso = next((p for p in todos if p.pid == contenido), None)

            if proceso:

                ultimo_marco = proceso.marcos[-1]

                # Mostrar fragmentación
                if i == ultimo_marco and proceso.fragmentacion > 0:

                    txt = f"P{contenido}({proceso.fragmentacion})"

                else:

                    txt = f"P{contenido}"

            else:

                txt = f"P{contenido}"

        print(f"[{i:02}:{txt:^10}]", end=" ")

        if (i + 1) % 4 == 0:
            print()

    print()

    # Fragmentación total
    fragmentacion_total = sum(
        p.fragmentacion
        for p in todos
        if p.estado != "Nuevo"
    )

    print(f"Fragmentación total: {fragmentacion_total}")


def tabla_paginas(procesos):

    limpiar()

    print("=============== TABLA DE PAGINAS ===============\n")

    for p in procesos:

        print(
            f"Proceso {p.pid} | "
            f"Marcos: {p.marcos} | "
            f"Tamaño: {p.tamano} | "
            f"Páginas: {p.paginas} | "
            f"Fragmentación: {p.fragmentacion}"
        )

    print("\nMarcos libres:", marcos_libres())

    print("\nPresiona 'C' para continuar...")

    while True:

        if msvcrt.kbhit():

            if msvcrt.getch().decode().lower() == 'c':
                break


def mostrar_bcp(procesos, reloj):

    limpiar()

    print("=============== TABLA DE PROCESOS (BCP) ===============\n")

    encabezado = (
        f"{'ID':<4}"
        f"{'ESTADO':<12}"
        f"{'OP':<12}"
        f"{'TLL':<6}"
        f"{'TF':<6}"
        f"{'TS':<6}"
        f"{'TE':<6}"
        f"{'TR':<6}"
        f"{'TRES':<6}"
        f"{'TTB':<6}"
    )

    print(encabezado)

    print("-" * len(encabezado))

    for p in procesos:

        operacion = f"{p.a}{p.op}{p.b}"

        estado = p.estado

        if p.estado == "Terminado":
            estado = "ERROR" if p.error else "OK"

        tll = p.t_llegada if p.t_llegada is not None else "-"
        tf = p.t_finalizacion if p.t_finalizacion is not None else "-"
        tr = p.t_retorno if p.t_retorno is not None else "-"
        tres = p.t_respuesta if p.t_respuesta is not None else "-"

        # Tiempo espera
        if p.estado == "Terminado":

            te = p.t_espera

        elif p.t_llegada is not None:

            te = reloj - p.t_llegada - p.t_servicio

        else:

            te = "-"

        # Tiempo bloqueado
        ttb = "-"

        if p.estado == "Bloqueado":
            ttb = 8 - p.tiempo_bloqueado

        print(
            f"{p.pid:<4}"
            f"{estado:<12}"
            f"{operacion:<12}"
            f"{tll:<6}"
            f"{tf:<6}"
            f"{p.t_servicio:<6}"
            f"{te:<6}"
            f"{tr:<6}"
            f"{tres:<6}"
            f"{ttb:<6}"
        )

    print("\nPresiona 'C' para continuar...")

    while True:

        if msvcrt.kbhit():

            if msvcrt.getch().decode().lower() == 'c':
                break


# =========================
# INICIO
# =========================

n = int(input("Procesos iniciales: "))
quantum_max = int(input("Quantum: "))

reloj = 0

contador_pid = n

nuevos = [Proceso(i + 1) for i in range(n)]

listos = []
bloqueados = []
terminados = []

todos = nuevos.copy()

ejecucion = None

pausa = False


# =========================
# CICLO PRINCIPAL
# =========================

while True:

    # ADMITIR A MEMORIA
    for p in nuevos[:]:

        if asignar_memoria(p):

            p.estado = "Listo"

            p.t_llegada = reloj

            listos.append(p)

            nuevos.remove(p)

    # DESBLOQUEAR
    for p in bloqueados[:]:

        p.tiempo_bloqueado += 1

        if p.tiempo_bloqueado >= 8:

            p.estado = "Listo"

            p.tiempo_bloqueado = 0

            listos.append(p)

            bloqueados.remove(p)

    # CPU
    if not ejecucion and listos:

        ejecucion = listos.pop(0)

        ejecucion.estado = "Ejecución"

        ejecucion.quantum = 0

        if ejecucion.primera:

            ejecucion.t_respuesta = reloj - ejecucion.t_llegada

            ejecucion.primera = False

    limpiar()

    print("========== ROUND ROBIN + PAGINACION ==========\n")

    print(f"Nuevos: {len(nuevos)}")

    if nuevos:

        print(
            f"Siguiente -> "
            f"ID:{nuevos[0].pid} "
            f"Tamaño:{nuevos[0].tamano}"
        )

    print(f"\nQuantum: {quantum_max}")

    print(f"Reloj Global: {reloj}")

    mostrar_memoria()

    print("\n=============== EJECUCIÓN ===============")

    if ejecucion:

        print(f"ID: {ejecucion.pid}")

        print(
            f"Operación: "
            f"{ejecucion.a}"
            f"{ejecucion.op}"
            f"{ejecucion.b}"
        )

        print(f"TME: {ejecucion.tme}")

        print(f"TT: {ejecucion.transcurrido}")

        print(f"TR: {ejecucion.tme - ejecucion.transcurrido}")

        print(f"Quantum usado: {ejecucion.quantum}")

        print(f"Tamaño: {ejecucion.tamano}")

        print(f"Páginas: {ejecucion.paginas}")

        print(f"Fragmentación: {ejecucion.fragmentacion}")

    else:

        print("Ningún proceso")

    print("\n=============== LISTOS ===============")

    for p in listos:

        print(
            f"P{p.pid} | "
            f"TME:{p.tme} | "
            f"TT:{p.transcurrido}"
        )

    print("\n=============== BLOQUEADOS ===============")

    for p in bloqueados:

        print(
            f"P{p.pid} | "
            f"TB:{p.tiempo_bloqueado}"
        )

    print("\n=============== TERMINADOS ===============")

    for p in terminados:

        resultado = "ERROR" if p.error else p.resultado

        print(f"P{p.pid} -> {resultado}")

    print("\nTeclas:")
    print("I = Bloqueado")
    print("E = Error")
    print("P = Pausa")
    print("C = Continuar")
    print("N = Nuevo proceso")
    print("B = BCP")
    print("T = Tabla páginas")

    # =========================
    # TECLAS
    # =========================

    if msvcrt.kbhit():

        tecla = msvcrt.getch().decode().lower()

        # INTERRUPCIÓN
        if tecla == 'i' and ejecucion:

            ejecucion.estado = "Bloqueado"

            bloqueados.append(ejecucion)

            ejecucion = None

        # ERROR
        elif tecla == 'e' and ejecucion:

            p = ejecucion

            p.error = True

            p.t_finalizacion = reloj

            p.t_servicio = p.transcurrido

            p.t_retorno = reloj - p.t_llegada

            p.t_espera = p.t_retorno - p.t_servicio

            p.estado = "Terminado"

            liberar_memoria(p)

            terminados.append(p)

            ejecucion = None

        # PAUSA
        elif tecla == 'p':

            pausa = True

        # CONTINUAR
        elif tecla == 'c':

            pausa = False

        # NUEVO PROCESO
        elif tecla == 'n':

            contador_pid += 1

            nuevo = Proceso(contador_pid)

            nuevos.append(nuevo)

            todos.append(nuevo)

        # BCP
        elif tecla == 'b':

            pausa = True

            mostrar_bcp(todos, reloj)

            pausa = False

        # TABLA PAGINAS
        elif tecla == 't':

            pausa = True

            tabla_paginas(todos)

            pausa = False

    if pausa:

        time.sleep(1)

        continue

    # =========================
    # EJECUCIÓN
    # =========================

    if ejecucion:

        p = ejecucion

        p.transcurrido += 1

        p.t_servicio += 1

        p.quantum += 1

        # TERMINA
        if p.transcurrido >= p.tme:

            p.resultado = p.calcular()

            p.t_finalizacion = reloj + 1

            p.t_retorno = p.t_finalizacion - p.t_llegada

            p.t_espera = p.t_retorno - p.t_servicio

            p.estado = "Terminado"

            liberar_memoria(p)

            terminados.append(p)

            ejecucion = None

        # CAMBIO POR QUANTUM
        elif p.quantum >= quantum_max:

            p.estado = "Listo"

            listos.append(p)

            ejecucion = None

    reloj += 1

    time.sleep(1)

    # FIN
    if len(terminados) == len(todos):
        break

print("\nFIN DEL PROGRAMA")

input("Presiona Enter para salir...")