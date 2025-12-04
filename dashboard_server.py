import asyncio
from aiohttp import web
import json
import paho.mqtt.client as mqtt

# Store WebSocket connections
WEBSOCKET_CLIENTS = set()

# -----------------------------------
# MQTT HANDLER
# -----------------------------------
def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload.decode())
        topic = msg.topic

        payload = None  # SAFE DEFAULT

        if topic.endswith("telemetry"):
            payload = {
                "type": "telemetry",
                "rpm": data.get("rpm", 0),
                "temp": data.get("motor_temp_c", 0),
                "current": data.get("current_a", 0),
                "vib": data.get("vibration_mms", 0)
            }

        elif topic.endswith("energy"):
            payload = {
                "type": "energy",
                "power": int((data.get("power_kw", 0)) * 1000),
                "kwh": data.get("cumulative_kwh", 0)
            }

        elif topic.endswith("alert"):
            payload = {
                "type": "alert",
                "msg": data.get("alert", "Unknown alert")
            }

        elif topic.endswith("health"):
            payload = {
                "type": "health",
                "health_index": data.get("health_index", 0),
                "details": data.get("details", "")
            }

        # If payload is still None → ignore the message
        if payload is None:
            print("Ignoring unused topic:", topic)
            return

        asyncio.run(send_to_all(payload))

    except Exception as e:
        print("Error processing MQTT:", e)

# -----------------------------------
# MQTT Setup
# -----------------------------------
client = mqtt.Client()
client.on_message = on_message
client.connect("broker.hivemq.com", 1883, 60)
client.subscribe("vfd/demo/motor1/#")
client.loop_start()


# -----------------------------------
# FIXED WebSocket Broadcast Function
# -----------------------------------
async def send_to_all(data):
    if not WEBSOCKET_CLIENTS:
        return

    msg = json.dumps(data)

    # aiohttp uses send_str(), not send()
    await asyncio.gather(*[
        ws.send_str(msg) for ws in list(WEBSOCKET_CLIENTS)
    ], return_exceptions=True)


# -----------------------------------
# WebSocket Handler
# -----------------------------------
async def ws_handler(request):
    ws = web.WebSocketResponse()
    await ws.prepare(request)

    WEBSOCKET_CLIENTS.add(ws)
    print("Client connected")

    async for _ in ws:
        pass  # ignore messages from browser

    WEBSOCKET_CLIENTS.remove(ws)
    print("Client disconnected")
    return ws


# -----------------------------------
# Serve HTML dashboard
# -----------------------------------
async def index(request):
    return web.FileResponse("dashboard.html")


# -----------------------------------
# Start Web Server
# -----------------------------------
app = web.Application()
app.router.add_get("/", index)
app.router.add_get("/ws", ws_handler)

web.run_app(app, port=8080)
