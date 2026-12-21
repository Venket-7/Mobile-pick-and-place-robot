"""Small line-based serial protocol for the Arduino mobile-base controller."""
import os
import time


class ArduinoLink:
    def __init__(self, config):
        try:
            import serial
        except ImportError as exc:
            raise RuntimeError("pyserial is required. Run pip install -r requirements-pi.txt") from exc

        self.serial_module = serial
        port = os.environ.get("ROBOT_SERIAL_PORT", config.serial_port)
        self.connection = serial.Serial(
            port=port,
            baudrate=config.serial_baud,
            timeout=config.serial_timeout_seconds,
        )
        # Opening an Uno serial port resets the board on many systems.
        time.sleep(2.0)
        self.connection.reset_input_buffer()

    def send(self, command: str):
        allowed = {"START", "STOP"}
        command = command.strip().upper()
        if command not in allowed:
            raise ValueError(f"Unsupported Arduino command: {command}")
        self.connection.write((command + "\n").encode("ascii"))
        self.connection.flush()

    def read_messages(self):
        messages = []
        while self.connection.in_waiting:
            raw = self.connection.readline()
            if not raw:
                break
            try:
                message = raw.decode("utf-8", errors="replace").strip()
            except Exception:
                continue
            if message:
                messages.append(message)
        return messages

    def close(self):
        if self.connection and self.connection.is_open:
            self.connection.close()
