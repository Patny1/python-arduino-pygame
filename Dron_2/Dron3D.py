#pip install vpython

from vpython import *
import serial
import time
import math

# --- CONFIGURACIÓN SERIAL ---
try:
    ser = serial.Serial('COM3', 9600, timeout=1)  # ⚠️ Cambiar puerto
    time.sleep(2)
    print("Conectado al puerto serial.")
except:
    ser = None
    print("⚠️ No se encontró conexión serial. Se usará modo DEMO.")

# --- ESCENA VPYTHON ---
scene.title = "Simulador 3D de Dron STEAM"
scene.width = 900
scene.height = 600
scene.background = color.gray(0.15)
scene.range = 6

# --- ELEMENTOS DEL ESCENARIO ---
suelo = box(pos=vector(0, -3, 0), size=vector(12, 0.2, 12), color=color.green)
objetivo = box(pos=vector(0, 0, 0), size=vector(12, 0.05, 12), color=color.yellow, opacity=0.3)

# --- CONSTRUCCIÓN DEL DRON ---
# Cuerpo principal
cuerpo = cylinder(pos=vector(0, -3, 0), axis=vector(0, 0.2, 0), radius=0.4, color=color.cyan)

# Brazos
brazos = []
posiciones_brazos = [vector(0.8, 0, 0.8), vector(-0.8, 0, 0.8), vector(-0.8, 0, -0.8), vector(0.8, 0, -0.8)]
for p in posiciones_brazos:
    brazo = cylinder(pos=vector(0, -3, 0), axis=p, radius=0.05, color=color.gray(0.7))
    brazos.append(brazo)

# Hélices (discos)
helices = []
for p in posiciones_brazos:
    h = cylinder(pos=p + vector(0, -2.8, 0), axis=vector(0, 0.05, 0), radius=0.25, color=color.red)
    helices.append(h)

# --- PARÁMETROS ---
objetivo_altura = 0
tolerancia = 0.2

# --- FUNCIONES ---
def leer_potenciometro():
    """Lee el valor del potenciómetro (0–1023) o simula en modo demo."""
    if ser and ser.in_waiting:
        try:
            val = int(ser.readline().decode().strip())
            return max(0, min(val, 1023))
        except:
            return 512
    else:
        # Modo DEMO oscilante
        t = time.time()
        return int((math.sin(t) + 1) * 511)

def mapear(valor, in_min, in_max, out_min, out_max):
    return (valor - in_min) * (out_max - out_min) / (in_max - in_min) + out_min

# --- TEXTO ---
etiqueta = label(pos=vector(0, 4, 0), text="Altitud: 0.0 m", height=20, box=False, color=color.white)

# --- BUCLE PRINCIPAL ---
angulo_helice = 0
while True:
    rate(60)  # velocidad de refresco
    pot = leer_potenciometro()
    altura = mapear(pot, 0, 1023, -3, 3)  # Rango de vuelo

    # Actualizar posición del dron (cuerpo y brazos)
    cuerpo.pos.y = altura
    for brazo, p in zip(brazos, posiciones_brazos):
        brazo.pos = vector(0, altura, 0)
        brazo.axis = p

    # Actualizar hélices (posición y rotación)
    angulo_helice += 0.3
    for h, p in zip(helices, posiciones_brazos):
        h.pos = p + vector(0, altura + 0.2, 0)
        h.axis = vector(0, 0.05, 0)
        h.rotate(angle=angulo_helice, axis=vector(0,1,0))

    # Actualizar etiqueta
    etiqueta.text = f"Altitud: {altura:.2f} m"

    # Cambiar color del cuerpo según cercanía al objetivo
    if abs(altura - objetivo_altura) < tolerancia:
        cuerpo.color = color.green
        etiqueta.text += " ✅ Estable"
    else:
        cuerpo.color = color.cyan


#___________
#ARDUINO
#___________
"""
void setup() {
  Serial.begin(9600);
}

void loop() {
  int pot = analogRead(A0);
  Serial.println(pot);
  delay(50);
}
"""