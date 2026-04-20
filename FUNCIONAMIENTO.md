# Funcionamiento del sistema IoT agricola

Este documento explica como funciona el proyecto en su estado actual, con QoS 1, topics por zona y dashboard separado por cultivos.

## 1. Vista general

El sistema tiene dos caminos de comunicacion:

- MQTT para recibir datos desde los sensores.
- REST para que el frontend consulte esos datos.

Flujo general:

1. Cada sensor publica temperatura y humedad en su topic de zona.
2. Un subscriber central escucha todas las zonas con wildcard.
3. El subscriber guarda los mensajes en MongoDB.
4. La API REST lee MongoDB y expone endpoints.
5. Streamlit consume la API y muestra tabs por zona.

## 2. Servicios

Definidos en [docker-compose.yml](docker-compose.yml):

- mqtt (Mosquitto, puerto 1883)
- mongodb (puerto 27017)
- subscriber
- rest_api (puerto 5000)
- frontend (puerto 8501)
- sensor_tomate
- sensor_zanahoria
- sensor_maiz

## 3. Parte MQTT

### 3.1 Topics

Se usa estructura jerarquica:

- campo/tomate/sensores
- campo/zanahoria/sensores
- campo/maiz/sensores

Cada sensor toma su zona desde variable de entorno y construye su topic en tiempo de ejecucion.

### 3.2 QoS

- En el sensor se publica con qos=1.
- En el subscriber se suscribe con qos=1.

Esto da entrega at least once.

### 3.3 Wildcard

El subscriber usa:

- campo/+/sensores

Con ese patron recibe mensajes de cualquier cultivo en el segundo nivel, sin tener que crear una suscripcion por zona.

## 4. Persistencia en MongoDB

Coleccion usada:

- base: agro_iot
- coleccion: lecturas

Campos guardados por mensaje:

- sensor_id
- zona
- temperatura
- humedad
- timestamp
- topic
- qos

## 5. API REST

Archivo principal: [rest_api/app.py](rest_api/app.py)

Endpoints:

- GET /logs
  - devuelve ultimas 20 lecturas globales.
- GET /logs/<zona>
  - devuelve ultimas 20 lecturas de la zona indicada.
- GET /zonas
  - devuelve lista de zonas existentes (distinct en MongoDB).

## 6. Dashboard Streamlit

Archivo principal: [frontend/app.py](frontend/app.py)

Pantalla:

- Sidebar con wildcard y topics activos.
- Tab global con todos los registros.
- Tabs por zona obtenidos de /zonas (no hardcodeados).

Por cada tab:

- metrica de temperatura promedio
- metrica de humedad promedio
- cantidad de lecturas
- tabla de datos
- grafico de linea

Tambien tiene auto-actualizacion cada 10 segundos.

## 7. Prueba rapida

1. Levantar todo:

```bash
docker compose up --build
```

2. Verificar servicios:

```bash
docker compose ps
```

3. Revisar logs:

```bash
docker compose logs -f sensor_tomate
docker compose logs -f subscriber
```

4. Probar API:

```bash
curl http://localhost:5000/logs
curl http://localhost:5000/logs/tomate
curl http://localhost:5000/zonas
```

5. Abrir dashboard:

- http://localhost:8501

## 8. Comentario final

La parte clave de esta version es que agregar un nuevo cultivo requiere solo crear otro servicio sensor con una ZONA distinta. El subscriber, la API y el dashboard lo toman automaticamente sin cambiar su logica principal.
