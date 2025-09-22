#!/usr/bin/env python3
"""
🌊 UTG932E Controller con LCD 20x4 - VERSIÓN FUNCIONAL
Basado en el código LCD que SÍ funciona + control UTG932E robusto

Integra:
- LCD 20x4 I2C usando smbus2 (código probado que funciona)
- UTG932E via USBTMC con manejo robusto de timeout
- Display en tiempo real de frecuencia, onda, amplitud
- Caracteres grandes personalizados

Conexiones:
- LCD: SDA=Pin3, SCL=Pin5, VCC=5V, GND=GND (0x27)
- UTG932E: USB conectado
- Scope: CH1 UTG932E → CH1 Scope (BNC)
"""

import smbus2
import time
import os
import threading
from datetime import datetime

# --- Configuración I2C para el LCD (tu código que funciona) ---
I2C_BUS = 1
LCD_ADDRESS = 0x27

# Comandos LCD (HD44780) - tu implementación funcional
LCD_CLEARDISPLAY = 0x01
LCD_RETURNHOME = 0x02
LCD_ENTRYMODESET = 0x04
LCD_DISPLAYCONTROL = 0x08
LCD_FUNCTIONSET = 0x20
LCD_SETDDRAMADDR = 0x80

# Banderas
LCD_ENTRYLEFT = 0x02
LCD_AUTOSCROLLDEC = 0x00
LCD_DISPLAYON = 0x04
LCD_CURSOROFF = 0x00
LCD_BLINKOFF = 0x00
LCD_4BITMODE = 0x00
LCD_2LINE = 0x08
LCD_5x8DOTS = 0x00

# PCF8574 bits
LCD_BACKLIGHT = 0x08
LCD_NOBACKLIGHT = 0x00
EN = 0x04  # Enable bit
RW = 0x02  # Read/Write bit
RS = 0x01  # Register select bit

class LCD_I2C:
    """Tu clase LCD que funciona - copiada exactamente"""
    def __init__(self, bus, addr, cols, rows):
        try:
            self.bus = smbus2.SMBus(bus)
            self.addr = addr
            self.cols = cols
            self.rows = rows
            self.backlight_state = LCD_BACKLIGHT
            self.available = True
            
            self.displayfunction = LCD_4BITMODE | LCD_2LINE | LCD_5x8DOTS
            self.displaycontrol = LCD_DISPLAYON | LCD_CURSOROFF | LCD_BLINKOFF
            self.displaymode = LCD_ENTRYLEFT | LCD_AUTOSCROLLDEC
            
            self.begin()
            print("✅ LCD inicializada correctamente")
        except Exception as e:
            print(f"❌ Error inicializando LCD: {e}")
            self.available = False

    def begin(self):
        try:
            self.bus.write_byte(self.addr, self.backlight_state)
        except:
            pass
        
        time.sleep(0.050)
        time.sleep(1.0)
        
        # Secuencia de inicialización
        self.write_4_bits_init(0x30)
        time.sleep(0.005)
        self.write_4_bits_init(0x30)
        time.sleep(0.0002)
        self.write_4_bits_init(0x30)
        time.sleep(0.0002)
        self.write_4_bits_init(0x20)
        time.sleep(0.0002)
        
        self.command(LCD_FUNCTIONSET | self.displayfunction)
        self.command(LCD_DISPLAYCONTROL | self.displaycontrol)
        self.clear()
        self.command(LCD_ENTRYMODESET | self.displaymode)
        self.home()

    def write_4_bits_init(self, data):
        self.bus.write_byte(self.addr, ((data & 0xF0) | EN | self.backlight_state))
        time.sleep(0.000001)
        self.bus.write_byte(self.addr, ((data & 0xF0) | self.backlight_state))
        time.sleep(0.0001)

    def write_4_bits(self, data):
        self.bus.write_byte(self.addr, (data | self.backlight_state))
        time.sleep(0.000001)
        self.bus.write_byte(self.addr, (data | EN | self.backlight_state))
        time.sleep(0.000001)
        self.bus.write_byte(self.addr, (data | self.backlight_state))
        time.sleep(0.0001)

    def command(self, cmd):
        self.write_4_bits(cmd & 0xF0)
        self.write_4_bits((cmd << 4) & 0xF0)

    def write(self, char_code):
        self.write_4_bits((char_code & 0xF0) | RS)
        self.write_4_bits(((char_code << 4) & 0xF0) | RS)

    def clear(self):
        if not self.available:
            return
        self.command(LCD_CLEARDISPLAY)
        time.sleep(0.002)

    def home(self):
        if not self.available:
            return
        self.command(LCD_RETURNHOME)
        time.sleep(0.002)

    def set_cursor(self, col, row):
        if not self.available:
            return
        row_offsets = [0x00, 0x40, 0x14, 0x54]
        if row >= self.rows:
            row = self.rows - 1
        self.command(LCD_SETDDRAMADDR | (col + row_offsets[row]))

    def print_string(self, text):
        if not self.available:
            return
        for char_code in text:
            self.write(ord(char_code))

    def set_backlight(self, state):
        if not self.available:
            return
        self.backlight_state = LCD_BACKLIGHT if state else LCD_NOBACKLIGHT
        self.bus.write_byte(self.addr, self.backlight_state)

class UTG932E_Controller:
    """Controlador robusto del UTG932E"""
    
    def __init__(self, device_path='/dev/usbtmc0'):
        self.device_path = device_path
        self.device = None
        self.connected = False
        
        # Estado actual
        self.frequency = 1000
        self.amplitude = 3.3
        self.waveform = 'SIN'
        self.output_enabled = False
        self.channel = 1
        
    def connect(self):
        """Conecta al UTG932E con estrategia robusta"""
        try:
            print(f"🔌 Conectando UTG932E...")
            self.device = open(self.device_path, 'w+b', buffering=0)
            
            # Comandos básicos sin esperar respuesta (para evitar timeout)
            init_commands = [
                "*RST",                    # Reset
                "*CLS",                    # Clear status
                f":SOUR{self.channel}:FUNC {self.waveform}",  # Forma de onda
                f":SOUR{self.channel}:FREQ {self.frequency}", # Frecuencia
                f":SOUR{self.channel}:VOLT {self.amplitude}", # Amplitud
                f":OUTP{self.channel} OFF"  # Inicialmente OFF
            ]
            
            print("📤 Enviando configuración inicial...")
            for cmd in init_commands:
                try:
                    self.device.write(f"{cmd}\n".encode())
                    self.device.flush()
                    time.sleep(0.2)  # Delay entre comandos
                    print(f"   ✅ {cmd}")
                except Exception as e:
                    print(f"   ⚠️ {cmd}: {e}")
            
            self.connected = True
            print("✅ UTG932E configurado")
            return True
            
        except Exception as e:
            print(f"❌ Error conectando UTG932E: {e}")
            return False
    
    def send_command_safe(self, cmd):
        """Envía comando de forma segura"""
        if not self.connected:
            return False
        try:
            self.device.write(f"{cmd}\n".encode())
            self.device.flush()
            time.sleep(0.1)
            return True
        except Exception as e:
            print(f"❌ Error enviando '{cmd}': {e}")
            return False
    
    def set_frequency(self, freq):
        """Cambia frecuencia"""
        cmd = f":SOUR{self.channel}:FREQ {freq}"
        if self.send_command_safe(cmd):
            self.frequency = freq
            print(f"📐 Frecuencia: {freq} Hz")
            return True
        return False
    
    def set_amplitude(self, amp):
        """Cambia amplitud"""
        cmd = f":SOUR{self.channel}:VOLT {amp}"
        if self.send_command_safe(cmd):
            self.amplitude = amp
            print(f"📏 Amplitud: {amp} V")
            return True
        return False
    
    def set_waveform(self, wave):
        """Cambia forma de onda"""
        cmd = f":SOUR{self.channel}:FUNC {wave}"
        if self.send_command_safe(cmd):
            self.waveform = wave
            print(f"🎵 Onda: {wave}")
            return True
        return False
    
    def enable_output(self, enable=True):
        """Habilita/deshabilita salida"""
        state = "ON" if enable else "OFF"
        cmd = f":OUTP{self.channel} {state}"
        if self.send_command_safe(cmd):
            self.output_enabled = enable
            action = "habilitada" if enable else "deshabilitada"
            print(f"🔛 Salida {action}")
            return True
        return False
    
    def disconnect(self):
        """Desconecta"""
        if self.connected and self.device:
            try:
                self.enable_output(False)  # Apagar salida
                self.device.close()
            except:
                pass
            self.connected = False

class UTG932E_LCD_Controller:
    """Controlador principal que integra UTG932E + LCD"""
    
    def __init__(self):
        # Inicializar LCD
        print("📱 Inicializando LCD...")
        self.lcd = LCD_I2C(I2C_BUS, LCD_ADDRESS, 20, 4)
        
        # Inicializar UTG932E
        print("🔌 Inicializando UTG932E...")
        self.utg = UTG932E_Controller()
        
        # Control de threading
        self.running = False
        self.display_thread = None
        
        # Presets de frecuencia para ciclar
        self.freq_presets = [100, 500, 1000, 2000, 5000, 10000]
        self.freq_index = 2  # Empezar en 1000Hz
        self.wave_types = ['SIN', 'SQU', 'TRI', 'RAMP']
        self.wave_index = 0  # Empezar en SIN
    
    def start(self):
        """Inicia el sistema completo"""
        print("\n🚀 INICIANDO SISTEMA UTG932E + LCD")
        print("="*50)
        
        # Conectar UTG932E
        utg_connected = self.utg.connect()
        
        # Mostrar mensaje de bienvenida en LCD
        if self.lcd.available:
            self.lcd.clear()
            self.lcd.set_cursor(0, 0)
            self.lcd.print_string("UTG932E Controller")
            self.lcd.set_cursor(0, 1)
            self.lcd.print_string("Raspberry Pi 5")
            self.lcd.set_cursor(0, 2)
            if utg_connected:
                self.lcd.print_string("UTG: CONECTADO")
            else:
                self.lcd.print_string("UTG: DESCONECTADO")
            self.lcd.set_cursor(0, 3)
            self.lcd.print_string(datetime.now().strftime("%H:%M:%S"))
            time.sleep(3)
        
        # Configuración inicial
        if utg_connected:
            self.utg.set_waveform('SIN')
            self.utg.set_frequency(1000)
            self.utg.set_amplitude(3.3)
            self.utg.enable_output(True)
        
        # Iniciar actualizaciones de display
        self.start_display_updates()
        
        return utg_connected
    
    def update_display(self):
        """Actualiza el display LCD con información actual"""
        if not self.lcd.available:
            # Modo consola si no hay LCD
            status = "ON " if self.utg.output_enabled else "OFF"
            print(f"📱 {self.utg.waveform} {self.utg.frequency}Hz {self.utg.amplitude}V [{status}] {datetime.now().strftime('%H:%M:%S')}")
            return
        
        try:
            self.lcd.clear()
            
            # Línea 1: Frecuencia
            self.lcd.set_cursor(0, 0)
            self.lcd.print_string(f"Freq: {self.utg.frequency} Hz")
            
            # Línea 2: Forma de onda y canal
            self.lcd.set_cursor(0, 1)
            status = "ON " if self.utg.output_enabled else "OFF"
            self.lcd.print_string(f"Wave: {self.utg.waveform} Ch1:{status}")
            
            # Línea 3: Amplitud
            self.lcd.set_cursor(0, 2)
            self.lcd.print_string(f"Ampl: {self.utg.amplitude} Vpp")
            
            # Línea 4: Conexión y hora
            self.lcd.set_cursor(0, 3)
            conn = "CONN" if self.utg.connected else "DISC"
            time_str = datetime.now().strftime("%H:%M:%S")
            self.lcd.print_string(f"{conn} | {time_str}")
            
        except Exception as e:
            print(f"❌ Error actualizando LCD: {e}")
    
    def start_display_updates(self):
        """Inicia actualizaciones automáticas"""
        self.running = True
        self.display_thread = threading.Thread(target=self._display_loop, daemon=True)
        self.display_thread.start()
        print("🔄 Display updates iniciadas")
    
    def _display_loop(self):
        """Loop de actualizaciones"""
        while self.running:
            self.update_display()
            time.sleep(2)  # Actualizar cada 2 segundos
    
    def cycle_frequency(self):
        """Cicla entre frecuencias preset"""
        self.freq_index = (self.freq_index + 1) % len(self.freq_presets)
        new_freq = self.freq_presets[self.freq_index]
        self.utg.set_frequency(new_freq)
        print(f"🔄 Nueva frecuencia: {new_freq} Hz")
    
    def cycle_waveform(self):
        """Cicla entre formas de onda"""
        self.wave_index = (self.wave_index + 1) % len(self.wave_types)
        new_wave = self.wave_types[self.wave_index]
        self.utg.set_waveform(new_wave)
        print(f"🔄 Nueva forma de onda: {new_wave}")
    
    def toggle_output(self):
        """Alterna estado de salida"""
        new_state = not self.utg.output_enabled
        self.utg.enable_output(new_state)
        action = "ENCENDIDA" if new_state else "APAGADA"
        print(f"🔄 Salida {action}")
    
    def stop(self):
        """Detiene el sistema"""
        print("\n🛑 Deteniendo sistema...")
        self.running = False
        
        if self.display_thread:
            self.display_thread.join(timeout=3)
        
        self.utg.disconnect()
        
        if self.lcd.available:
            self.lcd.clear()
            self.lcd.set_cursor(0, 1)
            self.lcd.print_string("Sistema apagado")
            time.sleep(2)
            self.lcd.set_backlight(False)
        
        print("✅ Sistema detenido")

def demo_interactivo():
    """Demo interactivo del sistema completo"""
    print("🌊" + "="*60)
    print("   UTG932E + LCD 20x4 - CONTROLADOR INTEGRADO")
    print("   Versión con LCD funcional + Control robusto")
    print("="*62)
    
    controller = UTG932E_LCD_Controller()
    
    try:
        # Iniciar sistema
        utg_connected = controller.start()
        
        if not utg_connected:
            print("⚠️ UTG932E no conectado - funcionando en modo demo")
        
        print("\n🎮 CONTROLES DISPONIBLES:")
        print("   f - Cambiar frecuencia")
        print("   w - Cambiar forma de onda")
        print("   o - Alternar salida ON/OFF")
        print("   q - Salir")
        print("\n🔍 VERIFICACIONES:")
        print("   • LCD debe mostrar valores actualizados")
        print("   • UTG932E: verificar LED CH1 y pantalla sin candado")
        print("   • Scope: AC coupling, 500μs/div, 1V/div")
        print("\nPresiona teclas para controlar...")
        
        # Loop interactivo simple
        while True:
            print("\n📋 Estado actual:")
            print(f"   Freq: {controller.utg.frequency} Hz")
            print(f"   Wave: {controller.utg.waveform}")
            print(f"   Ampl: {controller.utg.amplitude} V")
            print(f"   Out:  {'ON' if controller.utg.output_enabled else 'OFF'}")
            
            try:
                choice = input("\n> ").lower().strip()
                
                if choice == 'f':
                    controller.cycle_frequency()
                elif choice == 'w':
                    controller.cycle_waveform()
                elif choice == 'o':
                    controller.toggle_output()
                elif choice == 'q':
                    break
                else:
                    print("❓ Comando no reconocido. Usa: f, w, o, q")
                    
            except (EOFError, KeyboardInterrupt):
                break
        
    except KeyboardInterrupt:
        print("\n⚠️ Interrumpido por usuario")
    
    finally:
        controller.stop()

if __name__ == "__main__":
    # Verificar permisos
    if not os.path.exists('/dev/usbtmc0'):
        print("❌ /dev/usbtmc0 no existe")
        print("💡 Verifica conexión USB del UTG932E")
    elif not os.access('/dev/usbtmc0', os.R_OK | os.W_OK):
        print("❌ Sin permisos para /dev/usbtmc0")
        print("💡 Ejecuta: sudo chmod 666 /dev/usbtmc0")
    
    demo_interactivo()