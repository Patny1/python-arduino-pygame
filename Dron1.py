#pip install pygame
#pip install serial
import pygame
import serial
import time
import math

# --- CONFIGURACIÓN SERIAL ---
try:
    ser = serial.Serial('COM3', 9600, timeout=1)  # Cambia COM3 según tu puerto
    time.sleep(2)  # Esperar conexión
    print("Conectado al puerto serial.")
except:
    ser = None
    print("No se encontró conexión serial. Se usará modo DEMO.")

# --- CONFIGURACIÓN PYGAME ---
pygame.init()
ancho, alto = 800, 600
pantalla = pygame.display.set_mode((ancho, alto))
pygame.display.set_caption("Simulador de Dron STEAM")
reloj = pygame.time.Clock()

# --- COLORES Y FUENTES ---
CELESTE = (0, 200, 255)
GRIS = (30, 30, 30)
VERDE = (0, 255, 100)
ROJO = (255, 80, 80)
BLANCO = (255, 255, 255)
fuente = pygame.font.SysFont("Arial", 24)

# --- OBJETOS ---
dron = pygame.Rect(ancho//2 - 25, alto//2, 50, 20)
objetivo_y = alto//2
rango_tolerancia = 30

# --- FUNCIONES ---
def leer_potenciometro():
    """Lee valor del potenciómetro (0–1023) o genera uno simulado si no hay conexión."""
    if ser and ser.in_waiting:
        try:
            valor = int(ser.readline().decode().strip())
            return max(0, min(valor, 1023))
        except:
            return 512
    else:
        # Modo demo: valor oscilante con el tiempo
        t = pygame.time.get_ticks() / 1000
        return int((math.sin(t) + 1) * 511)  # ✅ Se usa math.sin()

def mapear(valor, in_min, in_max, out_min, out_max):
    return int((valor - in_min) * (out_max - out_min) / (in_max - in_min) + out_min)

# --- BUCLE PRINCIPAL ---
ejecutando = True
while ejecutando:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            ejecutando = False

    # Leer potenciómetro y convertirlo a altura
    valor_pot = leer_potenciometro()
    nueva_altura = mapear(valor_pot, 0, 1023, alto - 50, 50)
    dron.centery = nueva_altura

    # Evaluar si está dentro del rango objetivo
    en_rango = abs(dron.centery - objetivo_y) < rango_tolerancia

    # --- DIBUJAR ---
    pantalla.fill(GRIS)

    # Zona objetivo
    pygame.draw.rect(pantalla, (60, 60, 60), (0, objetivo_y - rango_tolerancia, ancho, rango_tolerancia * 2))

    # Dron
    pygame.draw.rect(pantalla, CELESTE, dron)

    # Indicadores
    texto1 = fuente.render(f"Altitud: {alto - dron.centery}px", True, BLANCO)
    texto2 = fuente.render(f"Potenciómetro: {valor_pot}", True, BLANCO)
    pantalla.blit(texto1, (20, 20))
    pantalla.blit(texto2, (20, 50))

    if en_rango:
        texto_estado = fuente.render("Altitud estable", True, VERDE)
    else:
        texto_estado = fuente.render("Ajusta altitud", True, ROJO)
    pantalla.blit(texto_estado, (20, 80))

    pygame.display.flip()
    reloj.tick(30)

pygame.quit()


