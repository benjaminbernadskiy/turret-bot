import time
import threading
from flask import Flask, render_template, redirect, url_for
from motor import DCMotor
from vision import VisionTracker
from shooter import Shooter
import cv2
from flask import Response

app = Flask(__name__)

# --------- Motors ---------
fl = DCMotor(26, 16)
fr = DCMotor(5, 6)
bl = DCMotor(27, 17)
br = DCMotor(24, 23)
vision_tracker = VisionTracker(fl, fr, bl, br)
vision_thread = None


flywheel = DCMotor(9, 10, pwm_pin=12)
shooter = Shooter(25)

# Thread control
flywheel_thread = None
flywheel_stop_flag = threading.Event()

def ramp_flywheel(target_speed=0.5, ramp_time=5.0, steps=50):
    global flywheel_stop_flag
    for i in range(steps + 1):
        if flywheel_stop_flag.is_set():
            flywheel.stop()
            return
        speed = i / steps * target_speed
        flywheel.forward(speed)
        time.sleep(ramp_time / steps)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/move/<cmd>")
def move(cmd):
    speed = 1.0
    if cmd == "forward":
        fl.forward(speed); fr.forward(speed)
        bl.forward(speed); br.forward(speed)
    elif cmd == "backward":
        fl.backwards(speed); fr.backwards(speed)
        bl.backwards(speed); br.backwards(speed)
    elif cmd == "left":
        fl.forward(speed); br.backwards(speed);
    elif cmd == "right":
        fr.forward(speed); bl.backwards(speed);
    elif cmd == "stop":
        fl.stop(); fr.stop(); bl.stop(); br.stop()
    return redirect(url_for("index"))

@app.route("/flywheel/<action>")
def flywheel_control(action):
    global flywheel_thread, flywheel_stop_flag

    if action == "on":
        flywheel.forward(1)

    elif action == "off":
        flywheel_stop_flag.set()
        flywheel.stop()

    return redirect(url_for("index"))

@app.route("/shoot")
def do_shoot():
    shooter.shoot()
    return redirect(url_for("index"))
    
@app.route("/vision/on")
def vision_on():
    global vision_thread
    print("VISION MODE REQUESTED")

    if vision_thread is None or not vision_thread.is_alive():
        print("STARTING VISION THREAD")
        vision_thread = threading.Thread(
            target=vision_tracker.run,
            daemon=True
        )
        vision_thread.start()

    return redirect(url_for("index"))


@app.route("/video_feed")
def video_feed():
    return Response(gen_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


def gen_frames():
    while True:
        if vision_tracker.latest_frame is None:
            time.sleep(0.05)
            continue

        frame = vision_tracker.latest_frame
        ret, buffer = cv2.imencode('.jpg', frame)
        if not ret:
            continue

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' +
               buffer.tobytes() + b'\r\n')
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
