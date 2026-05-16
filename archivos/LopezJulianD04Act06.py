import random
import time
import os
import msvcrt

# CLASE PROCESO
class Proceso:
    def __init__(self, pid):
        self.pid = pid
        self.tme = random.randint(6, 20)
        self.transcurrido = 0
        self.estado = "Nuevo"
        self.resultado = None
        self.error = False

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
        operaciones = ['+', '-', '*', '/', '%', '**']
        op = random.choice(operaciones)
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


# FUNCIONES
def limpiar():
    os.system("cls")

n = int(input("Ingrese número de procesos: "))

nuevos = [Proceso(i+1) for i in range(n)]
listos = []
bloqueados = []
terminados = []

en_ejecucion = None

reloj = 0
pausado = False


while len(terminados) < n:

    while len(listos) + len(bloqueados) + (1 if en_ejecucion else 0) < 5 and nuevos:
        p = nuevos.pop(0)
        p.estado = "Listo"
        p.t_llegada = reloj
        listos.append(p)

    for p in bloqueados[:]:
        p.tiempo_bloqueado += 1
        if p.tiempo_bloqueado >= 8:
            p.estado = "Listo"
            p.tiempo_bloqueado = 0
            bloqueados.remove(p)
            listos.append(p)

    if not en_ejecucion and listos:
        en_ejecucion = listos.pop(0)
        en_ejecucion.estado = "Ejecución"

        if en_ejecucion.primera_ejecucion:
            en_ejecucion.t_respuesta = reloj - en_ejecucion.t_llegada
            en_ejecucion.primera_ejecucion = False

    limpiar()

    print("========== SISTEMA 5 ESTADOS ==========\n")

    print("Procesos Nuevos:", len(nuevos))

    print("\nCola de Listos:")
    for p in listos:
        print(f"ID:{p.pid} | TME:{p.tme} | TT:{p.transcurrido}")

    print("\nProceso en Ejecución:")
    if en_ejecucion:
        print(f"ID:{en_ejecucion.pid}")
        print(f"Op: {en_ejecucion.a}{en_ejecucion.operacion}{en_ejecucion.b}")
        print(f"TME:{en_ejecucion.tme}")
        print(f"TT:{en_ejecucion.transcurrido}")
        print(f"TR:{en_ejecucion.tme - en_ejecucion.transcurrido}")
    else:
        print("Ninguno")

    print("\nCola de Bloqueados:")
    for p in bloqueados:
        print(f"ID:{p.pid} | TB:{p.tiempo_bloqueado}")

    print("\nTerminados:")
    for p in terminados:
        estado = "ERROR" if p.error else p.resultado
        print(f"ID:{p.pid} | {p.a}{p.operacion}{p.b} = {estado}")

    print("\nReloj:", reloj)
    print("Teclas: I=Bloquear | E=Error | P=Pausa | C=Continuar")


    if msvcrt.kbhit():
        tecla = msvcrt.getch().decode().lower()

        if tecla == 'i' and en_ejecucion:
            en_ejecucion.estado = "Bloqueado"
            en_ejecucion.tiempo_bloqueado = 0
            bloqueados.append(en_ejecucion)
            en_ejecucion = None

        elif tecla == 'e' and en_ejecucion:
            en_ejecucion.error = True
            en_ejecucion.t_finalizacion = reloj
            en_ejecucion.t_servicio = en_ejecucion.transcurrido
            en_ejecucion.t_retorno = reloj - en_ejecucion.t_llegada
            en_ejecucion.t_espera = en_ejecucion.t_retorno - en_ejecucion.t_servicio
            en_ejecucion.estado = "Terminado"
            terminados.append(en_ejecucion)
            en_ejecucion = None

        elif tecla == 'p':
            pausado = True

        elif tecla == 'c':
            pausado = False

    if pausado:
        time.sleep(1)
        continue

    if en_ejecucion:
        en_ejecucion.transcurrido += 1
        en_ejecucion.t_servicio += 1

        if en_ejecucion.transcurrido >= en_ejecucion.tme:
            en_ejecucion.resultado = en_ejecucion.calcular()
            en_ejecucion.t_finalizacion = reloj + 1
            en_ejecucion.t_retorno = en_ejecucion.t_finalizacion - en_ejecucion.t_llegada
            en_ejecucion.t_espera = en_ejecucion.t_retorno - en_ejecucion.t_servicio
            en_ejecucion.estado = "Terminado"
            terminados.append(en_ejecucion)
            en_ejecucion = None

    reloj += 1
    time.sleep(1)
15
limpiar()
print("========== RESULTADOS FINALES ==========\n")

for p in terminados:
    estado = "ERROR" if p.error else "Normal"
    resultado = "ERROR" if p.error else p.resultado

    print(f"\nProceso {p.pid}")
    print("Estado:", estado)
    print("Operación:", f"{p.a}{p.operacion}{p.b}")
    print("Resultado:", resultado)
    print("Llegada:", p.t_llegada)
    print("Finalización:", p.t_finalizacion)
    print("Retorno:", p.t_retorno)
    print("Respuesta:", p.t_respuesta)
    print("Espera:", p.t_espera)
    print("Servicio:", p.t_servicio)

input("\nPresione Enter para salir...")