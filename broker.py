#!/usr/bin/env python3
import paho.mqtt.client as mqtt
import argparse
from datetime import datetime

# --- Arguments CLI ---
parser = argparse.ArgumentParser(description="Monitor MQTT topic for temp alerts")
parser.add_argument("--broker", "-b", default="172.24.153.231", help="IP du broker MQTT")
parser.add_argument("--port", "-p", type=int, default=1883, help="Port MQTT")
parser.add_argument("--topic", "-t", default="esp32/temp/alert", help="Topic MQTT")
parser.add_argument("--threshold", "-s", type=float, default=30.0, help="Seuil en °C pour alerte (utilisé si le message contient une valeur numérique)")
args = parser.parse_args()

BROKER = args.broker
PORT = args.port
TOPIC = args.topic
THRESHOLD = args.threshold

def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def handle_payload(payload_str):
    payload = payload_str.strip()
    # Cas classique: ESP envoie "1" ou "0"
    if payload == "1":
        print(f"{now()} \033[91m⚠️  ALERTE (message='1') — Température > {THRESHOLD}°C supposée\033[0m")
        return
    if payload == "0":
        print(f"{now()} \033[92m✅ Température normale (message='0')\033[0m")
        return

    # Sinon, essayer d'interpréter comme valeur numérique (ex: "32.5")
    try:
        temp = float(payload)
        if temp > THRESHOLD:
            print(f"{now()} \033[91m⚠️  TEMPÉRATURE ÉLEVÉE : {temp:.2f}°C > {THRESHOLD}°C\033[0m")
        else:
            print(f"{now()} \033[92m✅ Température normale : {temp:.2f}°C ≤ {THRESHOLD}°C\033[0m")
        return
    except ValueError:
        # Ni "1"/"0", ni nombre : afficher brut
        print(f"{now()} ℹ️  Message reçu (non numérique) : '{payload}'")

# --- Callback MQTT quand message reçu ---
def on_message(client, userdata, msg):
    try:
        payload_str = msg.payload.decode('utf-8', errors='replace')
    except Exception:
        payload_str = str(msg.payload)
    handle_payload(payload_str)

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"{now()} ✅ Connecté au broker {BROKER}:{PORT} — souscription à '{TOPIC}'")
        client.subscribe(TOPIC)
    else:
        print(f"{now()} ❌ Échec connexion (code {rc})")

def on_disconnect(client, userdata, rc):
    print(f"{now()} ⚠️ Déconnecté (code {rc}). Tentative de reconnexion automatique...")

# --- Setup client ---
client = mqtt.Client()
client.on_connect = on_connect
client.on_disconnect = on_disconnect
client.on_message = on_message

print(f"{now()} ➤ Connexion au broker {BROKER}:{PORT} (topic: {TOPIC}, seuil: {THRESHOLD}°C)")
client.connect(BROKER, PORT, keepalive=60)
client.loop_forever()
