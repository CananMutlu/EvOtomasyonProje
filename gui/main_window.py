"""
Main Window for Home Automation System
Modern CustomTkinter GUI for controlling air conditioner and curtain systems
"""

import customtkinter as ctk
try:
    from customtkinter import CTkMessagebox
except ImportError:
    # Fallback for older customtkinter versions
    try:
        from customtkinter.messagebox import CTkMessagebox
    except ImportError:
        # Use tkinter messagebox as last resort
        import tkinter.messagebox as tkmsg
        class CTkMessagebox:
            def __init__(self, title="", message="", icon="info"):
                if icon == "warning":
                    tkmsg.showwarning(title, message)
                elif icon == "error" or icon == "cancel":
                    tkmsg.showerror(title, message)
                elif icon == "check":
                    tkmsg.showinfo(title, message)
                else:
                    tkmsg.showinfo(title, message)

from api.air_conditioner import AirConditionerSystemConnection
from api.curtain_control import CurtainControlSystemConnection


class SmartHomeApp(ctk.CTk):
    """
    Main application window for the Home Automation System.
    Provides interface for connecting to and controlling two PIC16F877A boards.
    """
    
    def __init__(self):
        """Initialize the application window."""
        super().__init__()
        
        # Configure window
        self.title("Home Automation System")
        self.geometry("900x700")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Connection objects
        self.ac_connection = None
        self.curtain_connection = None
        self.is_connected = False
        self.update_job = None
        
        # Create UI
        self._create_sidebar()
        self._create_main_area()
        
        # Start update loop if connected
        self._schedule_update()
    
    def _create_sidebar(self):
        """Create the sidebar with connection controls."""
        # Sidebar frame
        sidebar = ctk.CTkFrame(self, width=250)
        sidebar.pack(side="left", fill="y", padx=10, pady=10)
        sidebar.pack_propagate(False)
        
        # Title
        title_label = ctk.CTkLabel(
            sidebar,
            text="Connection Settings",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(pady=(20, 30))
        
        # COM Port Board 1
        com1_label = ctk.CTkLabel(sidebar, text="COM Port Board 1:")
        com1_label.pack(pady=(10, 5))
        
        self.com1_entry = ctk.CTkEntry(sidebar, placeholder_text="COM3")
        self.com1_entry.pack(pady=5, padx=20, fill="x")
        
        # COM Port Board 2
        com2_label = ctk.CTkLabel(sidebar, text="COM Port Board 2:")
        com2_label.pack(pady=(20, 5))
        
        self.com2_entry = ctk.CTkEntry(sidebar, placeholder_text="COM4")
        self.com2_entry.pack(pady=5, padx=20, fill="x")
        
        # Baudrate
        baud_label = ctk.CTkLabel(sidebar, text="Baudrate:")
        baud_label.pack(pady=(20, 5))
        
        self.baud_entry = ctk.CTkEntry(sidebar, placeholder_text="9600")
        self.baud_entry.insert(0, "9600")
        self.baud_entry.pack(pady=5, padx=20, fill="x")
        
        # Connect button
        self.connect_button = ctk.CTkButton(
            sidebar,
            text="CONNECT",
            command=self._handle_connect,
            font=ctk.CTkFont(size=16, weight="bold"),
            height=40
        )
        self.connect_button.pack(pady=30, padx=20, fill="x")
        
        # Status label
        self.status_label = ctk.CTkLabel(
            sidebar,
            text="Disconnected",
            text_color="red",
            font=ctk.CTkFont(size=14)
        )
        self.status_label.pack(pady=10)
    
    def _create_main_area(self):
        """Create the main area with tabs for each system."""
        # Main frame
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)
        
        # Tabview
        self.tabview = ctk.CTkTabview(main_frame)
        self.tabview.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Tab 1: Air Conditioner
        self.ac_tab = self.tabview.add("Air Conditioner")
        self._create_ac_tab()
        
        # Tab 2: Curtain Control
        self.curtain_tab = self.tabview.add("Curtain Control")
        self._create_curtain_tab()
    
    def _create_ac_tab(self):
        """Create the Air Conditioner control tab."""
        # Title
        title = ctk.CTkLabel(
            self.ac_tab,
            text="Air Conditioner System",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.pack(pady=20)
        
        # Data display frame
        data_frame = ctk.CTkFrame(self.ac_tab)
        data_frame.pack(pady=20, padx=20, fill="x")
        
        # Ambient Temperature
        ambient_label = ctk.CTkLabel(
            data_frame,
            text="Ambient Temperature:",
            font=ctk.CTkFont(size=16)
        )
        ambient_label.grid(row=0, column=0, padx=20, pady=15, sticky="w")
        
        self.ambient_temp_label = ctk.CTkLabel(
            data_frame,
            text="-- °C",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="cyan"
        )
        self.ambient_temp_label.grid(row=0, column=1, padx=20, pady=15, sticky="e")
        
        # Desired Temperature
        desired_label = ctk.CTkLabel(
            data_frame,
            text="Desired Temperature:",
            font=ctk.CTkFont(size=16)
        )
        desired_label.grid(row=1, column=0, padx=20, pady=15, sticky="w")
        
        self.desired_temp_label = ctk.CTkLabel(
            data_frame,
            text="-- °C",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="cyan"
        )
        self.desired_temp_label.grid(row=1, column=1, padx=20, pady=15, sticky="e")
        
        # Fan Speed
        fan_label = ctk.CTkLabel(
            data_frame,
            text="Fan Speed:",
            font=ctk.CTkFont(size=16)
        )
        fan_label.grid(row=2, column=0, padx=20, pady=15, sticky="w")
        
        self.fan_speed_label = ctk.CTkLabel(
            data_frame,
            text="-- RPS",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="cyan"
        )
        self.fan_speed_label.grid(row=2, column=1, padx=20, pady=15, sticky="e")
        
        # Control frame
        control_frame = ctk.CTkFrame(self.ac_tab)
        control_frame.pack(pady=30, padx=20, fill="x")
        
        # Temperature slider
        slider_label = ctk.CTkLabel(
            control_frame,
            text="Set Desired Temperature:",
            font=ctk.CTkFont(size=16)
        )
        slider_label.pack(pady=(20, 10))
        
        self.temp_slider = ctk.CTkSlider(
            control_frame,
            from_=16,
            to=30,
            number_of_steps=140,
            command=self._on_temp_slider_change
        )
        self.temp_slider.set(22)
        self.temp_slider.pack(pady=10, padx=40, fill="x")
        
        self.temp_value_label = ctk.CTkLabel(
            control_frame,
            text="22.0 °C",
            font=ctk.CTkFont(size=14)
        )
        self.temp_value_label.pack(pady=5)
        
        # Set button
        self.set_temp_button = ctk.CTkButton(
            control_frame,
            text="Set Temperature",
            command=self._set_temperature,
            font=ctk.CTkFont(size=16),
            height=40
        )
        self.set_temp_button.pack(pady=20, padx=40, fill="x")
    
    def _create_curtain_tab(self):
        """Create the Curtain Control tab."""
        # Title
        title = ctk.CTkLabel(
            self.curtain_tab,
            text="Curtain Control System",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.pack(pady=20)
        
        # Data display frame
        data_frame = ctk.CTkFrame(self.curtain_tab)
        data_frame.pack(pady=20, padx=20, fill="x")
        
        # Outdoor Temperature
        outdoor_temp_label = ctk.CTkLabel(
            data_frame,
            text="Outdoor Temperature:",
            font=ctk.CTkFont(size=16)
        )
        outdoor_temp_label.grid(row=0, column=0, padx=20, pady=15, sticky="w")
        
        self.outdoor_temp_label = ctk.CTkLabel(
            data_frame,
            text="-- °C",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="cyan"
        )
        self.outdoor_temp_label.grid(row=0, column=1, padx=20, pady=15, sticky="e")
        
        # Outdoor Pressure
        pressure_label = ctk.CTkLabel(
            data_frame,
            text="Outdoor Pressure:",
            font=ctk.CTkFont(size=16)
        )
        pressure_label.grid(row=1, column=0, padx=20, pady=15, sticky="w")
        
        self.pressure_label = ctk.CTkLabel(
            data_frame,
            text="-- hPa",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="cyan"
        )
        self.pressure_label.grid(row=1, column=1, padx=20, pady=15, sticky="e")
        
        # Light Intensity
        light_label = ctk.CTkLabel(
            data_frame,
            text="Light Intensity:",
            font=ctk.CTkFont(size=16)
        )
        light_label.grid(row=2, column=0, padx=20, pady=15, sticky="w")
        
        self.light_label = ctk.CTkLabel(
            data_frame,
            text="-- lux",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="cyan"
        )
        self.light_label.grid(row=2, column=1, padx=20, pady=15, sticky="e")
        
        # Curtain Status
        curtain_status_label = ctk.CTkLabel(
            data_frame,
            text="Curtain Status:",
            font=ctk.CTkFont(size=16)
        )
        curtain_status_label.grid(row=3, column=0, padx=20, pady=15, sticky="w")
        
        self.curtain_status_label = ctk.CTkLabel(
            data_frame,
            text="-- %",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="cyan"
        )
        self.curtain_status_label.grid(row=3, column=1, padx=20, pady=15, sticky="e")
        
        # Control frame
        control_frame = ctk.CTkFrame(self.curtain_tab)
        control_frame.pack(pady=30, padx=20, fill="x")
        
        # Curtain slider
        slider_label = ctk.CTkLabel(
            control_frame,
            text="Set Curtain Position:",
            font=ctk.CTkFont(size=16)
        )
        slider_label.pack(pady=(20, 10))
        
        self.curtain_slider = ctk.CTkSlider(
            control_frame,
            from_=0,
            to=100,
            number_of_steps=100,
            command=self._on_curtain_slider_change
        )
        self.curtain_slider.set(50)
        self.curtain_slider.pack(pady=10, padx=40, fill="x")
        
        self.curtain_value_label = ctk.CTkLabel(
            control_frame,
            text="50.0 %",
            font=ctk.CTkFont(size=14)
        )
        self.curtain_value_label.pack(pady=5)
        
        # Set button
        self.set_curtain_button = ctk.CTkButton(
            control_frame,
            text="Set Curtain",
            command=self._set_curtain,
            font=ctk.CTkFont(size=16),
            height=40
        )
        self.set_curtain_button.pack(pady=20, padx=40, fill="x")
    
    def _handle_connect(self):
        """Handle connect/disconnect button click."""
        if self.is_connected:
            self._disconnect()
        else:
            self._connect()
    
    def _connect(self):
        """Establish connections to both boards."""
        com1 = self.com1_entry.get().strip()
        com2 = self.com2_entry.get().strip()
        baud_str = self.baud_entry.get().strip()
        
        if not com1 or not com2:
            CTkMessagebox(
                title="Error",
                message="Please enter COM ports for both boards.",
                icon="warning"
            )
            return
        
        try:
            baud_rate = int(baud_str) if baud_str else 9600
        except ValueError:
            CTkMessagebox(
                title="Error",
                message="Invalid baudrate. Using default 9600.",
                icon="warning"
            )
            baud_rate = 9600
        
        # Create and open connections
        self.ac_connection = AirConditionerSystemConnection(com1, baud_rate)
        self.curtain_connection = CurtainControlSystemConnection(com2, baud_rate)
        
        ac_success = self.ac_connection.open()
        curtain_success = self.curtain_connection.open()
        
        if ac_success and curtain_success:
            self.is_connected = True
            self.connect_button.configure(text="DISCONNECT")
            self.status_label.configure(text="Connected", text_color="green")
            CTkMessagebox(
                title="Success",
                message="Successfully connected to both boards!",
                icon="check"
            )
        else:
            # Close any partial connections
            if ac_success:
                self.ac_connection.close()
            if curtain_success:
                self.curtain_connection.close()
            
            error_msg = "Failed to connect to: "
            if not ac_success:
                error_msg += f"Board 1 ({com1}) "
            if not curtain_success:
                error_msg += f"Board 2 ({com2})"
            
            CTkMessagebox(
                title="Connection Error",
                message=error_msg,
                icon="cancel"
            )
    
    def _disconnect(self):
        """Close connections to both boards."""
        if self.ac_connection:
            self.ac_connection.close()
            self.ac_connection = None
        
        if self.curtain_connection:
            self.curtain_connection.close()
            self.curtain_connection = None
        
        self.is_connected = False
        self.connect_button.configure(text="CONNECT")
        self.status_label.configure(text="Disconnected", text_color="red")
        
        # Clear displayed values
        self._clear_display()
    
    def _clear_display(self):
        """Clear all displayed values."""
        self.ambient_temp_label.configure(text="-- °C")
        self.desired_temp_label.configure(text="-- °C")
        self.fan_speed_label.configure(text="-- RPS")
        
        self.outdoor_temp_label.configure(text="-- °C")
        self.pressure_label.configure(text="-- hPa")
        self.light_label.configure(text="-- lux")
        self.curtain_status_label.configure(text="-- %")
    
    def _update_data(self):
        """Update data from both connections and refresh UI."""
        if not self.is_connected:
            return
        
        # Update Air Conditioner data
        if self.ac_connection:
            try:
                self.ac_connection.update()
                self.ambient_temp_label.configure(
                    text=f"{self.ac_connection.ambient_temp:.2f} °C"
                )
                self.desired_temp_label.configure(
                    text=f"{self.ac_connection.desired_temp:.2f} °C"
                )
                self.fan_speed_label.configure(
                    text=f"{self.ac_connection.fan_speed} RPS"
                )
            except Exception as e:
                print(f"Error updating AC data: {e}")
        
        # Update Curtain Control data
        if self.curtain_connection:
            try:
                self.curtain_connection.update()
                self.outdoor_temp_label.configure(
                    text=f"{self.curtain_connection.outdoor_temp:.2f} °C"
                )
                self.pressure_label.configure(
                    text=f"{self.curtain_connection.outdoor_pressure:.2f} hPa"
                )
                self.light_label.configure(
                    text=f"{self.curtain_connection.light_intensity:.2f} lux"
                )
                self.curtain_status_label.configure(
                    text=f"{self.curtain_connection.curtain_status:.2f} %"
                )
            except Exception as e:
                print(f"Error updating curtain data: {e}")
        
        # Schedule next update
        self._schedule_update()
    
    def _schedule_update(self):
        """Schedule the next data update (every 1 second)."""
        if self.update_job:
            self.after_cancel(self.update_job)
        
        if self.is_connected:
            self.update_job = self.after(1000, self._update_data)
    
    def _on_temp_slider_change(self, value):
        """Handle temperature slider change."""
        self.temp_value_label.configure(text=f"{value:.1f} °C")
    
    def _on_curtain_slider_change(self, value):
        """Handle curtain slider change."""
        self.curtain_value_label.configure(text=f"{value:.1f} %")
    
    def _set_temperature(self):
        """Set the desired temperature."""
        if not self.is_connected or not self.ac_connection:
            CTkMessagebox(
                title="Error",
                message="Not connected to Air Conditioner board.",
                icon="warning"
            )
            return
        
        temp_value = self.temp_slider.get()
        success = self.ac_connection.set_desired_temperature(temp_value)
        
        if success:
            CTkMessagebox(
                title="Success",
                message=f"Temperature set to {temp_value:.1f} °C",
                icon="check"
            )
        else:
            CTkMessagebox(
                title="Error",
                message="Failed to set temperature. Check connection.",
                icon="cancel"
            )
    
    def _set_curtain(self):
        """Set the curtain position."""
        if not self.is_connected or not self.curtain_connection:
            CTkMessagebox(
                title="Error",
                message="Not connected to Curtain Control board.",
                icon="warning"
            )
            return
        
        curtain_value = self.curtain_slider.get()
        success = self.curtain_connection.set_curtain_status(curtain_value)
        
        if success:
            CTkMessagebox(
                title="Success",
                message=f"Curtain set to {curtain_value:.1f}%",
                icon="check"
            )
        else:
            CTkMessagebox(
                title="Error",
                message="Failed to set curtain. Check connection.",
                icon="cancel"
            )
    
    def on_closing(self):
        """Handle window closing."""
        self._disconnect()
        self.destroy()

