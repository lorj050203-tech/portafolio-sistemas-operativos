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
        self.resultado = None
        self.error = False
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
            if self.operacion == '+':
                return self.a + self.b
            elif self.operacion == '-':
                return self.a - self.b
            elif self.operacion == '*':
                return self.a * self.b
            elif self.operacion == '/':
                return round(self.a / self.b, 2)
            elif self.operacion == '%':
                return self.a % self.b
            elif self.operacion == '**':
                return self.a ** self.b
        except:
            return "ERROR"



# ==========================
# LIMPIAR PANTALLA
# ==========================
def limpiar():
    os.system("cls")


# ==========================
# PROGRAMA PRINCIPAL
# ==========================

num_trabajos = int(input("Ingrese número de procesos: "))
print("Generando procesos...")
time.sleep(1)

procesos = [Proceso(i + 1) for i in range(num_trabajos)]

lotes = [procesos[i:i + 5] for i in range(0, len(procesos), 5)]

reloj = 0
terminados_por_lote = []
pausado = False

# ==========================
# EJECUCIÓN POR LOTES
# ==========================

while lotes:

    lote_actual = lotes.pop(0)
    terminados_lote = []  # ← lista para este lote

    while lote_actual:

        proceso = lote_actual.pop(0)

        while True:

            if proceso.transcurrido >= proceso.tme:
                proceso.resultado = proceso.calcular()
                terminados_lote.append(proceso)
                break

            limpiar()

            print("============== MULTIPROGRAMACIÓN ==============\n")

            # PROCESOS EN ESPERA
            print("Procesos en Espera:")
            if lote_actual:
                for p in lote_actual:
                    print(f"ID:{p.pid} | TME:{p.tme} | TT:{p.transcurrido}")
            else:
                print("Ninguno")

            print("\nLotes Pendientes:", len(lotes))

            # PROCESO EN EJECUCIÓN
            print("\nProceso en Ejecución:")
            print(f"ID: {proceso.pid}")
            print(f"Operación: {proceso.a} {proceso.operacion} {proceso.b}")
            print(f"TME: {proceso.tme}")
            print(f"Tiempo Ejecutado: {proceso.transcurrido}")
            print(f"Tiempo Restante: {proceso.tme - proceso.transcurrido}")

            # TERMINADOS POR LOTE
            print("\nTrabajos Terminados:")

            # Lotes ya finalizados
            for i, lote in enumerate(terminados_por_lote, start=1):
                print(f"\n----- LOTE {i} -----")
                for t in lote:
                    estado = "ERROR" if t.error else t.resultado
                    print(f"ID:{t.pid} | {t.a}{t.operacion}{t.b} = {estado}")

            # Lote actual (terminados hasta ahora)
            if terminados_lote:
                print(f"\n----- LOTE {len(terminados_por_lote) + 1} -----")
                for t in terminados_lote:
                    estado = "ERROR" if t.error else t.resultado
                    print(f"ID:{t.pid} | {t.a}{t.operacion}{t.b} = {estado}")

            print("\nReloj General:", reloj)
            print("\nTeclas: I=Interrupción | E=Error | P=Pausa | C=Continuar")

            # DETECTAR TECLAS
            if msvcrt.kbhit():
                tecla = msvcrt.getch().decode().lower()

                if tecla == 'i':
                    lote_actual.append(proceso)
                    break

                elif tecla == 'e':
                    proceso.error = True
                    proceso.resultado = "ERROR"
                    terminados_lote.append(proceso)
                    break

                elif tecla == 'p':
                    pausado = True

                elif tecla == 'c':
                    pausado = False

            if not pausado:
                time.sleep(1)
                proceso.transcurrido += 1
                reloj += 1
            else:
                print("\n--- PAUSADO ---")
                time.sleep(1)

    # Guardar lote terminado
    terminados_por_lote.append(terminados_lote)

print("\n\nTodos los procesos han terminado.")
input("Presione Enter para salir...")
