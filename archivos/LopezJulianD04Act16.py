import random
import time
import os
import math
import msvcrt

# =========================================
# CONFIGURACION MEMORIA
# =========================================

MEMORIA_TOTAL = 240
TAM_MARCO = 5
NUM_MARCOS = MEMORIA_TOTAL // TAM_MARCO
MARCOS_SO = 4

marcos = [None] * NUM_MARCOS

# SO ocupa los ultimos 4 marcos
for i in range(NUM_MARCOS - MARCOS_SO, NUM_MARCOS):
    marcos[i] = "SO"


# =========================================
# CLASE PROCESO
# =========================================

class Proceso:

    def __init__(self, pid):

        self.pid = pid

        self.tme = random.randint(6, 20)

        self.tamano = random.randint(6, 30)

        self.paginas = math.ceil(self.tamano / TAM_MARCO)

        self.fragmentacion = (self.paginas * TAM_MARCO) - self.tamano

        self.marcos = []

        self.transcurrido = 0

        self.estado = "Nuevo"

        self.resultado = None

        self.error = False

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


# =========================================
# MEMORIA
# =========================================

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


# =========================================
# ARCHIVO SUSPENDIDOS
# =========================================

def guardar_suspendidos():

    # Ruta de la carpeta donde esta el programa
    carpeta_programa = os.path.dirname(os.path.abspath(__file__))

    ruta_archivo = os.path.join(
        carpeta_programa,
        "suspendidos.txt"
    )

    with open(ruta_archivo, "w", encoding="utf-8") as archivo:

        archivo.write("========= PROCESOS SUSPENDIDOS =========\n\n")

        if not suspendidos:

            archivo.write("No hay procesos suspendidos.\n")

        else:

            for p in suspendidos:

                archivo.write(
                    f"ID: {p.pid}\n"
                    f"Tamaño: {p.tamano}\n"
                    f"TME: {p.tme}\n"
                    f"Estado: {p.estado}\n"
                    f"Operacion: {p.a}{p.op}{p.b}\n"
                    f"Paginas: {p.paginas}\n"
                    f"Marcos: {p.marcos}\n"
                    f"Fragmentacion: {p.fragmentacion}\n"
                    f"Tiempo transcurrido: {p.transcurrido}\n"
                    f"--------------------------------------\n"
                )

# =========================================
# VISUAL
# =========================================

def limpiar():
    os.system("cls")


def mostrar_memoria():

    print("\n====================== MEMORIA ======================\n")

    for i in range(NUM_MARCOS):

        contenido = marcos[i]

        if contenido == "SO":

            texto = "SO"

        elif contenido is None:

            texto = "Libre"

        else:

            proceso = next((p for p in todos if p.pid == contenido), None)

            if proceso:

                ultimo = proceso.marcos[-1]

                if i == ultimo and proceso.fragmentacion > 0:

                    texto = f"P{contenido} F{proceso.fragmentacion}"

                else:

                    texto = f"P{contenido}"

            else:

                texto = f"P{contenido}"

        print(f"[{i:02}:{texto:^10}]", end=" ")

        if (i + 1) % 6 == 0:
            print()

    print()

    frag_total = sum(
        p.fragmentacion
        for p in todos
        if p.estado != "Nuevo"
    )

    print(f"\nFragmentacion total: {frag_total}")


def tabla_paginas(procesos):

    limpiar()

    print("=============== TABLA DE PAGINAS ===============\n")

    print(
        f"{'ID':<5}"
        f"{'TAM':<8}"
        f"{'PAGS':<8}"
        f"{'FRAG':<8}"
        f"{'MARCOS':<30}"
        f"{'ESTADO':<15}"
    )

    print("-" * 80)

    for p in procesos:

        print(
            f"{p.pid:<5}"
            f"{p.tamano:<8}"
            f"{p.paginas:<8}"
            f"{p.fragmentacion:<8}"
            f"{str(p.marcos):<30}"
            f"{p.estado:<15}"
        )

    print("\nMarcos libres:", marcos_libres())

    print("\nPresiona C para continuar...")

    while True:

        if msvcrt.kbhit():

            tecla = msvcrt.getch().decode().lower()

            if tecla == 'c':
                break


def mostrar_bcp(procesos, reloj):

    limpiar()

    print("========================= BCP =========================\n")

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

        if p.estado == "Terminado":

            te = p.t_espera

        elif p.t_llegada is not None:

            te = reloj - p.t_llegada - p.t_servicio

        else:

            te = "-"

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

    print("\nPresiona C para continuar...")

    while True:

        if msvcrt.kbhit():

            tecla = msvcrt.getch().decode().lower()

            if tecla == 'c':
                break


# =========================================
# DATOS INICIALES
# =========================================

n = int(input("Procesos iniciales: "))
quantum_max = int(input("Quantum: "))

reloj = 0

contador_pid = n

nuevos = [Proceso(i + 1) for i in range(n)]

listos = []

bloqueados = []

suspendidos = []

terminados = []

todos = nuevos.copy()

ejecucion = None

pausa = False


# =========================================
# CICLO PRINCIPAL
# =========================================

while True:

    # =====================================
    # ADMITIR NUEVOS
    # =====================================

    for p in nuevos[:]:

        if asignar_memoria(p):

            p.estado = "Listo"

            p.t_llegada = reloj

            listos.append(p)

            nuevos.remove(p)

    # =====================================
    # DESBLOQUEAR
    # =====================================

    for p in bloqueados[:]:

        p.tiempo_bloqueado += 1

        if p.tiempo_bloqueado >= 8:

            p.estado = "Listo"

            p.tiempo_bloqueado = 0

            listos.append(p)

            bloqueados.remove(p)

    # =====================================
    # CPU
    # =====================================

    if not ejecucion and listos:

        ejecucion = listos.pop(0)

        ejecucion.estado = "Ejecucion"

        ejecucion.quantum = 0

        if ejecucion.primera:

            ejecucion.t_respuesta = (
                reloj - ejecucion.t_llegada
            )

            ejecucion.primera = False

    # =====================================
    # PANTALLA
    # =====================================

    limpiar()

    print("=" * 120)
    print("             ROUND ROBIN + PAGINACION + SUSPENDIDOS")
    print("=" * 120)

    print(
        f"Reloj: {reloj}   "
        f"Quantum: {quantum_max}   "
        f"Nuevos: {len(nuevos)}   "
        f"Suspendidos: {len(suspendidos)}"
    )

    if nuevos:

        print(
            f"Siguiente nuevo -> "
            f"P{nuevos[0].pid} "
            f"Tam:{nuevos[0].tamano}"
        )

    if suspendidos:

        print(
            f"Siguiente suspendido -> "
            f"P{suspendidos[0].pid} "
            f"Tam:{suspendidos[0].tamano}"
        )

    mostrar_memoria()

    # =====================================
    # SECCIONES HORIZONTALES
    # =====================================

    print("\n" + "=" * 120)

    # EJECUCION
    ejecucion_txt = "NINGUNO"

    if ejecucion:

        ejecucion_txt = (
            f"P{ejecucion.pid} | "
            f"{ejecucion.a}{ejecucion.op}{ejecucion.b} | "
            f"TME:{ejecucion.tme} | "
            f"TT:{ejecucion.transcurrido} | "
            f"TR:{ejecucion.tme - ejecucion.transcurrido} | "
            f"Q:{ejecucion.quantum} | "
            f"TAM:{ejecucion.tamano} | "
            f"FRAG:{ejecucion.fragmentacion}"
        )

    print(f"EJECUCION : {ejecucion_txt}")

    # LISTOS
    listos_txt = " | ".join(
        [
            f"P{p.pid}(TT:{p.transcurrido})"
            for p in listos
        ]
    )

    if listos_txt == "":
        listos_txt = "VACIO"

    print(f"LISTOS    : {listos_txt}")

    # BLOQUEADOS
    bloqueados_txt = " | ".join(
        [
            f"P{p.pid}(TB:{p.tiempo_bloqueado})"
            for p in bloqueados
        ]
    )

    if bloqueados_txt == "":
        bloqueados_txt = "VACIO"

    print(f"BLOQUEADOS: {bloqueados_txt}")

    # SUSPENDIDOS
    suspendidos_txt = " | ".join(
        [
            f"P{p.pid}(Tam:{p.tamano})"
            for p in suspendidos
        ]
    )

    if suspendidos_txt == "":
        suspendidos_txt = "VACIO"

    print(f"SUSPEND   : {suspendidos_txt}")

    # TERMINADOS
    terminados_txt = " | ".join(
        [
            f"P{p.pid}(ERROR)"
            if p.error
            else f"P{p.pid}={p.resultado}"
            for p in terminados
        ]
    )

    if terminados_txt == "":
        terminados_txt = "VACIO"

    print(f"TERMINADOS: {terminados_txt}")

    print("=" * 120)

    print(
        "\n[I] Bloquear   "
        "[E] Error   "
        "[P] Pausa   "
        "[C] Continuar   "
        "[N] Nuevo   "
        "[B] BCP   "
        "[T] Tabla paginas   "
        "[S] Suspender   "
        "[R] Regresar"
    )

    # =====================================
    # TECLAS
    # =====================================

    if msvcrt.kbhit():

        tecla = msvcrt.getch().decode().lower()

        # BLOQUEAR
        if tecla == 'i' and ejecucion:

            ejecucion.estado = "Bloqueado"

            ejecucion.tiempo_bloqueado = 0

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

        # NUEVO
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

        # SUSPENDER
        elif tecla == 's':

            if bloqueados:

                p = bloqueados.pop(0)

                p.estado = "Suspendido"

                liberar_memoria(p)

                suspendidos.append(p)

                guardar_suspendidos()

        # REGRESAR
        elif tecla == 'r':

            if suspendidos:

                p = suspendidos[0]

                libres = marcos_libres()

                if len(libres) >= p.paginas:

                    suspendidos.pop(0)

                    asignar_memoria(p)

                    p.estado = "Listo"

                    listos.append(p)

                    guardar_suspendidos()

    # =====================================
    # PAUSA
    # =====================================

    if pausa:

        time.sleep(1)

        continue

    # =====================================
    # EJECUTAR CPU
    # =====================================

    if ejecucion:

        p = ejecucion

        p.transcurrido += 1

        p.t_servicio += 1

        p.quantum += 1

        # TERMINA
        if p.transcurrido >= p.tme:

            p.resultado = p.calcular()

            p.t_finalizacion = reloj + 1

            p.t_retorno = (
                p.t_finalizacion - p.t_llegada
            )

            p.t_espera = (
                p.t_retorno - p.t_servicio
            )

            p.estado = "Terminado"

            liberar_memoria(p)

            terminados.append(p)

            ejecucion = None

        # CAMBIO QUANTUM
        elif p.quantum >= quantum_max:

            p.estado = "Listo"

            listos.append(p)

            ejecucion = None

    reloj += 1

    time.sleep(1)

    # =====================================
    # FIN
    # =====================================

    if (
        len(terminados) == len(todos)
        and not suspendidos
    ):

        break

print("\nFIN DEL PROGRAMA")

input("Presiona ENTER para salir...")