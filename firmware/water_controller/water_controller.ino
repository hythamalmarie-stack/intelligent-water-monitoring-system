// Recovered from the 2025 project-report appendix.
// Publication edits: removed a stray token; reject ultrasonic timeout samples.
// Board, wiring and calibration must be verified before use.
const int PH_PIN = A0;
const int EC_PIN = A1;
#define TRIG_PIN 3
#define ECHO_PIN 2
#define PUMP_PIN 4

float calibration_value = 25.00;
int buffer_arr[10], temp;
unsigned long int avgval;
float ph_act, tdsValue, distance_cm;

bool pump_on = false;
unsigned long pump_start_time = 0;
unsigned long last_pump_end_time = 0;  
const unsigned long pump_duration = 30000;     
const unsigned long cooldown_duration = 300000; 

int valid_distance_count = 0;
const int required_valid_count = 5;

void setup() {
  Serial.begin(115200);  
  delay(1000);
  // Serial.println("System Started...");

  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  pinMode(PUMP_PIN, OUTPUT);
  digitalWrite(PUMP_PIN, HIGH);  
}

void loop() {
  read_pH();
  read_TDS();
  read_ultrasonic_avg();
  Serial.print(ph_act, 2);
  Serial.print(",");
  Serial.print(tdsValue, 2);
  Serial.print(",");
  Serial.print(distance_cm, 1);
  Serial.print(",");
  Serial.println(valid_distance_count);  

  unsigned long now = millis();

  if (!pump_on) {
    if (now - last_pump_end_time >= cooldown_duration) {
      if (distance_cm >= 5 && distance_cm <= 20) {
        valid_distance_count++;
      } else {
        valid_distance_count = 0; 
      }

      if (valid_distance_count >= required_valid_count) {
        digitalWrite(PUMP_PIN, LOW);
        pump_on = true;
        pump_start_time = now;
        // Serial.println("[PUMP] ON");
        valid_distance_count = 0; 
      }
    } else {
      // Serial.println("[INFO] Waiting for cooldown period...");
    }

  } else {
    if (now - pump_start_time >= pump_duration) {
      digitalWrite(PUMP_PIN, HIGH); 
      pump_on = false;
      last_pump_end_time = now;
      // Serial.println("[PUMP] OFF");
      delay(500);
      read_ultrasonic_avg(); 
    }
  }

  delay(500); 
}

void read_pH() {
  for (int i = 0; i < 10; i++) {
    buffer_arr[i] = analogRead(PH_PIN);
    delay(30);
  }

  for (int i = 0; i < 9; i++) {
    for (int j = i + 1; j < 10; j++) {
      if (buffer_arr[i] > buffer_arr[j]) {
        temp = buffer_arr[i];
        buffer_arr[i] = buffer_arr[j];
        buffer_arr[j] = temp;
      }
    }
  }

  avgval = 0;
  for (int i = 2; i < 8; i++) avgval += buffer_arr[i];
  float volt = (float)avgval * 5.0 / 1024 / 6;
  ph_act = -5.70 * volt + calibration_value;
}

void read_TDS() {
  int ecRaw_sum = 0;

  for (int i = 0; i < 10; i++) {
    ecRaw_sum += analogRead(EC_PIN);
    delay(30);
  }

  float ecRaw_avg = ecRaw_sum / 10.0;
  float voltageEC = ecRaw_avg * (5.0 / 1023.0);

  tdsValue = ((133.42 * voltageEC * voltageEC * voltageEC
              - 255.86 * voltageEC * voltageEC
              + 857.39 * voltageEC) * 0.5) - 200;
}
         void read_ultrasonic_avg() {
  float distance_total = 0;
  int valid_readings = 0;

  for (int i = 0; i < 10; i++) {
    digitalWrite(TRIG_PIN, LOW);
    delayMicroseconds(2);
    digitalWrite(TRIG_PIN, HIGH);
    delayMicroseconds(10);
    digitalWrite(TRIG_PIN, LOW);

    long duration = pulseIn(ECHO_PIN, HIGH, 20000UL);
    float distance = duration * 0.034 / 2;

    if (duration > 0 && distance > 0 && distance <= 50.0) {
      distance_total += distance;
      valid_readings++;
    }

    delay(50);
  }
  if (valid_readings > 0) {
    distance_cm = distance_total / valid_readings;
    distance_cm -= 5.0;
    if (distance_cm < 0) distance_cm = 0;
  } else {
    distance_cm=0;
}
}
