# pm_advanced.py
"""
Predictive maintenance using IsolationForest.
Subscribes to: vfd/demo/motor1/telemetry
Publishes:
  - vfd/demo/motor1/health  : {"ts":..., "health_index": int(0..100), "details": {...}}
  - vfd/demo/motor1/alert   : {"ts":..., "alert": "...", "severity": "...", "details": {...}}
"""
import json, time, collections
import paho.mqtt.client as mqtt
import numpy as np
from sklearn.ensemble import IsolationForest

BROKER = "broker.hivemq.com"
TOPIC_TELE = "vfd/demo/motor1/telemetry"
TOPIC_HEALTH = "vfd/demo/motor1/health"
TOPIC_ALERT = "vfd/demo/motor1/alert"

client = mqtt.Client()
client.connect(BROKER,1883,60)
client.loop_start()

# sliding window (store last W samples)
WINDOW_SIZE = 20   # e.g., 20 seconds at 1 Hz publishing
feature_window = collections.deque(maxlen=WINDOW_SIZE)

# training config
N_train_windows = 120   # number of windows to collect before training
train_feats = []

model = None
trained = False

def compute_features(win):
    # win is list of telemetry dicts (len <= WINDOW_SIZE)
    arr = np.array([[w.get('motor_temp_c',0), w.get('rpm',0), w.get('current_a',0), w.get('vibration_mms',0)] for w in win])
    # features: mean, std, last-first slope per signal
    mean = arr.mean(axis=0)
    std = arr.std(axis=0)
    slope = arr[-1] - arr[0]
    feat = np.hstack([mean, std, slope])
    return feat

def rule_based_interrupt(p):
    alerts = []

    temp = p.get("motor_temp_c", 0)
    current = p.get("current_a", 0)
    vib = p.get("vibration_mms", 0)
    rpm = p.get("rpm", 0)
    freq = p.get("frequency_hz", 50)

    # 1. Temperature Alerts
    if temp > 120:
        alerts.append(("trip", "Temperature above 120°C — Motor Trip Required"))
    elif temp > 105:
        alerts.append(("critical", "Temperature above 105°C — Critical Overheat"))
    elif temp > 90:
        alerts.append(("warning", "Temperature unusually high (>90°C)"))

    # 2. Current Alerts
    if current > 25:
        alerts.append(("trip", "Overcurrent above 25A — Motor Trip"))
    elif current > 22:
        alerts.append(("critical", "Motor drawing dangerously high current (>22A)"))
    elif current > 18:
        alerts.append(("warning", "Unusual high current (>18A)"))

    # 3. Vibration Alerts
    if vib > 7.1:
        alerts.append(("trip", "Vibration extreme (>7.1 mm/s) — Shut down"))
    elif vib > 4.5:
        alerts.append(("critical", "Vibration high (>4.5 mm/s)"))
    elif vib > 3.2:
        alerts.append(("warning", "Vibration elevated (>3.2 mm/s) — Check bearings"))

    # 4. RPM Instability (shaft/belt problems)
    if "last_rpm" not in rule_based_interrupt.__dict__:
        rule_based_interrupt.last_rpm = rpm
    if abs(rpm - rule_based_interrupt.last_rpm) > 200:
        alerts.append(("warning", "RPM instability detected"))
    rule_based_interrupt.last_rpm = rpm

    # 5. Frequency issues
    if freq < 40:
        alerts.append(("critical", "VFD frequency drop — possible supply issue"))

    return alerts


def on_message(client, userdata, msg):
    global trained, model
    try:
        p = json.loads(msg.payload)
    except:
        return
    
    # ================================
    # NEW — RULE-BASED AUTOMATIC ALERTS
    # ================================
    rb_alerts = rule_based_interrupt(p)
    for severity, text in rb_alerts:
        alert_payload = {
            "ts": int(time.time()*1000),
            "alert": text,
            "severity": severity,
            "details": p
        }
        client.publish(TOPIC_ALERT, json.dumps(alert_payload))
        print("[RULE ALERT]", alert_payload)

        # If TRIP → do not process ML at all
        if severity == "trip":
            return
    # ================================

    # append to sliding window buffer
    feature_window.append(p)
    if len(feature_window) < WINDOW_SIZE:
        return

    feat = compute_features(list(feature_window))
    if not trained:
        train_feats.append(feat)
        if len(train_feats) >= N_train_windows:
            X = np.vstack(train_feats)
            model = IsolationForest(contamination=0.02, random_state=42)
            model.fit(X)
            trained = True
            print("[PM] Model trained on", X.shape[0], "windows")
        else:
            # still collecting baseline
            if len(train_feats) % 20 == 0:
                print(f"[PM] collecting baseline {len(train_feats)}/{N_train_windows}")
        return

    # detection
    score = float(model.decision_function(feat.reshape(1,-1))[0])  # higher -> more normal
    pred = int(model.predict(feat.reshape(1,-1))[0])  # -1 anomaly, 1 normal
    is_anom = (pred == -1)
    # compute health index: map score -> 0..100 (heuristic)
    health_index = int(max(0, min(100, 100 + (score * 12))))  # scale score
    details = {"score": score, "pred": int(pred)}
    # publish health
    health_payload = {"ts": int(time.time()*1000), "health_index": health_index, "details": details}
    client.publish(TOPIC_HEALTH, json.dumps(health_payload))
    print("[PM HEART]", health_payload)
    if is_anom:
        alert = {"ts": int(time.time()*1000), "alert": "anomaly_detected", "severity": "major", "details": details}
        client.publish(TOPIC_ALERT, json.dumps(alert))
        print("[PM ALERT]", alert)

client.subscribe(TOPIC_TELE)
client.on_message = on_message

print("PM advanced running. Waiting to collect baseline windows...")
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("Stopping PM module")
    client.loop_stop()
    client.disconnect()
