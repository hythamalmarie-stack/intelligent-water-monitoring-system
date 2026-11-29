# Setup and operation

## Hardware

The report describes a Raspberry Pi, an Arduino, pH and TDS modules, an HC-SR04 ultrasonic sensor, a relay-controlled mini water pump and a DJI Tello. The report contains inconsistent component references, so verify the actual board, voltages and wiring against the physical prototype.

The **recovered Arduino code** uses this mapping:

| Signal | Arduino pin |
|---|---|
| pH analog input | A0 |
| TDS/EC analog input | A1 |
| Ultrasonic trigger | D3 |
| Ultrasonic echo | D2 |
| Active-low pump relay | D4 |

The firmware's calibration equations assume a 5 V, 10-bit ADC. Do not use these constants unchanged on a board with a different ADC reference or resolution. The relay controls the pump's separately powered circuit; a GPIO pin is not a pump power supply. Verify relay polarity and electrical ratings before attaching the pump. USB serial operates at **115200 baud**.

## Install

1. Install Python 3.10+ and Tk support. On Raspberry Pi OS, the Tk package is typically `python3-tk`. A desktop display is required.
2. Create a virtual environment and install `requirements.txt` as shown in the root README.
3. Open `firmware/water_controller/water_controller.ino` in Arduino IDE. Select the actual board and port, then compile and upload after reviewing its pins and thresholds.
4. Find the serial port with `python -m serial.tools.list_ports`. Linux often uses `/dev/ttyUSB0` or `/dev/ttyACM0`; Windows uses a `COM` port; macOS uses a `/dev/cu.*` port. Grant serial-port access through your OS when needed.
5. Start sensor-only operation: `python src/water_monitor.py --port YOUR_PORT`.

The Arduino emits one line in this format:

```text
pH,TDS,distance_cm,valid_count
```

For example, `7.20,150.00,12.5,3` is an **illustrative protocol example**, not a measured result.

## Pump behavior inherited from the appendix

The active-low relay turns on after five qualifying averaged distance readings in the inclusive range **5–20 cm**. The sketch runs the pump for **30 seconds** and applies a **300-second cooldown**. Because `last_pump_end_time` starts at zero, the same cooldown also delays initial activation after startup. These are prototype constants, not recommended settings for a real dam.

The distance calculation subtracts 5 cm from the averaged ultrasonic distance and clamps negative results to zero. Its geometry must be calibrated to the installation; it should not be labeled water depth without that conversion. Invalid ultrasonic echoes are excluded in the publication edition. pH/TDS calibration equations remain those in the report, including the TDS offset of -200; numeric readings are logged without silently clipping them.

## Tello video

Connect the computer running the program to the Tello Wi-Fi network, then add `--drone`. Install/download the YOLO weights while internet is available; `yolov8n.pt` may be downloaded automatically by Ultralytics if it is absent. Use `--model /path/to/yolov8n.pt` for a local file.

Tello's local Wi-Fi link and Twilio's internet connection are separate requirements. A computer connected only to the drone network may have no internet. Configure a suitable second network interface or route if both are needed; the application does not create that connectivity.

```bash
python src/water_monitor.py --port YOUR_PORT --drone
```

Person detection is enabled by default. Add `--include-teddy` to include the toy target used in the prototype demonstration. Class IDs are resolved from model names; an alert names what was actually detected.

## Supervised flight demonstration

Add `--enable-flight` only in a clear, supervised test area. The UI then enables **Start supervised flight demo** after a Tello connection succeeds and asks for confirmation before takeoff. The demo checks a minimum battery reading of 30%, takes off, sends timed forward/backward RC commands, and attempts to land in `finally`. It does not enforce a 50 cm flight height, guarantee a travel distance, or replace physical supervision.

```bash
python src/water_monitor.py --port YOUR_PORT --drone --enable-flight
```

Closing the interface requests worker shutdown and landing. Communication failures can still prevent commands from reaching the aircraft; operator intervention may be necessary.

## Optional WhatsApp

1. Copy `.env.example` to `.env` in the repository root.
2. Configure your own replacement Twilio SID/token and sender/recipient WhatsApp addresses. The address format is `whatsapp:+<country-code><number>`.
3. Configure the sender and recipient in your own Twilio WhatsApp setup. Sandbox participation and production messaging conditions are managed by Twilio.
4. Add `--whatsapp`. Without the flag, no WhatsApp worker starts.

```bash
python src/water_monitor.py --port YOUR_PORT --drone --whatsapp
```

No example contains a real phone number or credential. The alert cooldown is five minutes and no automatic retry loop is used for a failed message.

## Outputs and troubleshooting

- `runtime/sensor_data.csv`: ISO timestamp, pH, TDS, sensor distance and valid count. Existing logs receive appended rows without duplicate headers.
- `runtime/captures/`: detected frames, at most once per cooldown.
- Missing serial connection: check port, wiring and OS permissions. No fabricated readings are generated.
- No video: check Tello power, Wi-Fi routing, model path and Python dependencies.
- No message: check all four environment variables, internet access and the Twilio sender/recipient setup.
- Missing Tk: install Tk for the same Python interpreter used by the virtual environment.

The publication edition requires physical validation before deployment. No hardware or messaging test was performed during repository preparation.
