"""
Curtain Control System Connection
Handles UART communication with Board #2 (Curtain Control)
"""

from .base_connection import HomeAutomationSystemConnection
import time


class CurtainControlSystemConnection(HomeAutomationSystemConnection):
    """
    Connection class for Curtain Control System (Board #2).
    Manages curtain status, outdoor temperature, pressure, and light intensity.
    """
    
    def __init__(self, com_port: str, baud_rate: int = 9600):
        """
        Initialize the Curtain Control connection.
        
        Args:
            com_port: Serial port name
            baud_rate: Baud rate (default: 9600)
        """
        super().__init__(com_port, baud_rate)
        self.curtain_status = 0.0  # Percentage (0-100)
        self.outdoor_temp = 0.0
        self.outdoor_pressure = 0.0
        self.light_intensity = 0.0
    
    def _get_fractional_part(self, value: float) -> int:
        """
        Extract fractional part of a float as integer (0-99).
        
        Args:
            value: Float value
            
        Returns:
            Fractional part as integer (0-99)
        """
        return int(abs(value) % 1 * 100) % 100
    
    def _get_integral_part(self, value: float) -> int:
        """
        Extract integral part of a float as integer.
        
        Args:
            value: Float value
            
        Returns:
            Integral part as integer
        """
        return int(abs(value))
    
    def _combine_integral_fractional(self, integral: int, fractional: int) -> float:
        """
        Combine integral and fractional parts into a float.
        
        Args:
            integral: Integral part
            fractional: Fractional part (0-99)
            
        Returns:
            Combined float value
        """
        return float(integral) + float(fractional) / 100.0
    
    def _get_value(self, command: int) -> int:
        """
        Send GET request and receive response.
        
        Args:
            command: Command byte (0x01-0x08)
            
        Returns:
            Received byte value, or -1 if error
        """
        if not self._send_byte(command):
            return -1
        
        # Small delay to allow microcontroller to respond
        time.sleep(0.05)
        
        return self._receive_byte()
    
    def update(self) -> bool:
        """
        Update all data from the microcontroller.
        Polls curtain status, outdoor temp, pressure, and light intensity.
        
        Returns:
            True if update successful, False otherwise
        """
        if not self.is_connected:
            return False
        
        try:
            # Get Curtain Status (Fractional and Integral)
            curtain_frac = self._get_value(0x01)
            curtain_int = self._get_value(0x02)
            
            if curtain_frac >= 0 and curtain_int >= 0:
                self.curtain_status = self._combine_integral_fractional(
                    curtain_int, curtain_frac
                )
            
            # Get Outdoor Temperature (Fractional and Integral)
            outdoor_temp_frac = self._get_value(0x03)
            outdoor_temp_int = self._get_value(0x04)
            
            if outdoor_temp_frac >= 0 and outdoor_temp_int >= 0:
                self.outdoor_temp = self._combine_integral_fractional(
                    outdoor_temp_int, outdoor_temp_frac
                )
            
            # Get Outdoor Pressure (Fractional and Integral)
            pressure_frac = self._get_value(0x05)
            pressure_int = self._get_value(0x06)
            
            if pressure_frac >= 0 and pressure_int >= 0:
                self.outdoor_pressure = self._combine_integral_fractional(
                    pressure_int, pressure_frac
                )
            
            # Get Light Intensity (Fractional and Integral)
            light_frac = self._get_value(0x07)
            light_int = self._get_value(0x08)
            
            if light_frac >= 0 and light_int >= 0:
                self.light_intensity = self._combine_integral_fractional(
                    light_int, light_frac
                )
            
            return True
        except Exception as e:
            print(f"Error updating curtain control data: {e}")
            return False
    
    def set_curtain_status(self, percentage: float) -> bool:
        """
        Set the curtain status percentage (0-100%).
        
        Protocol:
        - Split percentage into integral and fractional parts
        - Send integral: Byte format 11xxxxxx (top 2 bits '11', rest is value)
        - Send fractional: Byte format 10xxxxxx (top 2 bits '10', rest is value)
        
        Args:
            percentage: Curtain status percentage (0-100)
            
        Returns:
            True if successful, False otherwise
        """
        if not self.is_connected:
            return False
        
        try:
            # Clamp percentage to valid range
            percentage = max(0.0, min(100.0, percentage))
            
            # Extract integral and fractional parts
            integral = self._get_integral_part(percentage)
            fractional = self._get_fractional_part(percentage)
            
            # Ensure values fit in 6 bits (0-63)
            integral = min(integral, 63)
            fractional = min(fractional, 63)
            
            # Create bytes with top 2 bits set:
            # Integral: 11xxxxxx (0xC0 = 11000000)
            # Fractional: 10xxxxxx (0x80 = 10000000)
            integral_byte = 0xC0 | integral  # 11xxxxxx
            fractional_byte = 0x80 | fractional  # 10xxxxxx
            
            # Send both bytes
            if not self._send_byte(integral_byte):
                return False
            
            time.sleep(0.05)
            
            if not self._send_byte(fractional_byte):
                return False
            
            return True
        except Exception as e:
            print(f"Error setting curtain status: {e}")
            return False

