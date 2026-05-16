import random
import time
import os
import msvcrt

# ==========================
# CLASE PROCESO
# ==========================
class Proceso:
    def __init__(self, pid):
        self.pid = pid
        self.tme = random.randint(6, 20)
        self.transcurrido = 0
        self.estado = "Nuevo"
        self.resultado = None
        self.error = False

        # tiempos
        self.t_llegada = None
        self.t_finalizacion = None
        self.t_retorno = None
        self.t_respuesta = None
        self.t_espera = 0
        self.t_servicio = 0

        self.primera_ejecucion = True
        self.tiempo_bloqueado = 0

        self.operacion, self.a, self.b = self.generar_operacion()

    def generar_operacion(self):
        ops = ['+', '-', '*', '/', '%', '**']
        op = random.choice(ops)
        a = random.randint(1, 20)
        b = random.randint(1, 20)

        if op in ['/', '%']:
            b = random.randint(1, 20)

        return op, a, b

    def calcular(self):
        try:
            return eval(f"{self.a}{self.operacion}{self.b}")
        except:
            return "ERROR"


# ==========================
# FUNCIONES
# ==========================
def limpiar():
    os.system("cls")


def mostrar_bcp(procesos, reloj):
    limpiar()

    print("******** TABLA DE PROCESOS ********\n")

    print(f"{'ID':<4}{'TME':<6}{'TLL':<6}{'TFN':<6}{'TSER':<6}{'TESP':<6}{'TRET':<6}{'TRES':<6}{'TTB':<6}{'ESTADO':<12}")
    print("-" * 70)

    for p in procesos:

        tll = str(p.t_llegada) if p.t_llegada is not None else "-"
        tfn = str(p.t_finalizacion) if p.t_finalizacion is not None else "-"
        tret = str(p.t_retorno) if p.t_retorno is not None else "-"
        tres = str(p.t_respuesta) if p.t_respuesta is not None else "-"

        # ✅ TESP CORRECTO
        if p.estado == "Terminado":
            tesp = p.t_espera
        elif p.t_llegada is not None:
            tesp = reloj - p.t_llegada - p.t_servicio
        else:
            tesp = "-"

        # TTB
        ttb = "-"
        if p.estado == "Bloqueado":
            ttb = str(8 - p.tiempo_bloqueado)

        print(f"{p.pid:<4}{p.tme:<6}{tll:<6}{tfn:<6}{p.t_servicio:<6}{tesp:<6}{tret:<6}{tres:<6}{ttb:<6}{p.estado:<12}")

    print("\nPresione 'C' para continuar...")

    while True:
        if msvcrt.kbhit():
            tecla = msvcrt.getch().decode().lower()
            if tecla == 'c':
                break


# ==========================
# INICIO
# ==========================
while True:
    try:
        n = int(input("Ingrese número de procesos inicial: "))
        if n > 0:
            break
    except:
        print("Entrada inválida")

reloj = 0
contador_pid = n

nuevos = [Proceso(i+1) for i in range(n)]
listos = []
bloqueados = []
terminados = []
todos = nuevos.copy()

en_ejecucion = None
pausado = False

# ==========================
# CICLO PRINCIPAL
# ==========================
while True:

    # ADMITIR A MEMORIA
    while len(listos) + len(bloqueados) + (1 if en_ejecucion else 0) < 5 and nuevos:
        p = nuevos.pop(0)
        p.estado = "Listo"
        p.t_llegada = reloj
        listos.append(p)

    # DESBLOQUEAR
    for p in bloqueados[:]:
        p.tiempo_bloqueado += 1
        if p.tiempo_bloqueado >= 8:
            p.estado = "Listo"
            p.tiempo_bloqueado = 0
            bloqueados.remove(p)
            listos.append(p)

    # FCFS
    if not en_ejecucion and listos:
        en_ejecucion = listos.pop(0)
        en_ejecucion.estado = "Ejecución"

        if en_ejecucion.primera_ejecucion:
            en_ejecucion.t_respuesta = reloj - en_ejecucion.t_llegada
            en_ejecucion.primera_ejecucion = False

    limpiar()

    print("========== SISTEMA OPERATIVO ==========\n")

    print("Nuevos:", len(nuevos))

    print("\nListos:")
    for p in listos:
        print(f"ID:{p.pid} | TME:{p.tme} | TR:{p.tme - p.transcurrido}")

    print("\nEjecución:")
    if en_ejecucion:
        p = en_ejecucion
        print(f"ID:{p.pid}")
        print(f"{p.a}{p.operacion}{p.b}")
        print(f"TT:{p.transcurrido}")
        print(f"TR:{p.tme - p.transcurrido}")
    else:
        print("Ninguno")

    print("\nBloqueados:")
    for p in bloqueados:
        print(f"ID:{p.pid} | TB:{p.tiempo_bloqueado}")

    print("\nTerminados:")
    for p in terminados:
        estado = "ERROR" if p.error else p.resultado
        print(f"ID:{p.pid} | {p.a}{p.operacion}{p.b} = {estado}")

    print("\nReloj:", reloj)
    print("Teclas: I E P C N B")

    # TECLAS
    if msvcrt.kbhit():
        tecla = msvcrt.getch().decode().lower()

        if tecla == 'i' and en_ejecucion:
            en_ejecucion.estado = "Bloqueado"
            en_ejecucion.tiempo_bloqueado = 0
            bloqueados.append(en_ejecucion)
            en_ejecucion = None

        elif tecla == 'e' and en_ejecucion:
            p = en_ejecucion
            p.error = True
            p.t_finalizacion = reloj
            p.t_servicio = p.transcurrido
            p.t_retorno = reloj - p.t_llegada
            p.t_espera = p.t_retorno - p.t_servicio
            p.estado = "Terminado"
            terminados.append(p)
            en_ejecucion = None

        elif tecla == 'p':
            pausado = True

        elif tecla == 'c':
            pausado = False

        elif tecla == 'n':
            contador_pid += 1
            nuevo = Proceso(contador_pid)
            nuevos.append(nuevo)
            todos.append(nuevo)

        elif tecla == 'b':
            pausado = True
            mostrar_bcp(todos, reloj)
            pausado = False

    if pausado:
        time.sleep(1)
        continue

    # EJECUCIÓN
    if en_ejecucion:
        p = en_ejecucion
        p.transcurrido += 1
        p.t_servicio += 1

        if p.transcurrido >= p.tme:
            p.resultado = p.calcular()
            p.t_finalizacion = reloj + 1
            p.t_retorno = p.t_finalizacion - p.t_llegada
            p.t_espera = p.t_retorno - p.t_servicio
            p.estado = "Terminado"
            terminados.append(p)
            en_ejecucion = None

    reloj += 1
    time.sleep(1)

    if len(terminados) == len(todos):
        break

# FINAL
mostrar_bcp(todos, reloj)