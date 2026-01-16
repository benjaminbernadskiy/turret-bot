from gpiozero import Servo
from time import sleep
import time

class Shooter:
    def __init__(self, pin):
        # gpiozero Servo maps -1 (0°) to +1 (180°)
        self.servo = Servo(pin, min_pulse_width=0.0005, max_pulse_width=0.0025)
        self.cooldown = 2  # seconds between shots
        self.last_shot = 0
        self.rest_angle = 180
        self.rest()  # move to rest at startup

    def angle_to_value(self, angle):
        # Convert 0-180° to -1..1 for gpiozero Servo
        return (angle / 90.0) - 1

    def rest(self):
        self.servo.value = self.angle_to_value(self.rest_angle)

    def shoot(self):
        now = time.time()
        if now - self.last_shot < self.cooldown:
            return False
        self.last_shot = now

        # Move servo to 80° then back to 180°
        self.servo.value = self.angle_to_value(80)
        sleep(0.3)
        self.rest()
        sleep(0.3)
        return True
