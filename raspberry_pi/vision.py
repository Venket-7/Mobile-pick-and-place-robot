"""Picamera2 acquisition and HSV object localization."""
from dataclasses import dataclass
from typing import Optional, Tuple

import cv2
import numpy as np


@dataclass
class Detection:
    center_x_px: int
    center_y_px: int
    width_px: int
    height_px: int
    area_px: float
    x_cm: float
    y_cm: float
    distance_cm: float
    display_frame_bgr: np.ndarray


class ObjectVision:
    def __init__(self, config):
        try:
            from picamera2 import Picamera2
        except ImportError as exc:
            raise RuntimeError(
                "Picamera2 is missing. Install it with: sudo apt install python3-picamera2"
            ) from exc

        self.config = config
        self.camera = Picamera2()
        camera_config = self.camera.create_preview_configuration(
            main={"format": "RGB888", "size": (config.camera_width, config.camera_height)}
        )
        self.camera.configure(camera_config)
        self.camera.start()
        self.closed = False

    def read_detection(self) -> Tuple[np.ndarray, Optional[Detection]]:
        # Picamera2's RGB888 stream is arranged as BGR bytes for OpenCV use.
        frame_bgr = self.camera.capture_array()
        hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)

        low1 = np.array(self.config.red_hsv_low_1, dtype=np.uint8)
        high1 = np.array(self.config.red_hsv_high_1, dtype=np.uint8)
        low2 = np.array(self.config.red_hsv_low_2, dtype=np.uint8)
        high2 = np.array(self.config.red_hsv_high_2, dtype=np.uint8)
        mask = cv2.bitwise_or(
            cv2.inRange(hsv, low1, high1), cv2.inRange(hsv, low2, high2)
        )
        kernel = np.ones((5, 5), dtype=np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        display = frame_bgr.copy()
        if not contours:
            cv2.putText(display, "No target detected", (12, 25), cv2.FONT_HERSHEY_SIMPLEX,
                        0.6, (0, 0, 255), 2)
            return display, None

        contour = max(contours, key=cv2.contourArea)
        area = float(cv2.contourArea(contour))
        if area < self.config.min_contour_area_px:
            cv2.putText(display, "No target detected", (12, 25), cv2.FONT_HERSHEY_SIMPLEX,
                        0.6, (0, 0, 255), 2)
            return display, None

        x, y, width, height = cv2.boundingRect(contour)
        center_x = x + width // 2
        center_y = y + height // 2
        object_width = max(width, height)
        if object_width <= 0:
            return display, None

        # Approximate pinhole width estimate from the uploaded prototype formula:
        # distance ~= known_object_width * focal_length_px / observed_width_px.
        distance_cm = (
            self.config.object_width_cm * self.config.distance_focal_length_px / object_width
        )
        x_cm = (center_x - self.config.camera_width / 2.0) / self.config.pixels_per_cm
        y_cm = (self.config.camera_height / 2.0 - center_y) / self.config.pixels_per_cm

        cv2.rectangle(display, (x, y), (x + width, y + height), (0, 255, 0), 2)
        cv2.circle(display, (center_x, center_y), 5, (255, 0, 0), -1)
        cv2.putText(
            display,
            f"x={x_cm:.1f}cm y={y_cm:.1f}cm d~{distance_cm:.1f}cm",
            (x, max(20, y - 10)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 2,
        )
        detection = Detection(
            center_x_px=center_x,
            center_y_px=center_y,
            width_px=width,
            height_px=height,
            area_px=area,
            x_cm=x_cm,
            y_cm=y_cm,
            distance_cm=distance_cm,
            display_frame_bgr=display,
        )
        return display, detection

    def close(self):
        if not self.closed:
            self.camera.stop()
            self.closed = True
