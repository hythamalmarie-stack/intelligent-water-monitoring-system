# Publication changes

The original work is the 2025 capstone. This repository's Python entry point is a publication adaptation of the Python code supplied by Hytham, not an unchanged historical snapshot. Firmware was recovered from the original report appendix.

| Change | Reason |
|---|---|
| Removed embedded Twilio credentials and private numbers | Configuration belongs in a local ignored environment file |
| Explicit `main()` and hardware flags | Importing modules or opening the interface must not start a flight or send messages |
| Manual flight button and confirmation | Replaces automatic takeoff at GUI startup |
| Name-based detection targets | The supplied teddy-bear ID 88 is outside the standard 80-class COCO mapping; the standard teddy-bear ID is 77 |
| Optional toy detection and accurate alert wording | A toy detection is labeled as a toy, not reported as a person |
| Worker threads and queues | Keeps sensor reads, inference and network requests off the Tk UI thread |
| Missing-device handling | Stops the serial worker on connection failure instead of spinning continuously |
| CSV header guard, full timestamps and flush | Avoids duplicate headers and makes recorded measurements easier to trace |
| Connection shutdown and landing attempt | Requests cleanup when the UI closes or the mission fails |
| Repeated RC commands in the flight demo | Maintains commands during timed motion; no fixed-height claim |
| Corrected sensor-distance label | The appendix produces an offset distance, not calibrated water depth |
| Firmware extraction cleanup | Removed one stray `valid_distance_count` token from the report transcription |
| Ultrasonic timeout handling | Excludes `pulseIn` timeouts from averaging instead of treating them as zero-distance echoes |

Calibration equations, pump thresholds, pulse timeout, relay polarity, pump duration and initial cooldown are retained from the appendix and documented explicitly. They are not validated deployment parameters.

The report archive preserves the historical code, with private values redacted. Its appendix may therefore differ from the runnable publication edition. No original model was retrained and no new accuracy results are claimed.
