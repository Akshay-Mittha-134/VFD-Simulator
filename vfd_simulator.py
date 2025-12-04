# VFD Simulator with Industrial-Grade Realistic Motor Values
import time
import json
import random
from dataclasses import dataclass
import paho.mqtt.client as mqtt

# ================== CONFIG ==================
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
TELEMETRY_TOPIC = "vfd/demo/motor1/telemetry"
CONTROL_TOPIC   = "vfd/demo/motor1/control"
PUBLISH_PERIOD_S = 1.0   # how often to publish telemetry

# ========= REALISTIC MOTOR PROFILE GENERATOR =========
def realistic_motor_profile():
    load = random.choice([0.3, 0.5, 0.75, 1.0])  # typical load levels
    rpm = int(1500 - random.uniform(0, 40) * load)

    current = round(2 + 14 * load + random.uniform(-1, 1), 2)
    temp = round(45 + 35 * load + random.uniform(-3, 3), 1)
    vibration = round(0.8 + load * random.uniform(0.4, 1.2), 2)

    power_kw = round(current * 0.75, 2)
    health = max(30, 100 - (temp - 60) - (vibration * 5))

    return {
        "rpm": rpm,
        "temp": temp,
        "current": current,
        "vibration": vibration,
        "health": int(health),
        "power_kw": power_kw
    }

# ================== MODEL ====================
@dataclass
class VFDState:
    running: bool = False
    target_freq_hz: float = 30.0
    actual_freq_hz: float = 0.0

@dataclass
class MotorState:
    rpm: float = 0.0
    torque_nm: float = 3.0
    temp_c: float = 40.0
    current_a: float = 10.0
    vibration_mms: float = 0.02
    fault_code: int = 0
    fault_reason: str = ""

class VFDSimulator:
    def __init__(self):
        self.vfd = VFDState()
        self.motor = MotorState()
        self.last_update = time.time()

    def step(self, dt: float):
        """Generate industrial realistic telemetry."""
        if not self.vfd.running:
            # Idle → minimal values
            self.motor.rpm = random.randint(200, 400)
            self.motor.temp_c = round(38 + random.uniform(-2, 2), 1)
            self.motor.current_a = round(1.0 + random.uniform(0.1, 0.4), 2)
            self.motor.vibration_mms = round(0.6 + random.uniform(0.02, 0.1), 2)
            return

        profile = realistic_motor_profile()

        # Smooth transition (industrial feel)
        self.motor.rpm += (profile["rpm"] - self.motor.rpm) * 0.25
        self.motor.temp_c += (profile["temp"] - self.motor.temp_c) * 0.15
        self.motor.current_a += (profile["current"] - self.motor.current_a) * 0.2
        self.motor.vibration_mms += (profile["vibration"] - self.motor.vibration_mms) * 0.4

        # Clamp limits
        self.motor.temp_c = max(20, min(130, self.motor.temp_c))
        self.motor.current_a = max(0.1, self.motor.current_a)
        self.motor.vibration_mms = max(0.1, self.motor.vibration_mms)

        # Frequency reacts to running state
        target = self.vfd.target_freq_hz if self.vfd.running else 0
        self.vfd.actual_freq_hz += (target - self.vfd.actual_freq_hz) * 0.2

    def get_telemetry_dict(self):
        duty_pct = min(100.0, max(0.0, (self.vfd.actual_freq_hz / 50.0) * 100.0))
        return {
            "ts": int(time.time() * 1000),
            "running": self.vfd.running,
            "frequency_hz": round(self.vfd.actual_freq_hz, 2),
            "voltage_v": 400,
            "duty_pct": round(duty_pct, 1),
            "rpm": int(self.motor.rpm),
            "motor_temp_c": round(self.motor.temp_c, 2),
            "current_a": round(self.motor.current_a, 2),
            "vibration_mms": round(self.motor.vibration_mms, 3),
            "fault_code": self.motor.fault_code,
            "fault_reason": self.motor.fault_reason,
        }

    def handle_command(self, cmd: dict):
        c = cmd.get("command")
        if c == "START":
            self.vfd.running = True
        elif c == "STOP":
            self.vfd.running = False
        elif c == "SET_FREQ":
            target = max(0, min(50, float(cmd.get("target_hz", 30))))
            self.vfd.target_freq_hz = target
        elif c == "RESET_FAULTS":
            self.motor.fault_code = 0
            self.motor.fault_reason = ""

# ================= MQTT + MAIN LOOP =================
client = mqtt.Client()

def on_message(client, userdata, msg):
    try:
        cmd = json.loads(msg.payload.decode())
        sim.handle_command(cmd)
    except:
        pass

def main():
    client.on_message = on_message
    client.connect(MQTT_BROKER, MQTT_PORT, 60)
    client.subscribe(CONTROL_TOPIC)
    client.loop_start()

    global sim
    sim = VFDSimulator()

    print("Simulator running…")
    last_pub = time.time()

    while True:
        now = time.time()
        dt = now - sim.last_update
        sim.last_update = now

        sim.step(dt)

        if now - last_pub >= PUBLISH_PERIOD_S:
            tele = sim.get_telemetry_dict()
            client.publish(TELEMETRY_TOPIC, json.dumps(tele))
            print("[PUB]", tele)
            last_pub = now

        time.sleep(0.05)

if __name__ == "__main__":
    main()
