import cv2
import numpy as np
import time
from motor import DCMotor

class VisionTracker:
	def __init__(self, fl, fr, bl, br, target_path="download.jpeg"):
		self.fl = fl
		self.fr = fr
		self.bl = bl
		self.br = br

		self.latest_frame = None

		self.cap = cv2.VideoCapture(0)
		time.sleep(1)
		if not self.cap.isOpened():
			raise RuntimeError("CAMERA FAILED TO OPEN")

		self.target_img = cv2.imread(target_path, cv2.IMREAD_GRAYSCALE)
		if self.target_img is None:
			raise ValueError("Target image not found")

		self.orb = cv2.ORB_create(nfeatures=1000)
		self.kp_t, self.des_t = self.orb.detectAndCompute(self.target_img, None)
		if self.des_t is None:
			raise RuntimeError("No features in target image")

		self.matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)

		self.deadzone = 40
		self.target_y_ratio = 0.30
		self.min_matches = 180

		self.detect_interval = 0.1
		self.last_detect = 0

	def stop(self):
		self.fl.stop()
		self.fr.stop()
		self.bl.stop()
		self.br.stop()

	def move_forward(self):
		self.fl.forward()
		self.fr.forward()
		self.bl.forward()
		self.br.forward()

	def move_backward(self):
		self.fl.backwards()
		self.fr.backwards()
		self.bl.backwards()
		self.br.backwards()

	def move_left(self):
		self.fl.backwards()
		self.fr.forward()
		self.bl.backwards()
		self.br.forward()

	def move_right(self):
		self.fl.forward()
		self.fr.backwards()
		self.bl.forward()
		self.br.backwards()

	def run(self):
		while True:
			ret, frame = self.cap.read()
			if not ret:
				continue

			self.latest_frame = frame.copy()

			now = time.time()
			if now - self.last_detect < self.detect_interval:
				time.sleep(0.01)
				continue
			self.last_detect = now

			gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
			kp_f, des_f = self.orb.detectAndCompute(gray, None)

			if des_f is None:
				self.stop()
				continue

			matches = self.matcher.match(self.des_t, des_f)
			#print(len(matches))
			if len(matches) < self.min_matches:
				self.stop()
				continue

			matches = sorted(matches, key=lambda x: x.distance)
			pts = np.array([kp_f[m.trainIdx].pt for m in matches[:self.min_matches]])

			cx = int(np.mean(pts[:, 0]))
			cy = int(np.mean(pts[:, 1]))

			h, w = frame.shape[:2]
			desired_x = w // 2
			desired_y = int(h * self.target_y_ratio)

			dx = cx - desired_x
			dy = cy - desired_y

			if abs(dx) < self.deadzone and abs(dy) < self.deadzone:
				self.stop()
				print("stop")
			elif dy < -self.deadzone:
				#self.move_forward()
				print("forward")
			elif dy > self.deadzone:
				#self.move_backward()
				print("back")
			elif dx < -self.deadzone:
				#self.move_left()
				print("left")
			elif dx > self.deadzone:
				#self.move_right()
				print("right")
