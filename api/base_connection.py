"""
Base Connection Class for Home Automation System
Abstract base class for UART communication with PIC16F877A microcontrollers
"""

from abc import ABC, abstractmethod
import serial
from serial import SerialException


class HomeAutomationSystemConnection(ABC):
    """
    Abstract base class for UART communication with home automation boards.
    Provides common connection management functionality.
    """
    
    def __init__(self, com_port: str, baud_rate: int = 9600):
        """
        Initialize the connection.
        
        Args:
            com_port: Serial port name (e.g., 'COM3', '/dev/ttyUSB0')
            baud_rate: Baud rate for serial communication (default: 9600)
        """
        self.com_port = com_port
        self.baud_rate = baud_rate
        self.serial_connection = None
        self.is_connected = False
    
    def open(self) -> bool:
        """
        Open the serial connection.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            if self.serial_connection is not None and self.serial_connection.is_open:
                self.close()
            
            self.serial_connection = serial.Serial(
                port=self.com_port,
                baudrate=self.baud_rate,
                timeout=1.0,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE
            )
            self.is_connected = True
            return True
        except SerialException as e:
            print(f"Serial connection error: {e}")
            self.is_connected = False
            return False
        except Exception as e:
            print(f"Unexpected error opening connection: {e}")
            self.is_connected = False
            return False
    
    def close(self) -> None:
        """Close the serial connection."""
        try:
            if self.serial_connection is not None and self.serial_connection.is_open:
                self.serial_connection.close()
            self.is_connected = False
        except Exception as e:
            print(f"Error closing connection: {e}")
        finally:
            self.serial_connection = None
    
    def _send_byte(self, byte_value: int) -> bool:
        """
        Send a single byte to the microcontroller.
        
        Args:
            byte_value: Byte value to send (0-255)
            
        Returns:
            True if successful, False otherwise
        """
        if not self.is_connected or self.serial_connection is None:
            return False
        
        try:
            self.serial_connection.write(bytes([byte_value]))
            return True
        except SerialException as e:
            print(f"Error sending byte: {e}")
            self.is_connected = False
            return False
        except Exception as e:
            print(f"Unexpected error sending byte: {e}")
            return False
    
    def _receive_byte(self) -> int:
        """
        Receive a single byte from the microcontroller.
        
        Returns:
            Received byte value (0-255), or -1 if error
        """
        if not self.is_connected or self.serial_connection is None:
            return -1
        
        try:
            if self.serial_connection.in_waiting > 0:
                data = self.serial_connection.read(1)
                if len(data) == 1:
                    return data[0]
            return -1
        except SerialException as e:
            print(f"Error receiving byte: {e}")
            self.is_connected = False
            return -1
        except Exception as e:
            print(f"Unexpected error receiving byte: {e}")
            return -1
    
    @abstractmethod
    def update(self) -> bool:
        """
        Update data from the microcontroller.
        Must be implemented by subclasses.
        
        Returns:
            True if update successful, False otherwise
        """
        pass

