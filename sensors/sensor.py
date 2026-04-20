import paho.mqtt.client as mqtt
import time, random, os, json

sensor_id = os.getenv("SENSOR_ID", "0")
zona = os.getenv("ZONA", "general")
topic = f"campo/{zona}/sensores"

client = mqtt.Client(client_id=f"sensor-{sensor_id}")
client.connect("mqtt", 1883, 60)

print(f"[Sensor {sensor_id}] Zona: {zona} | Topic: {topic}")

while True:
    data = {
        "sensor_id": sensor_id,
        "zona": zona,
        "temperatura": round(random.uniform(10, 35), 2),
        "humedad": round(random.uniform(30, 90), 2)
    }

    # QoS 1: el broker confirma la recepcion de cada mensaje.
    client.publish(topic, json.dumps(data), qos=1)
    print(f"[Sensor {sensor_id}/{zona}] Enviado: {data}")

    time.sleep(3)
