"""Publication edition of the 2025 water-monitoring capstone.

No hardware access on import. Flight and WhatsApp require explicit opt-in.
See docs/CODE_CHANGES.md for differences from the submitted prototype.
"""
import argparse
import csv
import logging
import os
import queue
import threading
import time
from datetime import datetime
from pathlib import Path
from sensor_protocol import parse_reading, target_class_ids

LOG = logging.getLogger(__name__)


class Monitor:
    def __init__(self, root, args):
        import tkinter as tk
        from PIL import Image, ImageTk
        self.root, self.args = root, args
        self.Image, self.ImageTk = Image, ImageTk
        self.stop = threading.Event()
        self.readings = queue.Queue(maxsize=1)
        self.frames = queue.Queue(maxsize=1)
        self.status = queue.Queue()
        self.alerts = queue.Queue(maxsize=1)
        self.drone = None
        self.flight_lock = threading.Lock()
        self.flight_thread = None
        self.last_alert = float("-inf")
        self.workers = []
        self.closing = False
        root.title("Intelligent Water Monitoring | University Prototype")
        root.geometry("960x720")
        self.video = tk.Label(root, text="Video disabled. Use --drone to connect to Tello.")
        self.video.pack(pady=12)
        self.sensors = tk.Label(root, text="Waiting for sensor readings…", font=("Arial", 14))
        self.sensors.pack(pady=10)
        self.state_label = tk.Label(root, text="Starting…", wraplength=900)
        self.state_label.pack(pady=8)
        self.mission_button = tk.Button(root, text="Start supervised flight demo", command=self.start_mission,
                                       state="disabled")
        self.mission_button.pack(pady=8)
        tk.Label(root, text="Prototype: person detection is not a drowning diagnosis.\n"
                            "Sensor distance is not calibrated water depth.").pack(pady=8)
        root.protocol("WM_DELETE_WINDOW", self.close)
        args.output.mkdir(parents=True, exist_ok=True)
        if not args.no_serial:
            self.start_worker(self.read_sensors)
        if args.drone:
            self.start_worker(self.read_video)
        if args.whatsapp:
            self.start_worker(self.send_alerts)
        root.after(50, self.refresh)

    def start_worker(self, target):
        worker = threading.Thread(target=target, daemon=True)
        self.workers.append(worker)
        worker.start()

    @staticmethod
    def latest(q, value):
        try:
            q.get_nowait()
        except queue.Empty:
            pass
        q.put_nowait(value)

    def read_sensors(self):
        import serial
        csv_path = self.args.output / "sensor_data.csv"
        new_file = not csv_path.exists() or csv_path.stat().st_size == 0
        try:
            with serial.Serial(self.args.port, 115200, timeout=1) as ser, csv_path.open("a", newline="") as file:
                writer = csv.writer(file)
                if new_file:
                    writer.writerow(["Timestamp", "pH", "TDS_ppm", "SensorDistance_cm", "ValidCount"])
                    file.flush()
                self.status.put("Arduino connected.")
                self.stop.wait(2)
                while not self.stop.is_set():
                    raw = ser.read_until(b"\n", size=256)
                    if not raw or not raw.endswith(b"\n"):
                        continue
                    try:
                        reading = parse_reading(raw.decode("utf-8"))
                    except (ValueError, UnicodeError):
                        LOG.warning("Ignored malformed sensor record")
                        continue
                    self.latest(self.readings, reading)
                    writer.writerow([datetime.now().astimezone().isoformat(), reading.ph,
                                     reading.tds, reading.distance_cm, reading.valid_count])
                    file.flush()
        except Exception as exc:
            LOG.error("Serial unavailable (%s)", type(exc).__name__)
            self.status.put("Serial unavailable. Check the port, connection and permissions.")

    def read_video(self):
        import cv2
        from djitellopy import Tello
        from ultralytics import YOLO
        drone = None
        try:
            model = YOLO(self.args.model)
            classes = target_class_ids(model.names, self.args.include_teddy)
            if not classes:
                raise ValueError("Model has no configured target classes")
            drone = Tello()
            drone.connect()
            self.status.put(f"Tello connected. Battery: {drone.get_battery()}%. Flight is manual.")
            drone.streamon()
            reader = drone.get_frame_read()
            self.drone = drone
            while not self.stop.is_set():
                raw = reader.frame
                if raw is None or raw.size == 0:
                    self.stop.wait(0.1)
                    continue
                # DJITelloPy's frame reader decodes to BGR24 (see project sources).
                frame = cv2.resize(raw.copy(), (640, 480))
                results = model(frame, classes=classes, conf=self.args.confidence, verbose=False)
                detected = set()
                for result in results:
                    for box in result.boxes:
                        cls, confidence = int(box.cls[0]), float(box.conf[0])
                        name = model.names[cls]
                        detected.add(name)
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 200, 120), 2)
                        cv2.putText(frame, f"{name} {confidence:.2f}", (x1, max(18, y1-8)),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 120), 2)
                now = time.monotonic()
                if detected and now - self.last_alert >= 300:
                    self.last_alert = now
                    captures = self.args.output / "captures"
                    captures.mkdir(exist_ok=True)
                    filename = datetime.now().strftime("alert_%Y%m%d_%H%M%S.jpg")
                    if not cv2.imwrite(str(captures / filename), frame):
                        LOG.warning("Could not save capture")
                    message = "[Prototype alert] Detected: " + ", ".join(sorted(detected)) + ". Operator review required."
                    self.status.put(message)
                    if self.args.whatsapp:
                        try:
                            self.alerts.put_nowait(message)
                        except queue.Full:
                            LOG.warning("An alert is already queued")
                self.latest(self.frames, cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                self.stop.wait(0.03)
        except Exception as exc:
            LOG.error("Video unavailable (%s)", type(exc).__name__)
            self.status.put("Video unavailable. Check Tello Wi-Fi, model and dependencies.")
        finally:
            # The flight worker lands before we close the Tello connection.
            if self.flight_thread and self.flight_thread.is_alive():
                self.flight_thread.join(timeout=30)
            self.drone = None
            if drone:
                try:
                    if drone.is_flying:
                        drone.land()
                    drone.end()
                except Exception:
                    LOG.error("Drone cleanup failed; check the aircraft physically.")

    def send_alerts(self):
        from twilio.rest import Client
        from twilio.http.http_client import TwilioHttpClient
        keys = ("TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_WHATSAPP_FROM", "TWILIO_WHATSAPP_TO")
        values = [os.getenv(key, "") for key in keys]
        if not all(values):
            self.status.put("WhatsApp disabled: configure all four TWILIO environment variables.")
            return
        client = Client(values[0], values[1], http_client=TwilioHttpClient(timeout=10))
        while not self.stop.is_set():
            try:
                message = self.alerts.get(timeout=0.5)
            except queue.Empty:
                continue
            try:
                client.messages.create(body=message, from_=values[2], to=values[3])
                self.status.put("WhatsApp alert submitted.")
            except Exception as exc:
                # Avoid including credentials, recipient numbers or HTTP payloads in logs.
                LOG.error("WhatsApp failed (%s)", type(exc).__name__)
                self.status.put("WhatsApp failed. Check Twilio configuration and internet access.")

    def start_mission(self):
        from tkinter import messagebox
        if not self.args.enable_flight or self.drone is None or self.flight_lock.locked():
            return
        if messagebox.askyesno("Start flight?", "The drone will take off, move forward and backward, then land.\n"
                               "Confirm a clear supervised test area and adequate battery."):
            self.flight_thread = threading.Thread(target=self.mission, daemon=True)
            self.flight_thread.start()

    def mission(self):
        if not self.flight_lock.acquire(blocking=False):
            return
        drone = self.drone
        try:
            if drone is None or self.stop.is_set():
                return
            if drone.get_battery() < 30:
                self.status.put("Flight cancelled: battery below 30%.")
                return
            drone.takeoff()
            if self.stop.wait(3):
                return
            for speed in (40, -40):
                # Repeat RC commands during the timed movement; no fixed-height claim.
                end = time.monotonic() + 2
                while time.monotonic() < end and not self.stop.is_set():
                    drone.send_rc_control(0, speed, 0, 0)
                    self.stop.wait(0.1)
                drone.send_rc_control(0, 0, 0, 0)
                if self.stop.wait(1):
                    break
        except Exception as exc:
            LOG.error("Flight failed (%s)", type(exc).__name__)
            self.status.put("Flight error. Check the aircraft.")
        finally:
            if drone is not None:
                try:
                    drone.send_rc_control(0, 0, 0, 0)
                    if drone.is_flying:
                        drone.land()
                except Exception:
                    LOG.error("Landing failed; operator intervention required.")
            self.flight_lock.release()

    def refresh(self):
        try:
            r = self.readings.get_nowait()
            self.sensors.config(text=f"pH: {r.ph:.2f} | TDS: {r.tds:.2f} ppm | "
                                f"Sensor distance: {r.distance_cm:.1f} cm | Valid count: {r.valid_count}")
        except queue.Empty:
            pass
        try:
            frame = self.frames.get_nowait()
            image = self.ImageTk.PhotoImage(self.Image.fromarray(frame))
            self.video.configure(image=image, text="")
            self.video.image = image
        except queue.Empty:
            pass
        while not self.status.empty():
            self.state_label.configure(text=self.status.get_nowait())
        enabled = self.args.enable_flight and self.drone is not None and not self.flight_lock.locked()
        self.mission_button.configure(state="normal" if enabled and not self.closing else "disabled")
        if not self.closing:
            self.root.after(50, self.refresh)

    def close(self):
        self.closing = True
        self.stop.set()
        self.mission_button.configure(state="disabled")
        self.state_label.configure(text="Closing connections. If airborne, waiting for landing…")
        self.finish_close()

    def finish_close(self):
        active = any(worker.is_alive() for worker in self.workers)
        active = active or (self.flight_thread is not None and self.flight_thread.is_alive())
        if active:
            self.root.after(200, self.finish_close)
        else:
            self.root.destroy()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", default=os.getenv("ARDUINO_PORT", "/dev/ttyUSB0"))
    parser.add_argument("--no-serial", action="store_true")
    parser.add_argument("--drone", action="store_true", help="Connect to Tello and start video")
    parser.add_argument("--enable-flight", action="store_true", help="Enable the manual flight button")
    parser.add_argument("--whatsapp", action="store_true", help="Enable alerts using environment credentials")
    parser.add_argument("--include-teddy", action="store_true", help="Also detect teddy bears for the prototype demonstration")
    parser.add_argument("--model", default="yolov8n.pt")
    parser.add_argument("--confidence", type=float, default=0.25)
    parser.add_argument("--output", type=Path, default=Path("runtime"))
    args = parser.parse_args()
    if not 0 <= args.confidence <= 1:
        parser.error("--confidence must be between 0 and 1")
    if args.enable_flight and not args.drone:
        parser.error("--enable-flight requires --drone")
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    from dotenv import load_dotenv
    load_dotenv()
    import tkinter as tk
    root = tk.Tk()
    Monitor(root, args)
    root.mainloop()


if __name__ == "__main__":
    main()
