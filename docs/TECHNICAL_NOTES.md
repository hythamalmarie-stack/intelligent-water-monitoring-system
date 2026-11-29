# Evidence and technical notes

## Source material

This repository is based on the team's final project report dated May 4, 2025, the Python program supplied by Hytham, and the supplied 1 minute 50 second prototype video. The report title is **Intelligent Water Monitoring and Management System for Wells and Dams Using AI and Automated Control**. A public archive of that report is included under `reports/`.

The published video is a 25-second silent excerpt assembled from 10–17 seconds and 45–63 seconds of the original recording. It shows the physical setup and the flight demonstration. It excludes source-code screens with credentials and the phone's messaging screen. It is not the complete original narration.

## What is supported

The supplied Python code implements serial reception, on-screen sensor values, CSV logging, YOLO detection, image capture, Tello control and a Twilio message call. The Arduino appendix implements sensor acquisition and relay control. The report documents controlled demonstrations; screenshots and footage illustrate the prototype.

No quantitative detection benchmark or independently verified sensor calibration dataset was provided. No new real-hardware evaluation was performed when preparing this repository. The tests cover software behavior without controlling hardware or sending messages.

## Historical report discrepancies

| Topic | Publication interpretation |
|---|---|
| Pump controller | Narrative sections mention Pi GPIO, but the supplied firmware controls an active-low relay on Arduino D4. The repository diagram follows the firmware. |
| Sensor list | Some sections mention temperature, turbidity or pressure. The supplied integration code reads pH, TDS, distance and valid count; additional sensor support is not claimed. |
| Water level | The sketch measures ultrasonic distance, subtracts 5 cm and clamps at zero. It does not compute calibrated water depth. |
| Drowning | The model detects objects/people. It does not classify drowning behavior or establish an emergency by itself. |
| Water safety | pH and TDS alone do not constitute a complete potability assessment. No drinking-water certification is claimed. |
| Drone processing | In the supplied Python, YOLO inference executes on the computer running Python; the Tello streams video. |
| Flight height | The original printed message mentions 50 cm, but the mission contains no explicit 50 cm altitude command. That claim is removed. |
| Detection classes | Target selection now resolves class names from the loaded model rather than using 88 for teddy bear. |
| Internet | Drone Wi-Fi transports local video/control. Twilio separately requires internet access. |

The public report is a redacted historical archive, not a rewritten or newly validated engineering report. Placeholder image notices mark omitted signatures or screenshots. Redaction and document conversion can change pagination; the original table of contents is retained as an archival element. The original report's technical claims should be read alongside this page.

## Primary documentation

- [Ultralytics COCO classes](https://github.com/ultralytics/ultralytics/blob/main/ultralytics/cfg/datasets/coco.yaml)
- [Ultralytics prediction mode](https://docs.ultralytics.com/modes/predict/)
- [DJITelloPy API](https://djitellopy.readthedocs.io/en/latest/tello/)
- [pySerial API](https://pyserial.readthedocs.io/en/latest/pyserial_api.html)
- [Python Tkinter threading model](https://docs.python.org/3/library/tkinter.html#threading-model)
- [Twilio WhatsApp documentation](https://www.twilio.com/docs/whatsapp)
- [Twilio Auth Token rotation](https://www.twilio.com/docs/iam/api/authtoken)
- [Arduino pulseIn](https://docs.arduino.cc/language-reference/en/functions/advanced-io/pulseIn/)

Documentation links explain the dependencies; they do not validate the project's experimental results.
