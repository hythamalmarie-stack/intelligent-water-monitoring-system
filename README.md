# Intelligent Water Monitoring and Management System

### Water sensing, automated pump control and drone-based visual monitoring

A **2025 Computer Engineering graduation project at King Khalid University**, combining Arduino water sensors, a Raspberry Pi interface, a DJI Tello drone and YOLOv8 object detection in a physical water-tank prototype.

[Project website](https://hythamalmarie-stack.github.io/intelligent-water-monitoring-system/) · [Public project report](docs/reports/Project_Report_Public.pdf) · [Demo video](docs/media/prototype-demo-public.mp4) · [Setup guide](docs/SETUP.md)

![Physical water-monitoring prototype](docs/assets/prototype.jpg)

## The problem

Water-storage facilities need visibility into changing water conditions, rising water levels and the presence of people nearby. This project explores how low-cost sensing, automated control and computer vision can support operator awareness in one interface.

## What the prototype does

| Component | Function |
|---|---|
| pH and TDS sensors | Send measurements through Arduino serial communication |
| Ultrasonic sensor and relay | Provide a distance signal and operate the pump using the Arduino sketch's configured thresholds |
| Raspberry Pi and Python | Combine serial readings, CSV logging and a Tkinter interface |
| DJI Tello and YOLOv8n | Stream video and detect people; an optional teddy-bear target supports the demonstration |
| Twilio WhatsApp | Submit an operator alert when explicitly configured and enabled |

The publication code requires manual confirmation to start its flight demonstration. It never takes off just because the interface opens. Alerts and image captures use a five-minute cooldown.

## System architecture

```mermaid
flowchart TD
    S["pH, TDS and ultrasonic sensors"] --> A["Arduino"]
    A -->|"USB serial readings"| P["Raspberry Pi · Python"]
    A -->|"Relay control"| M["Water pump"]
    D["Tello camera"] -->|"Wi-Fi video"| P
    P --> G["Tkinter display and CSV logs"]
    P --> Y["YOLOv8 detection"]
    Y --> C["Local captures"]
    Y --> W["Optional WhatsApp alert"]
```

This diagram follows the supplied Python and Arduino code. Some narrative sections of the historical report describe a different pump-control arrangement; see [technical notes](docs/TECHNICAL_NOTES.md).

## Explore the project

| Resource | Location |
|---|---|
| Main Python interface | [src/water_monitor.py](src/water_monitor.py) |
| Serial parsing and target selection | [src/sensor_protocol.py](src/sensor_protocol.py) |
| Recovered Arduino sketch | [firmware/water_controller/water_controller.ino](firmware/water_controller/water_controller.ino) |
| Installation, wiring and operation | [docs/SETUP.md](docs/SETUP.md) |
| Public report archive | [PDF](docs/reports/Project_Report_Public.pdf) · [Word](docs/reports/Project_Report_Public.docx) |
| Public demo excerpt | [MP4](docs/media/prototype-demo-public.mp4) |
| Changes from the supplied code | [docs/CODE_CHANGES.md](docs/CODE_CHANGES.md) |
| Evidence, limitations and sources | [docs/TECHNICAL_NOTES.md](docs/TECHNICAL_NOTES.md) |

## Quick start

Use Python 3.10 or newer with Tk support. The dependency ranges are publication requirements, not the original project's exact environment lock.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/water_monitor.py --help
```

Windows activation: `.venv\Scripts\activate`.

```bash
# Open the interface without connecting to a drone or serial device:
python src/water_monitor.py --no-serial

# Arduino readings only (adjust the serial port):
python src/water_monitor.py --port /dev/ttyUSB0

# Arduino + Tello video, without flight or external messages:
python src/water_monitor.py --port /dev/ttyUSB0 --drone
```

Follow the [setup guide](docs/SETUP.md) before enabling flight or WhatsApp. The desktop program requires a local graphical environment; GitHub Pages hosts the project presentation, not the hardware interface.

## Evidence and limitations

The original report describes controlled prototype demonstrations of sensor display, pump activation and object detection. It does not provide a benchmark dataset, detection precision/recall measurements, water-potability validation or field reliability statistics. The video is a demonstration, not a performance evaluation.

- Detecting a person or a toy does **not** establish that someone is drowning.
- pH and TDS readings do **not** establish that water is safe to drink.
- The serial distance field is a sensor-derived distance with an offset; it is not a calibrated water-depth measurement.
- The public code includes documented publication fixes and has not been retested on the original hardware.
- The historical report retains its original technical content; consult the technical notes for inconsistencies.

## Project team

- **Hytham Yahya Al Marie**
- **Ibrahim Msfer Al Mousa**
- **Rayan Ahmed Saleh Asiri**

**Supervisor:** Dr. Jamel Baili · **Institution:** King Khalid University · **Report date:** May 4, 2025.

Team names are credited from the submitted report. Individual responsibilities are not assigned here because a verified role breakdown was not supplied.

## Validation

```bash
python -m unittest discover -s tests -v
python -m compileall -q src tests
```

These checks exercise malformed serial input and model class-name mapping. They do not run the drone, pump, YOLO inference or Twilio. No external messages are sent by tests.

## Publication and privacy

The public report removes credentials, private phone numbers, student IDs, signatures and screenshots exposing private information. Its layout and original academic content are retained where practical. The public video is a short, silent excerpt of the supplied recording; source-code and messaging screens are omitted.

Use your own credentials in a local `.env` file, never in source code. Captures and sensor logs remain in the ignored `runtime/` folder. See [.env.example](.env.example).

No blanket license has been applied to the team's report, code or media. Third-party libraries and model weights retain their respective licenses. See [NOTICE.md](NOTICE.md).
