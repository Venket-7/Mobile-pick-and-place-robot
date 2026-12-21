"""Optional QR-code + MySQL inventory experiment.

This is kept separate because the uploaded QR/database prototype was not the
same executable loop as the direct camera-to-IK pick-and-place controller.
QR payload format: ProductID=101,Name=Widget,Size=Small,Quantity=5
"""
import os
import re
import sys

import cv2
import mysql.connector
from picamera2 import Picamera2
from pyzbar.pyzbar import decode


def parse_qr_payload(payload: str) -> dict:
    result = {}
    for field in payload.split(","):
        if "=" not in field:
            raise ValueError(f"Invalid QR field: {field!r}")
        key, value = field.split("=", 1)
        result[key.strip()] = value.strip()
    required = {"ProductID", "Name", "Size", "Quantity"}
    missing = required.difference(result)
    if missing:
        raise ValueError(f"QR payload is missing fields: {', '.join(sorted(missing))}")
    return result


def connect_database():
    host = os.environ.get("MYSQL_HOST", "localhost")
    user = os.environ.get("MYSQL_USER", "root")
    password = os.environ.get("MYSQL_PASSWORD")
    database = os.environ.get("MYSQL_DATABASE", "warehouse_db")
    if not password:
        raise RuntimeError("Set MYSQL_PASSWORD in the environment; do not hard-code credentials.")
    if not re.fullmatch(r"[A-Za-z0-9_]+", database):
        raise ValueError("MYSQL_DATABASE may contain only letters, digits, and underscores")

    bootstrap = mysql.connector.connect(host=host, user=user, password=password)
    cursor = bootstrap.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{database}`")
    cursor.close()
    bootstrap.close()

    connection = mysql.connector.connect(
        host=host, user=user, password=password, database=database
    )
    cursor = connection.cursor()
    cursor.execute(
        """CREATE TABLE IF NOT EXISTS products (
            ProductID VARCHAR(64) NOT NULL,
            Name VARCHAR(100) NOT NULL,
            Size VARCHAR(40),
            Quantity VARCHAR(40),
            X_Coord INT,
            Y_Coord INT,
            ScannedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (ProductID, ScannedAt)
        )"""
    )
    connection.commit()
    cursor.close()
    return connection


def main():
    connection = None
    camera = None
    cursor = None
    try:
        connection = connect_database()
        cursor = connection.cursor()
        camera = Picamera2()
        config = camera.create_preview_configuration(
            main={"format": "RGB888", "size": (640, 480)}
        )
        camera.configure(config)
        camera.start()
        print("QR inventory scanner active. Press q in the preview to quit.")

        while True:
            # Picamera2 RGB888 arrays are BGR-ordered for OpenCV.
            frame_bgr = camera.capture_array()
            qr_codes = decode(cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY))
            for qr in qr_codes:
                payload = qr.data.decode("utf-8", errors="strict")
                info = parse_qr_payload(payload)
                x, y = int(qr.rect.left + qr.rect.width / 2), int(qr.rect.top + qr.rect.height / 2)
                cursor.execute(
                    """INSERT INTO products
                    (ProductID, Name, Size, Quantity, X_Coord, Y_Coord)
                    VALUES (%s, %s, %s, %s, %s, %s)""",
                    (info["ProductID"], info["Name"], info["Size"], info["Quantity"], x, y),
                )
                connection.commit()
                print(f"Saved QR item {info['ProductID']} at pixel ({x}, {y})")
                cv2.putText(frame_bgr, "QR saved", (10, 30), cv2.FONT_HERSHEY_SIMPLEX,
                            0.7, (0, 255, 0), 2)
                break

            cv2.imshow("QR inventory experiment", frame_bgr)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    except KeyboardInterrupt:
        pass
    except Exception as exc:
        print(f"QR inventory error: {exc}", file=sys.stderr)
        raise
    finally:
        if camera is not None:
            camera.stop()
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
