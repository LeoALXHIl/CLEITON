# main.py
import network
import time
import urequests # se não tiver, copie urequests.py para o dispositivo
from machine import Pin
# ===== CONFIG =====
WIFI_SSID = "OLIMPIADA"
WIFI_PASSWORD = "#09#17#58"
# Exemplo: "https://seu-projeto-default-rtdb.firebaseio.com"
FIREBASE_DATABASE_URL = "https://iots-a71b6-default-rtdb.firebaseio.com"
FIREBASE_LEDS_ENDPOINT = FIREBASE_DATABASE_URL + "/leds.json" # endpoint para leds
LED1_PIN = 2 # pino para led1
LED2_PIN = 4 # pino para led2
POLL_INTERVAL = 2 # segundos entre leituras
# ===== Conectar Wi-Fi =====
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
if not wlan.isconnected():
print("Conectando ao Wi-Fi...")
wlan.connect(WIFI_SSID, WIFI_PASSWORD)
t0 = time.time()
while not wlan.isconnected():
time.sleep(0.5)
# timeout simples (30s)
if time.time() - t0 > 30:
print("Falha ao conectar Wi-Fi (timeout)")
break
print("Config de rede:", wlan.ifconfig())
# ===== Configurar LEDs =====
led1 = Pin(LED1_PIN, Pin.OUT)
led2 = Pin(LED2_PIN, Pin.OUT)
led1.off()
led2.off()
# Função para ler estado dos LEDs do Firebase
def ler_estado_leds():
try:
# GET no endpoint /leds.json -> retorna { "led1": {"status": "ON"}, "led2": {"status": "OFF"} } por exemplo
r = urequests.get(FIREBASE_LEDS_ENDPOINT)
data = r.json()
r.close()
return data
except Exception as e:
print("Erro ao ler Firebase:", e)
return None
# Loop principal
ultimo_status_led1 = None
ultimo_status_led2 = None
while True:
data = ler_estado_leds()
if data:
    if "led1" in data and "status" in data["led1"]:
        status1 = str(data["led1"]["status"]).upper()
        if status1 != ultimo_status_led1:
            print("Novo status led1:", status1)
            if status1 == "ON":
                led1.on()
            else:
                led1.off()
            ultimo_status_led1 = status1
    if "led2" in data and "status" in data["led2"]:
        status2 = str(data["led2"]["status"]).upper()
        if status2 != ultimo_status_led2:
            print("Novo status led2:", status2)
            if status2 == "ON":
                led2.on()
            else:
                led2.off()
            ultimo_status_led2 = status2
else:
    print("Resposta inválida do Firebase")
time.sleep(POLL_INTERVAL)
