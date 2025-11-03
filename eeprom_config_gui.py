import sys
import struct
import serial
import time
import json
from serial.tools import list_ports
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox, QGroupBox, QFileDialog
)
from PyQt6.QtCore import Qt


class TeensyConfigGUI(QWidget):
    def __init__(self, serial_port):
        super().__init__()
        self.serial_port = serial_port
        self.params = {}
        self.initUI()
        self.read_config()

    def initUI(self):
        self.setWindowTitle('Teensy Configuration GUI')
        layout = QVBoxLayout()

        # Create groups for better organization
        intervals_group = self.create_group("Intervals", ['NTC_interval', 'TPSgazi_interval', 'Brake_interval', 'Suspension_interval'])
        tps_group = self.create_group("TPS", ['TPS5_min', 'TPS5_max', 'TPS12_min', 'TPS12_max'])
        brake_group = self.create_group("Brake Travel", ['BrakeTravel_min', 'BrakeTravel_max'])
        suspension_group = self.create_group("Suspension", ['STrFR_min', 'STrFR_max', 'STrFL_min', 'STrFL_max', 'STrFR_calibration_max', 'STrFL_calibration_max'])

        layout.addWidget(intervals_group)
        layout.addWidget(tps_group)
        layout.addWidget(brake_group)
        layout.addWidget(suspension_group)

        # Buttons for operations
        button_layout = QHBoxLayout()
        self.read_button = QPushButton('Load from EEPROM')
        self.read_button.clicked.connect(self.read_config)
        button_layout.addWidget(self.read_button)

        self.write_button = QPushButton('Save to EEPROM')
        self.write_button.clicked.connect(self.write_config)
        button_layout.addWidget(self.write_button)

        self.load_file_button = QPushButton('Load from File')
        self.load_file_button.clicked.connect(self.load_from_file)
        button_layout.addWidget(self.load_file_button)

        self.save_file_button = QPushButton('Save to File')
        self.save_file_button.clicked.connect(self.save_to_file)
        button_layout.addWidget(self.save_file_button)

        self.load_default_button = QPushButton('Load Default')
        self.load_default_button.clicked.connect(self.load_default_config)
        button_layout.addWidget(self.load_default_button)

        layout.addLayout(button_layout)

        self.setLayout(layout)

    def load_default_config(self):
        try:
            print("Sending LOAD_DEFAULT command...")
            self.serial_port.write(b'LOAD_DEFAULT\n')
            self.serial_port.flush()
            time.sleep(0.1)

            # Read all available data
            data = self.serial_port.read_all()
            print(f"Received data: {data}")

            # Expected format: 16 integers (4 unsigned, 12 signed)
            expected_format = '<IIIIiiiiiiiiiiii'
            expected_size = struct.calcsize(expected_format)

            if len(data) >= expected_size:
                unpacked_data = struct.unpack(expected_format, data[:expected_size])
                print(f"Unpacked data: {unpacked_data}")

                

                # Check for OK response
                response = self.serial_port.readline().strip()
                print(f"Final response: {response}")
                if response == b'':
                    QMessageBox.information(self, "Success", "Default configuration loaded successfully.")
                    self.read_config()
                else:
                    QMessageBox.warning(self, "Warning", f"Unexpected response from Teensy: {response}")
            else:
                QMessageBox.warning(self, "Warning",
                                    f"Received incomplete data. Expected {expected_size} bytes, but got {len(data)}.")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load default configuration: {str(e)}")
            print(f"Exception details: {e}")

    def create_group(self, title, params):
        group = QGroupBox(title)
        group_layout = QVBoxLayout()
        for param in params:
            hlayout = QHBoxLayout()
            label = QLabel(param + ":")
            line_edit = QLineEdit()
            hlayout.addWidget(label)
            hlayout.addWidget(line_edit)
            group_layout.addLayout(hlayout)
            self.params[param] = line_edit
        group.setLayout(group_layout)
        return group

    def read_config(self):
        try:
            # Clear input buffer and add a small delay
            self.serial_port.reset_input_buffer()
            time.sleep(0.1)

            print("Sending READ_CONFIG command...")
            self.serial_port.write(b'READ_CONFIG\n')
            self.serial_port.flush()
            time.sleep(0.1)

            # Read expected amount of data
            expected_format = '<IIIIiiiiiiiiiiii'
            expected_size = struct.calcsize(expected_format)
            data = b''
            start_time = time.time()
            while len(data) < expected_size and time.time() - start_time < 2:  # 2-second timeout
                data += self.serial_port.read(expected_size - len(data))

            print(f"Received data: {data}")
            print(f"Received data length: {len(data)} bytes")

            if len(data) == expected_size:
                unpacked_data = struct.unpack(expected_format, data)
                print(f"Unpacked data: {unpacked_data}")

                # Set the values in the GUI
                for i, key in enumerate(self.params):
                    if i < len(unpacked_data):
                        self.params[key].setText(str(unpacked_data[i]))

                # Clear any remaining data in the buffer
                self.serial_port.reset_input_buffer()

                QMessageBox.information(self, "Success", "Configuration loaded successfully.")
            else:
                QMessageBox.warning(self, "Warning",
                                    f"Received incomplete data. Expected {expected_size} bytes, but got {len(data)}.")

        except struct.error as e:
            QMessageBox.critical(self, "Error", f"Failed to unpack data: {str(e)}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An error occurred: {str(e)}")
            print(f"Exception details: {e}")

    def write_config(self):
        try:
            config_values = []
            for key in self.params:
                try:
                    value = int(self.params[key].text())
                    config_values.append(value)
                except ValueError:
                    QMessageBox.warning(self, "Warning", f"Invalid value for {key}. Using 0 instead.")
                    config_values.append(0)

            packed_data = struct.pack('<IIIIiiiiiiiiiiii', *config_values)

            print("Config values:", config_values)
            print("Packed data:", packed_data)
            print(f"Packed data length: {len(packed_data)} bytes")

            self.serial_port.reset_input_buffer()
            self.serial_port.reset_output_buffer()

            print("Sending WRITE_CONFIG command...")
            self.serial_port.write(b'WRITE_CONFIG\n')
            self.serial_port.flush()

            ready_response = self.serial_port.readline().strip()
            print(f"Received response: {ready_response}")

            if ready_response == b'READY':
                print("Sending packed data in chunks...")
                chunk_size = 16
                for i in range(0, len(packed_data), chunk_size):
                    chunk = packed_data[i:i+chunk_size]
                    self.serial_port.write(chunk)
                    self.serial_port.flush()
                    print(f"Sent chunk: {chunk}")
                    time.sleep(0.1)  # Small delay between chunks

                timeout = time.time() + 20  # 20 second timeout
                while time.time() < timeout:
                    if self.serial_port.in_waiting:
                        response = self.serial_port.readline().strip()
                        print(f"Received response: {response}")
                        if response == b'OK':
                            QMessageBox.information(self, "Success", "Configuration written successfully.")
                            return
                        elif response.startswith(b'ERROR') or response.startswith(b'TIMEOUT'):
                            QMessageBox.critical(self, "Error", f"Failed to write configuration: {response.decode('utf-8')}")
                            return
                    time.sleep(0.1)

                QMessageBox.critical(self, "Error", "No response received from Teensy.")
            else:
                QMessageBox.critical(self, "Error", f"Unexpected response: {ready_response.decode('utf-8', 'ignore')}")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"An error occurred while writing the configuration: {str(e)}")

    def load_from_file(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Open Configuration File", "", "JSON Files (*.json)")
        if file_name:
            try:
                with open(file_name, 'r') as file:
                    config_data = json.load(file)
                for key, value in config_data.items():
                    if key in self.params:
                        self.params[key].setText(str(value))
                QMessageBox.information(self, "Success", "Configuration loaded from file successfully.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to load configuration: {str(e)}")

    def save_to_file(self):
        file_name, _ = QFileDialog.getSaveFileName(self, "Save Configuration File", "", "JSON Files (*.json)")
        if file_name:
            try:
                config_data = {key: int(self.params[key].text()) for key in self.params}
                with open(file_name, 'w') as file:
                    json.dump(config_data, file, indent=4)
                QMessageBox.information(self, "Success", "Configuration saved to file successfully.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save configuration: {str(e)}")

def find_teensy_port():
    teensy_port = None
    for port in list_ports.comports():
        try:
            s = serial.Serial(port.device)
            s.close()
            # Try to open the port as a Teensy
            with serial.Serial(port.device, 115200, timeout=1) as ser:
                time.sleep(2)  # Give the Teensy time to reset
                ser.write(b'READ_CONFIG\n')
                ser.flush()
                time.sleep(0.1)
                response = ser.read(64)  # Assuming at least 64 bytes for a valid response
                if len(response) == 64:  # If we get a 64-byte response, it's likely our Teensy
                    teensy_port = port.device
                    break
        except (OSError, serial.SerialException):
            pass
    return teensy_port

def main():
    teensy_port = find_teensy_port()
    if not teensy_port:
        print("Teensy device not found. Please check the connection.")
        return

    serial_port = None
    try:
        serial_port = serial.Serial(teensy_port, 115200, timeout=1)
        time.sleep(2)  # Give the connection a second to settle

        app = QApplication(sys.argv)
        gui = TeensyConfigGUI(serial_port)
        gui.show()
        sys.exit(app.exec())

    except Exception as e:
        print(f"Failed to connect to the Teensy: {e}")
    finally:
        if serial_port:
            serial_port.close()


if __name__ == '__main__':
    main()
