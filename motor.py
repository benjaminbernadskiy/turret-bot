from gpiozero import DigitalOutputDevice, PWMOutputDevice
from time import sleep

class DCMotor:
    def __init__(self, pin1, pin2, pwm_pin=None, freq=1000):
        self.pin1 = DigitalOutputDevice(pin1)
        self.pin2 = DigitalOutputDevice(pin2)
        self.pwm_pin = None
        if pwm_pin is not None:
            self.pwm_pin = PWMOutputDevice(pwm_pin, frequency=freq)
            self.pwm_pin.value = 0

    def forward(self, speed=1.0):
        self.pin1.on()
        self.pin2.off()
        if self.pwm_pin:
            self.pwm_pin.value = speed  # 0.0 to 1.0

    def backwards(self, speed=1.0):
        self.pin1.off()
        self.pin2.on()
        if self.pwm_pin:
            self.pwm_pin.value = speed

    def stop(self):
        self.pin1.off()
        self.pin2.off()
        if self.pwm_pin:
            self.pwm_pin.value = 0
        sleep(0.1)
