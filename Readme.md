# 🏭 VFD IoT Advanced Monitoring & Predictive Maintenance System  
A complete industrial-grade **VFD (Variable Frequency Drive) + Motor Monitoring**,  
**Energy Estimation**, **Predictive Maintenance**, and **Industroy-style Dashboard**  
built using Python, MQTT, WebSockets, and HTML.

This project simulates a **real industrial motor** using advanced realistic telemetry,  
performs **online energy monitoring**, and runs **predictive maintenance (PM)** using  
rule-based logic + ML anomaly detection.

---

## ✅ **✔ Project Completion Status**
VFD Dashboard (Simulator + Web Dashboard) is completed.

---

# 📁 **Project File Structure**
```text
vfd-iot/
│
├── vfd_simulator.py            # Industrial motor + VFD telemetry simulator (MQTT publisher)
├── energy_estimator.py         # Computes power + energy (kWh) from telemetry
├── pm_advanced.py              # Predictive Maintenance (ML + rule-based alerts)
│
├── dashboard_server.py         # WebSocket + HTTP server for dashboard
├── dashboard.html              # Danfoss-style live dashboard UI
├── Dashboard_Screenshot.png    # Dashboard Screenshot
│
├── run_all.py                  # Runs simulator + energy + PM in one command
│
├── LICENSE                     # MIT LICENSE
├── requirements.txt            # Python dependencies (optional)
├── README.md                   # Project documentation
└── .gitignore              # Ignore venv, pycache, logs, etc.
```

---

# 🚀 **System Architecture**
```text
[VFD Simulator] ---> MQTT ---> [Energy Estimator] ---> MQTT ---> Dashboard
| |
| ---> [Predictive Maintenance]
|
---> MQTT ---> Dashboard (WebSocket updates)
```

The dashboard receives:

- `/telemetry`
- `/energy`
- `/health`
- `/alert`

All flowing through **HiveMQ broker**.

---

# ⚡ **Step-by-Step: How to Run the Project Locally**

## **1️⃣ Install Python Environment**
```text
python -m venv venv
.\venv\Scripts\activate
pip install paho-mqtt aiohttp websockets numpy scikit-learn
```

---

## **2️⃣ Run All the Core Services with ONE Command**

The easiest way is:
```text
python run_all.py
```

This automatically starts:

✔ `vfd_simulator.py`  
✔ `energy_estimator.py`  
✔ `pm_advanced.py`  

You will see streaming logs for all modules simultaneously.

---

## **3️⃣ Start the Dashboard Server**

Open a **second terminal** and run:
```text
python dashboard_server.py
```

---

## **4️⃣ Open the Dashboard in Browser**

Visit:

http://localhost:8080


You will see a **Industrial-Style dashboard** with:

- Live RPM
- Temperature
- Current
- Vibration
- Power
- Energy
- Alerts (critical / warning / trip)

---

# 🔍 **Project Modules Explained**

## **1. VFD Industrial Simulator (`vfd_simulator.py`)**
✔ Generates **real-life motor values** (not random)  
✔ Uses realistic physics-based + industry-based models  
✔ Publishes telemetry to MQTT topic:  
```text
vfd/demo/motor1/telemetry
```

---

## **2. Energy Estimator (`energy_estimator.py`)**
✔ Listens to telemetry  
✔ Calculates  
- Power (kW)  
- Energy (kWh)  

✔ Publishes to:
```text  
vfd/demo/motor1/energy
```

---

## **3. Predictive Maintenance Engine (`pm_advanced.py`)**
✔ Rule-Based Alerts:  
- Overtemperature  
- Overcurrent  
- Excessive vibration  
- RPM instability  
- Supply/frequency issues  

✔ Machine Learning Model:  
- Isolation Forest (anomaly detection)

✔ Publishes health + alerts:  
```text
vfd/demo/motor1/health
vfd/demo/motor1/alert
```

---

## **4. Dashboard Server (`dashboard_server.py`)**
✔ Serves `dashboard.html`  
✔ WebSocket live updates  
✔ No Node-RED required  
✔ Ultra-fast, low-latency UI updates

---

## **5. Dashboard UI (`dashboard.html`)**
✔ Danfoss-branded color palette  
✔ Clean, industrial layout  
✔ Live cards for all telemetry  
✔ Big red alert banner for warnings/faults  
✔ No external dependencies (pure HTML+CSS+JS)

---

## **6. Run-All Automation (`run_all.py`)**
✔ Starts all core processes automatically  
✔ Prefixes logs with file name  
✔ Handles auto-stop on CTRL+C  
✔ Simplifies development/debugging  

---

# 🧪 **Testing the System**
Once everything is running:

### Increase load:
VFD Simulator will show:

rpm ↓, current ↑, temperature ↑, vibration ↑


### Trigger a fault:
Use the PM file or manually modify:

- Temperature > 105°C → Critical alert  
- Vibration > 4.5 mm/s → Bearing fault  
- Current > 25A → Motor trip  

Dashboard will instantly show alert message.

---

# 📦 **Future Enhancements**

- START/STOP controls  
- Line charts (RPM, temp, vibration)  
- Fault history logs  
- REST API endpoints  
- Multi-motor dashboard  
- MQTT cloud integration (AWS IoT / Azure IoT Hub)  

---

# 🙌 **Author**
Developed by **Akshay Mittha**  
Automated motor monitoring & predictive maintenance system  
Built for project demonstration and industrial simulation.

---

# ⭐ If you like this project, consider giving the repository a star!
