#!/usr/bin/env python3
"""
LCD Standalone - Controlador independiente
Funciona sin UTG932E para verificar que la LCD esté operativa
Simula el control mientras trabajamos en la comunicación SCPI
"""

import smbus2
import time
import threading
from datetime import datetime

# Configuración LCD
I2C_BUS = 1
LCD_ADDRESS = 0x27

# Comandos LCD HD44780
LCD_CLEARDISPLAY = 0x01
LCD_RETURNHOME = 0x02
LCD_ENTRYMODESET = 0x04
LCD_DISPLAYCONTROL = 0x08
LCD_FUNCTIONSET = 0x20
LCD_SETDDRAMADDR = 0x80

# Flags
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
EN = 0x04
RW = 0x02
RS = 0x01

class LCD_I2C:
    """LCD 20x4 controlador independiente"""
    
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

class VirtualWaveGenerator:
    """Simulador de generador de ondas para la LCD"""
    
    def __init__(self):
        self.frequency = 1000
        self.amplitude = 3.3
        self.waveform = 'SIN'
        self.output_enabled = True
        self.presets_freq = [100, 500, 1000, 2000, 5000, 10000]
        self.freq_index = 2
        self.wave_types = ['SIN', 'SQU', 'TRI', 'RAMP']
        self.wave_index = 0

    def cycle_frequency(self):
        self.freq_index = (self.freq_index + 1) % len(self.presets_freq)
        self.frequency = self.presets_freq[self.freq_index]
        return self.frequency

    def cycle_waveform(self):
        self.wave_index = (self.wave_index + 1) % len(self.wave_types)
        self.waveform = self.wave_types[self.wave_index]
        return self.waveform

    def toggle_output(self):
        self.output_enabled = not self.output_enabled
        return self.output_enabled

class LCDController:
    """Controlador principal de LCD con generador virtual"""
    
    def __init__(self):
        self.lcd = LCD_I2C(I2C_BUS, LCD_ADDRESS, 20, 4)
        self.generator = VirtualWaveGenerator()
        self.running = False
        self.display_thread = None
        self.update_counter = 0

    def show_startup_screen(self):
        """Pantalla de inicio"""
        if not self.lcd.available:
            return
            
        self.lcd.clear()
        self.lcd.set_cursor(0, 0)
        self.lcd.print_string("UTG932E Controller")
        self.lcd.set_cursor(0, 1)
        self.lcd.print_string("Raspberry Pi 5")
        self.lcd.set_cursor(0, 2)
        self.lcd.print_string("LCD Test Mode")
        self.lcd.set_cursor(0, 3)
        self.lcd.print_string("Iniciando...")
        time.sleep(3)

    def update_display(self):
        """Actualizar display con información simulada"""
        if not self.lcd.available:
            return
            
        try:
            self.lcd.clear()
            
            # Línea 1: Frecuencia
            self.lcd.set_cursor(0, 0)
            freq_text = f"Freq: {self.generator.frequency} Hz"
            if len(freq_text) > 20:
                freq_text = f"F: {self.generator.frequency}Hz"
            self.lcd.print_string(freq_text)
            
            # Línea 2: Forma de onda y canal
            self.lcd.set_cursor(0, 1)
            status = "ON " if self.generator.output_enabled else "OFF"
            self.lcd.print_string(f"Wave: {self.generator.waveform} Ch1:{status}")
            
            # Línea 3: Amplitud y estado
            self.lcd.set_cursor(0, 2)
            self.lcd.print_string(f"Ampl: {self.generator.amplitude} Vpp")
            
            # Línea 4: Hora y contador
            self.lcd.set_cursor(0, 3)
            time_str = datetime.now().strftime("%H:%M:%S")
            counter_str = f"#{self.update_counter:03d}"
            self.lcd.print_string(f"{time_str} {counter_str}")
            
            self.update_counter += 1
            
        except Exception as e:
            print(f"❌ Error actualizando LCD: {e}")

    def start_display_updates(self):
        """Iniciar actualizaciones automáticas"""
        self.running = True
        self.display_thread = threading.Thread(target=self._display_loop, daemon=True)
        self.display_thread.start()
        print("🔄 Actualizaciones LCD iniciadas")

    def _display_loop(self):
        """Loop de actualizaciones"""
        while self.running:
            self.update_display()
            time.sleep(2)  # Actualizar cada 2 segundos

    def stop(self):
        """Detener sistema"""
        self.running = False
        if self.display_thread:
            self.display_thread.join(timeout=3)
        
        if self.lcd.available:
            self.lcd.clear()
            self.lcd.set_cursor(0, 1)
            self.lcd.print_string("Sistema apagado")
            time.sleep(2)
            self.lcd.set_backlight(False)

def main():
    """Demo interactivo LCD"""
    print("📱 LCD STANDALONE TEST")
    print("=" * 30)
    print("Este programa verifica que la LCD funcione correctamente")
    print("mientras solucionamos la comunicación con el UTG932E")
    print()
    
    controller = LCDController()
    
    if not controller.lcd.available:
        print("❌ LCD no disponible - verifica conexiones I2C")
        return
    
    try:
        # Pantalla de inicio
        controller.show_startup_screen()
        
        # Iniciar actualizaciones
        controller.start_display_updates()
        
        print("🎮 CONTROLES SIMULADOS:")
        print("f - Cambiar frecuencia")
        print("w - Cambiar forma de onda") 
        print("o - Toggle salida ON/OFF")
        print("q - Salir")
        print("\n📱 Observa la LCD - debe actualizarse cada 2 segundos")
        print("El contador #XXX debe incrementar para confirmar updates")
        print()
        
        # Loop interactivo
        while True:
            print(f"\n📊 Estado: {controller.generator.waveform} "
                  f"{controller.generator.frequency}Hz "
                  f"{controller.generator.amplitude}V "
                  f"[{'ON' if controller.generator.output_enabled else 'OFF'}]")
            
            try:
                choice = input("Control> ").lower().strip()
                
                if choice == 'f':
                    new_freq = controller.generator.cycle_frequency()
                    print(f"🔄 Frecuencia: {new_freq} Hz")
                    
                elif choice == 'w':
                    new_wave = controller.generator.cycle_waveform()
                    print(f"🔄 Forma de onda: {new_wave}")
                    
                elif choice == 'o':
                    new_state = controller.generator.toggle_output()
                    print(f"🔄 Salida: {'ON' if new_state else 'OFF'}")
                    
                elif choice == 'q':
                    break
                    
                else:
                    print("❓ Usa: f, w, o, q")
                    
            except (EOFError, KeyboardInterrupt):
                break
    
    except KeyboardInterrupt:
        print("\n⚠️ Interrumpido")
    
    finally:
        controller.stop()
        print("✅ LCD test finalizado")

if __name__ == "__main__":
    main()