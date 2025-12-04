# energy_estimator.py
import json, time
import paho.mqtt.client as mqtt

BROKER = "broker.hivemq.com"
TOPIC_TELE = "vfd/demo/motor1/telemetry"
TOPIC_ENERGY = "vfd/demo/motor1/energy"

# assume rated motor power (kW) for demo (adjust to match motor you want)
RATED_POWER_KW = 7.5   # 7.5 kW motor example

client = mqtt.Client()
client.connect(BROKER, 1883, 60)
client.loop_start()

last_ts = None
cumulative_kwh = 0.0

def on_message(client, userdata, msg):
    global last_ts, cumulative_kwh
    try:
        p = json.loads(msg.payload)
    except:
        return
    ts = p.get("ts", int(time.time()*1000))
    duty = p.get("duty_pct", 0) / 100.0
    # estimate power proportional to duty and some baseline idle
    idle = 0.05 * RATED_POWER_KW
    power_kw = idle + duty * (RATED_POWER_KW - idle)
    # integrate
    if last_ts is not None:
        dt_hours = (ts - last_ts) / 1000.0 / 3600.0
        cumulative_kwh += power_kw * dt_hours
    last_ts = ts
    payload = {"ts": ts, "power_kw": round(power_kw,4), "cumulative_kwh": round(cumulative_kwh,5)}
    client.publish(TOPIC_ENERGY, json.dumps(payload))
    print("[ENERGY]", payload)

client.subscribe(TOPIC_TELE)
client.on_message = on_message

print("Energy estimator running. Listening to:", TOPIC_TELE)
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("Stopping energy estimator")
    client.loop_stop()
    client.disconnect()
