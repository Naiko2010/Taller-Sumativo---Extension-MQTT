# Sistema IoT Agricola (MQTT + REST)

Este proyecto simula un sistema de monitoreo agricola con sensores de temperatura/humedad.

La idea es separar claramente dos capas:

- MQTT para el flujo de telemetria en tiempo real.
- REST para que el dashboard consulte datos ya guardados.

Se trabaja con tres zonas de cultivo: tomate, zanahoria y maiz.

## Que se implemento

1. QoS 1 en publicacion y suscripcion MQTT.
2. Topics por zona: campo/<zona>/sensores.
3. Wildcard en subscriber: campo/+/sensores.
4. Guardado en MongoDB con zona, topic, qos y timestamp.
5. Endpoints REST para ver todo o filtrar por zona.
6. Dashboard Streamlit con tabs dinamicos por zona mas una vista global.

## Estructura general

```
sensor_tomate   \
sensor_zanahoria ---> mqtt (Mosquitto) ---> subscriber ---> MongoDB
sensor_maiz     /

frontend (Streamlit) ---> rest_api (Flask) ---> MongoDB
```

## Servicios del compose

- mqtt (1883)
- mongodb (27017)
- rest_api (5000)
- frontend (8501)
- subscriber
- sensor_tomate
- sensor_zanahoria
- sensor_maiz

## Topics y wildcard

- campo/tomate/sensores
- campo/zanahoria/sensores
- campo/maiz/sensores
- wildcard de suscripcion: campo/+/sensores

Con esto, el subscriber usa una sola suscripcion y recibe mensajes de cualquier zona.

## Endpoints disponibles

- GET /logs
  - devuelve las ultimas 20 lecturas sin filtrar.
- GET /logs/<zona>
  - devuelve las ultimas 20 lecturas de esa zona.
- GET /zonas
  - devuelve la lista de zonas existentes en la coleccion.

## Como ejecutar

1. Entrar al directorio del proyecto.

```bash
cd iot_agro_project
```

2. Levantar todo.

```bash
docker compose up --build
```

3. Verificar que esten corriendo.

```bash
docker compose ps
```

4. Revisar logs utiles.

```bash
docker compose logs -f sensor_tomate
docker compose logs -f subscriber
```

5. Probar API desde consola.

```bash
curl http://localhost:5000/logs
curl http://localhost:5000/logs/tomate
curl http://localhost:5000/zonas
```

6. Abrir dashboard.

- http://localhost:8501

## Apagado

```bash
docker compose down
```

Si quieres bajar y borrar volumen de MongoDB:

```bash
docker compose down -v
```

## Notas

- El nivel QoS efectivo es el minimo entre publisher y subscriber.
- En este proyecto ambos usan QoS 1, asi que el comportamiento esperado es at least once.
- Si se agrega otra zona en docker-compose con la variable ZONA, el subscriber y el dashboard la detectan automaticamente.
