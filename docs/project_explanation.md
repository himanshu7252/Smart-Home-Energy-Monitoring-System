# 📖 Smart Home Energy Monitoring System — Project Explanation

## 1. What is a Smart Home Energy Monitoring System?

### Simple Explanation

A **Smart Home Energy Monitoring System** is like a fitness tracker — but for your home's electricity. Just like a fitness tracker measures your steps and calories, this system measures how much electricity each appliance in your home is using, how much it costs, and warns you when consumption is too high.

It uses sensors to measure the **voltage** (electrical pressure) and **current** (flow of electricity) going to your appliances. From these two measurements, it calculates:
- **Power** — How much electricity is being used right now (Watts)
- **Energy** — Total electricity consumed over time (kWh)
- **Cost** — Estimated electricity bill (₹)

### Technical Explanation

The system employs a **current transformer sensor (ACS712)** and a **voltage transformer sensor (ZMPT101B)** to measure AC electrical parameters. An **ESP32 microcontroller** reads these analog sensor values, performs RMS (Root Mean Square) calculations to obtain true AC values, and computes:

- **Instantaneous Power**: `P = V_rms × I_rms` (Watts)
- **Energy Consumption**: `E = P × t / 1000` (kWh, where t is in hours)
- **Cost Estimation**: `Cost = E × Rate` (₹, using tariff rate)

The microcontroller then transmits this data over **Wi-Fi (HTTP/MQTT)** to a **local web dashboard** and optionally to **cloud platforms (ThingSpeak)** for remote monitoring. An **alert engine** compares real-time power against configurable thresholds to generate warnings and critical alerts.

---

## 2. What Problem Does It Solve?

| Problem | Impact | Solution |
|---------|--------|----------|
| Invisible electricity usage | Users don't know which appliance wastes energy | Real-time per-appliance monitoring |
| Surprise high bills | No visibility until bill arrives | Live cost estimation & monthly projection |
| Standby power waste | Devices consume power even when "off" | Detects and alerts standby consumption |
| Overload risk | Too many appliances can damage wiring | Automatic overload alerts with buzzer |
| No historical data | Can't compare usage patterns | CSV/PDF logging with charts |

### Why Energy Monitoring Matters

1. **India loses ~₹1.5 lakh crore annually** to power distribution losses
2. **Average household wastes 10-30% electricity** unknowingly
3. **Standby power alone accounts for 5-10%** of home electricity bills
4. **AC and water heaters account for 60%+** of home electricity, often left running unnecessarily
5. **Real-time feedback reduces consumption by 5-15%** (studies by ACEEE)

---

## 3. How Different Sectors Use This Technology

### 🏠 Smart Homes
Homeowners install energy monitors on their main electrical panel or individual circuits. They can:
- See which room consumes the most electricity
- Set schedules for heavy appliances (AC, geyser)
- Get phone alerts when consumption spikes
- Track monthly trends and reduce bills

**Example Products**: Sense Home Monitor, Emporia Vue, Schneider Wiser

### 🏢 Commercial Buildings
Office buildings use energy management systems (EMS) to:
- Monitor floor-wise and zone-wise consumption
- Optimize HVAC (heating/cooling) based on occupancy
- Comply with green building certifications (LEED, IGBC)
- Generate automated energy audit reports

### 🏭 Factories
Industrial facilities deploy similar systems for:
- **Machine-level power profiling** — Identify inefficient machines
- **Predictive maintenance** — Detect anomalies before breakdowns
- **Peak demand management** — Avoid demand charges
- **Energy cost per unit produced** — Track manufacturing efficiency

### ☀️ Solar Energy Companies
Solar installations use energy monitors to:
- Compare **generation vs. consumption**
- Calculate **net metering credits**
- Monitor **inverter efficiency**
- Detect **panel degradation** over time

### 🏗 Building Automation (BMS)
Building Management Systems integrate energy monitoring with:
- **Lighting control** — Auto-dim based on occupancy
- **HVAC optimization** — Temperature vs. energy tradeoff
- **Fire safety** — Detect electrical faults from power anomalies
- **Tenant billing** — Sub-metering for shared buildings

---

## 4. Business Value

| Metric | Value |
|--------|-------|
| Global smart energy market size (2024) | $28.7 billion |
| Expected CAGR (2024-2030) | 12.3% |
| Average ROI for home energy monitors | 2-3 months payback |
| Average electricity saving with monitoring | 10-15% annually |
| Indian smart meter deployment target | 250 million by 2025 |

---

## 5. System Workflow

```
┌─────────────┐     ┌──────────────┐     ┌───────────────────┐
│ ACS712      │     │              │     │ Energy Calculation │
│ Current     │────▶│   ESP32      │────▶│ P = V × I         │
│ Sensor      │     │ Micro-       │     │ E = P × t / 1000  │
│             │     │ controller   │     │ Cost = E × Rate    │
│ ZMPT101B    │     │              │     │                    │
│ Voltage     │────▶│              │     └────────┬──────────┘
│ Sensor      │     └──────────────┘              │
└─────────────┘                                    │
                                          ┌────────▼──────────┐
                                          │  Cloud Dashboard   │
                                          │  - Live Gauges     │
                                          │  - Charts          │
                                          │  - Alerts          │
                                          └────────┬──────────┘
                                                   │
                                          ┌────────▼──────────┐
                                          │  Alert Engine      │
                                          │  - WARNING >2000W  │
                                          │  - CRITICAL >3500W │
                                          │  - Daily Limit     │
                                          └────────┬──────────┘
                                                   │
                                          ┌────────▼──────────┐
                                          │  Energy Report     │
                                          │  - CSV Log         │
                                          │  - PDF Report      │
                                          │  - Monthly Summary │
                                          └───────────────────┘
```

---

## 6. Key Formulas

| Formula | Description | Example |
|---------|-------------|---------|
| `P = V × I` | Power (Watts) | 230V × 5A = 1150W |
| `E = P × t / 1000` | Energy (kWh) | 1150W × 2hrs / 1000 = 2.3 kWh |
| `Cost = E × Rate` | Cost (₹) | 2.3 kWh × ₹8 = ₹18.40 |
| `I = P / V` | Current from Power | 1150W / 230V = 5A |
| `Monthly = Daily × 30` | Monthly Estimate | 10 kWh/day × 30 = 300 kWh/month |

---

## 7. How This Project Reduces Electricity Waste

1. **Awareness** — Users see exactly how much power each appliance uses
2. **Real-time feedback** — Instant visibility into consumption changes
3. **Smart alerts** — Automated warnings prevent overuse
4. **Historical data** — Users can identify waste patterns over time
5. **Cost visibility** — Direct link between usage and money spent
6. **Behavior change** — Studies show monitoring reduces consumption by 10-15%
7. **Overload prevention** — Protects circuits and reduces electrical hazards
