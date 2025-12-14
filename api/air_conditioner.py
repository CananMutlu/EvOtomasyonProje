"""
Air Conditioner System Connection
Handles UART communication with Board #1 (Air Conditioner Control)
"""

from .base_connection import HomeAutomationSystemConnection
import time


class AirConditionerSystemConnection(HomeAutomationSystemConnection):
    """
    Connection class for Air Conditioner System (Board #1).
    Manages desired temperature, ambient temperature, and fan speed.
    """
    
    def __init__(self, com_port: str, baud_rate: int = 9600):
        """
        Initialize the Air Conditioner connection.
        
        Args:
            com_port: Serial port name
            baud_rate: Baud rate (default: 9600)
        """
        super().__init__(com_port, baud_rate)
        self.desired_temp = 0.0
        self.ambient_temp = 0.0
        self.fan_speed = 0
    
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
            command: Command byte (0x01-0x05)
            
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
        Polls desired temp, ambient temp, and fan speed.
        
        Returns:
            True if update successful, False otherwise
        """
        if not self.is_connected:
            return False
        
        try:
            # Get Desired Temperature (Fractional and Integral)
            desired_temp_frac = self._get_value(0x01)
            desired_temp_int = self._get_value(0x02)
            
            if desired_temp_frac >= 0 and desired_temp_int >= 0:
                self.desired_temp = self._combine_integral_fractional(
                    desired_temp_int, desired_temp_frac
                )
            
            # Get Ambient Temperature (Fractional and Integral)
            ambient_temp_frac = self._get_value(0x03)
            ambient_temp_int = self._get_value(0x04)
            
            if ambient_temp_frac >= 0 and ambient_temp_int >= 0:
                self.ambient_temp = self._combine_integral_fractional(
                    ambient_temp_int, ambient_temp_frac
                )
            
            # Get Fan Speed (RPS)
            fan_speed = self._get_value(0x05)
            if fan_speed >= 0:
                self.fan_speed = fan_speed
            
            return True
        except Exception as e:
            print(f"Error updating air conditioner data: {e}")
            return False
    
    def set_desired_temperature(self, temperature: float) -> bool:
        """
        Set the desired temperature.
        
        Protocol:
        - Split temperature into integral and fractional parts
        - Send integral: Byte format 11xxxxxx (top 2 bits '11', rest is value)
        - Send fractional: Byte format 10xxxxxx (top 2 bits '10', rest is value)
        
        Args:
            temperature: Desired temperature value
            
        Returns:
            True if successful, False otherwise
        """
        if not self.is_connected:
            return False
        
        try:
            # Extract integral and fractional parts
            integral = self._get_integral_part(temperature)
            fractional = self._get_fractional_part(temperature)
            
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
            print(f"Error setting desired temperature: {e}")
            return False

