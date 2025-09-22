#!/usr/bin/env python3
"""
UTG932E Controller - Windows Tkinter Interface
===============================================

Interfaz gráfica para control del UTG932E en Windows
Reemplaza la funcionalidad del LCD 20x4 con GUI moderna

Requiere:
- Python 3.x
- PyVISA
- Software oficial UNI-T instalado
- UTG932E en modo remoto (activado por software UNI-T)
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import time
from datetime import datetime
import pyvisa
import sys

class UTG932E_GUI:
    def __init__(self, root):
        self.root = root
        self.root.title("UTG932E Wave Generator Controller")
        self.root.geometry("800x600")
        
        # Variables de estado
        self.resource = None
        self.connected = False
        self.monitoring = False
        self.monitor_thread = None
        
        # Variables de configuración
        self.frequency = tk.StringVar(value="1000")
        self.amplitude = tk.StringVar(value="3.3")
        self.waveform = tk.StringVar(value="SIN")
        self.output_enabled = tk.BooleanVar(value=False)
        self.channel = tk.StringVar(value="1")
        
        # Crear interfaz
        self.create_interface()
        
        # Intentar conexión automática
        self.auto_connect()
    
    def create_interface(self):
        """Crear interfaz gráfica completa"""
        
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # === SECCIÓN CONEXIÓN ===
        conn_frame = ttk.LabelFrame(main_frame, text="🔌 Conexión", padding="5")
        conn_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.status_label = ttk.Label(conn_frame, text="❌ Desconectado", foreground="red")
        self.status_label.grid(row=0, column=0, padx=(0, 10))
        
        ttk.Button(conn_frame, text="Conectar", command=self.connect_device).grid(row=0, column=1, padx=5)
        ttk.Button(conn_frame, text="Desconectar", command=self.disconnect_device).grid(row=0, column=2, padx=5)
        
        # === SECCIÓN CONTROL PRINCIPAL ===
        control_frame = ttk.LabelFrame(main_frame, text="🎛️ Control Principal", padding="10")
        control_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N), padx=(0, 10))
        
        # Canal
        ttk.Label(control_frame, text="Canal:").grid(row=0, column=0, sticky=tk.W, pady=2)
        channel_combo = ttk.Combobox(control_frame, textvariable=self.channel, values=["1", "2"], width=5, state="readonly")
        channel_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=2)
        
        # Forma de onda
        ttk.Label(control_frame, text="Forma de Onda:").grid(row=1, column=0, sticky=tk.W, pady=2)
        wave_combo = ttk.Combobox(control_frame, textvariable=self.waveform, 
                                 values=["SIN", "SQU", "TRI", "RAMP", "PULS", "NOIS", "DC"], 
                                 width=10, state="readonly")
        wave_combo.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=2)
        wave_combo.bind('<<ComboboxSelected>>', self.on_waveform_change)
        
        # Frecuencia
        ttk.Label(control_frame, text="Frecuencia (Hz):").grid(row=2, column=0, sticky=tk.W, pady=2)
        freq_frame = ttk.Frame(control_frame)
        freq_frame.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=2)
        
        freq_entry = ttk.Entry(freq_frame, textvariable=self.frequency, width=15)
        freq_entry.grid(row=0, column=0, sticky=(tk.W, tk.E))
        freq_entry.bind('<Return>', self.on_frequency_change)
        
        ttk.Button(freq_frame, text="Aplicar", command=self.on_frequency_change, width=8).grid(row=0, column=1, padx=(5, 0))
        
        # Amplitud
        ttk.Label(control_frame, text="Amplitud (Vpp):").grid(row=3, column=0, sticky=tk.W, pady=2)
        amp_frame = ttk.Frame(control_frame)
        amp_frame.grid(row=3, column=1, sticky=(tk.W, tk.E), pady=2)
        
        amp_entry = ttk.Entry(amp_frame, textvariable=self.amplitude, width=15)
        amp_entry.grid(row=0, column=0, sticky=(tk.W, tk.E))
        amp_entry.bind('<Return>', self.on_amplitude_change)
        
        ttk.Button(amp_frame, text="Aplicar", command=self.on_amplitude_change, width=8).grid(row=0, column=1, padx=(5, 0))
        
        # Control de salida
        ttk.Separator(control_frame, orient='horizontal').grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        output_frame = ttk.Frame(control_frame)
        output_frame.grid(row=5, column=0, columnspan=2, pady=5)
        
        self.output_button = ttk.Button(output_frame, text="🔴 SALIDA OFF", command=self.toggle_output, width=20)
        self.output_button.grid(row=0, column=0, padx=5)
        
        # === SECCIÓN PRESETS ===
        preset_frame = ttk.LabelFrame(main_frame, text="⚡ Presets Rápidos", padding="10")
        preset_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N))
        
        # Presets de frecuencia
        ttk.Label(preset_frame, text="Frecuencias:").grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=2)
        
        freq_presets = [
            ("100 Hz", 100), ("1 kHz", 1000), ("10 kHz", 10000),
            ("100 kHz", 100000), ("1 MHz", 1000000), ("10 MHz", 10000000)
        ]
        
        for i, (text, freq) in enumerate(freq_presets):
            row = (i // 2) + 1
            col = i % 2
            ttk.Button(preset_frame, text=text, 
                      command=lambda f=freq: self.set_frequency_preset(f),
                      width=12).grid(row=row, column=col, padx=2, pady=1)
        
        # Presets de onda
        ttk.Separator(preset_frame, orient='horizontal').grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        ttk.Label(preset_frame, text="Ondas:").grid(row=5, column=0, columnspan=2, sticky=tk.W, pady=2)
        
        wave_presets = [
            ("🌊 Seno", "SIN"), ("⬜ Cuadrada", "SQU"), 
            ("🔺 Triángulo", "TRI"), ("📈 Rampa", "RAMP")
        ]
        
        for i, (text, wave) in enumerate(wave_presets):
            row = (i // 2) + 6
            col = i % 2
            ttk.Button(preset_frame, text=text,
                      command=lambda w=wave: self.set_waveform_preset(w),
                      width=12).grid(row=row, column=col, padx=2, pady=1)
        
        # === SECCIÓN ESTADO ===
        status_frame = ttk.LabelFrame(main_frame, text="📊 Estado Actual", padding="10")
        status_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # Display estilo LCD
        self.lcd_frame = tk.Frame(status_frame, bg='black', relief='sunken', bd=2)
        self.lcd_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        self.lcd_text = tk.Text(self.lcd_frame, height=4, width=50, 
                               bg='black', fg='lime', font=('Courier', 12, 'bold'),
                               state='disabled', wrap='none')
        self.lcd_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        # === SECCIÓN LOG ===
        log_frame = ttk.LabelFrame(main_frame, text="📝 Log de Actividad", padding="5")
        log_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=8, width=80)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # Configurar grid weights para responsive design
        control_frame.columnconfigure(1, weight=1)
        freq_frame.columnconfigure(0, weight=1)
        amp_frame.columnconfigure(0, weight=1)
        
        # Inicializar display LCD
        self.update_lcd_display()
        
        # Log inicial
        self.log_message("🚀 Aplicación iniciada")
    
    def log_message(self, message):
        """Agregar mensaje al log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        full_message = f"[{timestamp}] {message}\n"
        
        self.log_text.insert(tk.END, full_message)
        self.log_text.see(tk.END)
        
        # Limitar líneas del log
        lines = self.log_text.get("1.0", tk.END).split('\n')
        if len(lines) > 100:
            self.log_text.delete("1.0", "20.0")
    
    def update_lcd_display(self):
        """Actualizar display LCD simulado"""
        if not hasattr(self, 'lcd_text'):
            return
            
        freq_str = f"Freq: {self.frequency.get()} Hz"
        wave_str = f"Wave: {self.waveform.get()}"
        amp_str = f"Ampl: {self.amplitude.get()} Vpp"
        
        status = "ON " if self.output_enabled.get() else "OFF"
        conn_status = "CONN" if self.connected else "DISC"
        
        ch_str = f"Ch{self.channel.get()}: {status} | {conn_status}"
        time_str = datetime.now().strftime("%H:%M:%S")
        
        # Formatear como LCD 20x4
        line1 = f"{freq_str:<20}"[:20]
        line2 = f"{wave_str:<20}"[:20]
        line3 = f"{ch_str:<20}"[:20]
        line4 = f"{amp_str:<12} {time_str}"[:20]
        
        lcd_content = f"{line1}\n{line2}\n{line3}\n{line4}"
        
        self.lcd_text.config(state='normal')
        self.lcd_text.delete("1.0", tk.END)
        self.lcd_text.insert("1.0", lcd_content)
        self.lcd_text.config(state='disabled')
        
        # Programar próxima actualización
        if self.monitoring:
            self.root.after(2000, self.update_lcd_display)
    
    def auto_connect(self):
        """Intentar conexión automática al iniciar"""
        self.log_message("🔍 Buscando UTG932E...")
        threading.Thread(target=self.connect_device, daemon=True).start()
    
    def connect_device(self):
        """Conectar al UTG932E"""
        try:
            self.log_message("🔌 Intentando conectar...")
            
            # Crear resource manager
            rm = pyvisa.ResourceManager()
            resources = rm.list_resources()
            
            self.log_message(f"📡 Recursos encontrados: {len(resources)}")
            
            # Buscar UTG932E
            utg_resource = None
            for resource in resources:
                if 'USB' in resource and ('6656' in resource or 'UTG' in resource):
                    utg_resource = resource
                    break
            
            if not utg_resource:
                # Intentar recurso por defecto
                utg_resource = 'USB0::0x6656::0x0834::3290308637::INSTR'
            
            self.log_message(f"🎯 Conectando a: {utg_resource}")
            
            # Abrir conexión
            self.resource = rm.open_resource(utg_resource)
            self.resource.timeout = 5000
            self.resource.write_termination = '\n'
            self.resource.read_termination = '\n'
            
            # Test de comunicación
            try:
                idn = self.resource.query('*IDN?')
                self.log_message(f"✅ Conectado: {idn.strip()}")
            except:
                self.log_message("✅ Conectado (timeout en respuesta, normal)")
            
            # Configuración inicial
            self.resource.write('*CLS')
            self.resource.write('SYST:REM')  # Modo remoto
            
            self.connected = True
            self.monitoring = True
            
            # Actualizar UI
            self.root.after(0, self.update_connection_status)
            self.root.after(0, self.update_lcd_display)
            
        except Exception as e:
            self.log_message(f"❌ Error de conexión: {e}")
            self.connected = False
            self.root.after(0, self.update_connection_status)
    
    def disconnect_device(self):
        """Desconectar dispositivo"""
        try:
            self.monitoring = False
            
            if self.resource:
                self.resource.write(':OUTP1 OFF')  # Apagar salida
                self.resource.close()
                self.resource = None
            
            self.connected = False
            self.output_enabled.set(False)
            
            self.update_connection_status()
            self.log_message("🔌 Desconectado")
            
        except Exception as e:
            self.log_message(f"⚠️ Error al desconectar: {e}")
    
    def update_connection_status(self):
        """Actualizar estado de conexión en UI"""
        if self.connected:
            self.status_label.config(text="✅ Conectado", foreground="green")
            self.output_button.config(state='normal')
        else:
            self.status_label.config(text="❌ Desconectado", foreground="red")
            self.output_button.config(state='disabled')
        
        self.update_output_button()
    
    def update_output_button(self):
        """Actualizar botón de salida"""
        if self.output_enabled.get():
            self.output_button.config(text="🟢 SALIDA ON", style="success.TButton")
        else:
            self.output_button.config(text="🔴 SALIDA OFF", style="")
    
    def send_command(self, command):
        """Enviar comando SCPI al dispositivo"""
        if not self.connected or not self.resource:
            self.log_message("❌ No conectado")
            return False
        
        try:
            self.resource.write(command)
            self.log_message(f"📤 {command}")
            return True
        except Exception as e:
            self.log_message(f"❌ Error enviando {command}: {e}")
            return False
    
    def on_frequency_change(self, event=None):
        """Cambiar frecuencia"""
        try:
            freq = float(self.frequency.get())
            if 0.001 <= freq <= 25000000:  # Límites del UTG932E
                command = f':SOUR{self.channel.get()}:FREQ {freq}'
                if self.send_command(command):
                    self.log_message(f"📐 Frecuencia: {freq} Hz")
            else:
                messagebox.showerror("Error", "Frecuencia fuera de rango (0.001 Hz - 25 MHz)")
        except ValueError:
            messagebox.showerror("Error", "Frecuencia inválida")
    
    def on_amplitude_change(self, event=None):
        """Cambiar amplitud"""
        try:
            amp = float(self.amplitude.get())
            if 0.01 <= amp <= 20:  # Límites del UTG932E
                command = f':SOUR{self.channel.get()}:VOLT {amp}'
                if self.send_command(command):
                    self.log_message(f"📏 Amplitud: {amp} Vpp")
            else:
                messagebox.showerror("Error", "Amplitud fuera de rango (0.01 - 20 Vpp)")
        except ValueError:
            messagebox.showerror("Error", "Amplitud inválida")
    
    def on_waveform_change(self, event=None):
        """Cambiar forma de onda"""
        wave = self.waveform.get()
        command = f':SOUR{self.channel.get()}:FUNC {wave}'
        if self.send_command(command):
            self.log_message(f"🌊 Forma de onda: {wave}")
    
    def toggle_output(self):
        """Alternar salida ON/OFF"""
        new_state = not self.output_enabled.get()
        state_str = "ON" if new_state else "OFF"
        
        command = f':OUTP{self.channel.get()} {state_str}'
        if self.send_command(command):
            self.output_enabled.set(new_state)
            self.update_output_button()
            self.log_message(f"🔌 Salida: {state_str}")
    
    def set_frequency_preset(self, freq):
        """Establecer frecuencia desde preset"""
        self.frequency.set(str(freq))
        self.on_frequency_change()
    
    def set_waveform_preset(self, wave):
        """Establecer forma de onda desde preset"""
        self.waveform.set(wave)
        self.on_waveform_change()
    
    def on_closing(self):
        """Manejar cierre de aplicación"""
        self.monitoring = False
        self.disconnect_device()
        self.root.destroy()

def main():
    """Función principal"""
    print("🌊 UTG932E Controller - Windows GUI")
    print("=" * 40)
    
    # Crear ventana principal
    root = tk.Tk()
    
    # Configurar estilo
    style = ttk.Style()
    style.theme_use('clam')  # Tema moderno
    
    # Crear aplicación
    app = UTG932E_GUI(root)
    
    # Configurar cierre
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    
    # Ejecutar aplicación
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("\n🛑 Aplicación interrumpida")
        app.on_closing()

if __name__ == "__main__":
    main()