# Entregable - MQTT avanzado en sistema IoT agricola

Este archivo resume los cambios que se hicieron sobre el proyecto base para cumplir la parte de QoS, topics por zona, wildcard y visualizacion por cultivos.

## Resumen rapido

- Se paso de un topic unico a topics por zona.
- Se configuro QoS 1 en envio y recepcion.
- El subscriber ahora escucha con wildcard de un nivel.
- Se agregaron endpoints para filtrar por zona.
- El dashboard ahora se separa en tabs por cultivo.

## Cambios por componente

### Sensores

Archivo: [sensors/sensor.py](sensors/sensor.py)

- Se toma ZONA por variable de entorno.
- Se arma topic dinamico: campo/<zona>/sensores.
- Publicacion con qos=1.

### Subscriber

Archivo: [mqtt_client/subscriber.py](mqtt_client/subscriber.py)

- Suscripcion con wildcard: campo/+/sensores (qos=1).
- Se obtiene zona desde msg.topic.
- Se guardan zona, topic, qos y timestamp en MongoDB.

### Compose

Archivo: [docker-compose.yml](docker-compose.yml)

- Se dejaron tres sensores de ejemplo:
  - sensor_tomate
  - sensor_zanahoria
  - sensor_maiz
- Cada uno usa la misma imagen, cambiando SENSOR_ID y ZONA.

### API REST

Archivo: [rest_api/app.py](rest_api/app.py)

Se agregaron rutas:

- GET /logs
- GET /logs/<zona>
- GET /zonas

### Dashboard

Archivo: [frontend/app.py](frontend/app.py)

- Tab global con todas las lecturas.
- Tabs por zona creados en forma dinamica usando /zonas.
- Metricas (temperatura promedio, humedad promedio, cantidad de lecturas).
- Tabla y grafico por tab.
- Opcion de auto-actualizar.

## Ejemplo de documento guardado

Coleccion: agro_iot.lecturas

```json
{
  "sensor_id": "1",
  "zona": "tomate",
  "temperatura": 22.45,
  "humedad": 67.83,
  "timestamp": "2026-04-19 12:00:03",
  "topic": "campo/tomate/sensores",
  "qos": 1
}
```

## Prueba corta sugerida

1. Levantar entorno:

```bash
docker compose up --build
```

2. Verificar logs de un sensor y del subscriber:

```bash
docker compose logs -f sensor_tomate
docker compose logs -f subscriber
```

3. Probar API:

```bash
curl http://localhost:5000/logs
curl http://localhost:5000/logs/tomate
curl http://localhost:5000/zonas
```

4. Abrir dashboard:

- http://localhost:8501

## Estado de cumplimiento

- QoS 1 implementado.
- Topic por zona implementado.
- Wildcard implementado.
- API por zona implementada.
- Dashboard por cultivo implementado.
