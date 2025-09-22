#!/usr/bin/env python3
"""
🚀 Solución final integrada
Combina UTG932E con LCD funcionando, maneja todos los problemas detectados
"""

import os
import time
import threading
from datetime import datetime

# Intentar importar librerías LCD/GPIO
try:
    import RPi.GPIO as GPIO
    from RPLCD.i2c import CharLCD
    LCD_AVAILABLE = True
    print("✅ Librerías LCD/GPIO disponibles")
except ImportError as e:
    LCD_AVAILABLE = False
    print(f"⚠️ LCD/GPIO no disponible (modo simulación): {e}")

class FinalSolution:
    """Solución final que maneja todos los problemas"""
    
    def __init__(self):
        # UTG932E
        self.device_path = '/dev/usbtmc0'
        self.device = None
        self.connected = False
        
        # LCD
        self.lcd = None
        self.lcd_ready = False
        self.lcd_address = 0x27  # Detectada anteriormente
        
        # Estado
        self.frequency = 1000
        self.amplitude = 3.3
        self.waveform = 'SIN'
        self.output_on = False
        
        # Threading
        self.running = False
        self.display_thread = None
    
    def connect_utg932e_robust(self):
        """Conexión robusta con múltiples estrategias"""
        print("🔌 Conectando UTG932E con estrategia robusta...")
        
        # Estrategia 1: Conexión directa
        try:
            self.device = open(self.device_path, 'w+b', buffering=0)
            print("✅ Dispositivo abierto")
            
            # Enviar comandos básicos sin esperar respuesta
            commands = [
                "*RST",           # Reset
                "*CLS",           # Clear status  
                ":SOUR1:FUNC SIN", # Sinusoidal
                ":SOUR1:FREQ 1000", # 1kHz
                ":SOUR1:VOLT 3.3",  # 3.3V
                ":OUTP1 ON"         # Output ON
            ]
            
            print("📤 Enviando comandos de configuración...")
            for cmd in commands:
                try:
                    self.device.write(f"{cmd}\n".encode())
                    self.device.flush()
                    print(f"   ✅ {cmd}")
                    time.sleep(0.3)  # Delay entre comandos
                except Exception as e:
                    print(f"   ⚠️ {cmd}: {e}")
            
            self.connected = True
            self.output_on = True
            print("✅ UTG932E configurado (modo robusto)")
            return True
            
        except Exception as e:
            print(f"❌ Error en conexión robusta: {e}")
            return False
    
    def init_lcd_safe(self):
        """Inicialización segura de LCD"""
        if not LCD_AVAILABLE:
            print("📱 LCD en modo simulación")
            self.lcd_ready = True
            return True
        
        try:
            print(f"📱 Inicializando LCD en 0x{self.lcd_address:02X}...")
            self.lcd = CharLCD('PCF8574', self.lcd_address, cols=20, rows=4)
            
            # Test básico
            self.lcd.clear()
            self.lcd.write_string("UTG932E Ready!")
            self.lcd.cursor_pos = (1, 0)
            self.lcd.write_string("Checking...")
            
            self.lcd_ready = True
            print("✅ LCD inicializada correctamente")
            return True
            
        except Exception as e:
            print(f"❌ Error LCD: {e}")
            print("💡 Verifica conexiones I2C:")
            print("   SDA: Pin 3, SCL: Pin 5, VCC: 5V, GND: GND")
            return False
    
    def update_lcd_safe(self):
        """Actualización segura de LCD"""
        if not self.lcd_ready:
            # Modo simulación - mostrar en consola
            status = "ON " if self.output_on else "OFF"
            print(f"📱 LCD: {self.waveform} {self.frequency}Hz {self.amplitude}V [{status}]")
            return
        
        if not LCD_AVAILABLE:
            return
            
        try:
            self.lcd.clear()
            
            # Línea 1: Frecuencia
            self.lcd.cursor_pos = (0, 0)
            self.lcd.write_string(f"Freq: {self.frequency} Hz")
            
            # Línea 2: Onda y estado
            self.lcd.cursor_pos = (1, 0)
            status = "ON " if self.output_on else "OFF"
            self.lcd.write_string(f"Wave: {self.waveform} [{status}]")
            
            # Línea 3: Amplitud
            self.lcd.cursor_pos = (2, 0)
            self.lcd.write_string(f"Ampl: {self.amplitude} Vpp")
            
            # Línea 4: Estado y hora
            self.lcd.cursor_pos = (3, 0)
            conn = "CONN" if self.connected else "DISC"
            time_str = datetime.now().strftime("%H:%M:%S")
            self.lcd.write_string(f"{conn} | {time_str}")
            
        except Exception as e:
            print(f"❌ Error actualizando LCD: {e}")
    
    def change_frequency(self, new_freq):
        """Cambiar frecuencia"""
        print(f"📐 Cambiando frecuencia: {self.frequency} → {new_freq} Hz")
        
        if self.connected and self.device:
            try:
                cmd = f":SOUR1:FREQ {new_freq}"
                self.device.write(f"{cmd}\n".encode())
                self.device.flush()
                self.frequency = new_freq
                print(f"✅ Frecuencia actualizada")
            except Exception as e:
                print(f"❌ Error cambiando frecuencia: {e}")
        else:
            self.frequency = new_freq
            print("⚠️ UTG932E no conectado - solo actualizado localmente")
    
    def start_display_updates(self):
        """Iniciar actualizaciones de display"""
        self.running = True
        self.display_thread = threading.Thread(target=self._display_loop, daemon=True)
        self.display_thread.start()
        print("🔄 Actualizaciones de display iniciadas")
    
    def _display_loop(self):
        """Loop de actualizaciones"""
        while self.running:
            self.update_lcd_safe()
            time.sleep(2)  # Actualizar cada 2 segundos
    
    def stop_display_updates(self):
        """Detener actualizaciones"""
        self.running = False
        if self.display_thread:
            self.display_thread.join(timeout=3)
    
    def cleanup(self):
        """Limpieza final"""
        print("🧹 Limpiando...")
        
        self.stop_display_updates()
        
        if self.connected and self.device:
            try:
                self.device.write(b":OUTP1 OFF\n")  # Apagar salida
                self.device.close()
            except:
                pass
        
        if LCD_AVAILABLE and self.lcd_ready:
            try:
                self.lcd.clear()
                self.lcd.write_string("Sistema apagado")
                time.sleep(1)
            except:
                pass

def demo_final():
    """Demo final que funciona con o sin LCD"""
    print("🚀" + "="*60)
    print("   SOLUCIÓN FINAL UTG932E + LCD")
    print("   Maneja todos los problemas detectados")
    print("="*62)
    
    solution = FinalSolution()
    
    try:
        # Inicializar componentes
        print("\n1️⃣ Inicializando LCD...")
        solution.init_lcd_safe()
        
        print("\n2️⃣ Conectando UTG932E...")
        utg_success = solution.connect_utg932e_robust()
        
        if not utg_success:
            print("⚠️ UTG932E no conectado - continuando en modo demo")
        
        print("\n3️⃣ Iniciando display...")
        solution.start_display_updates()
        
        # Demo de cambios de frecuencia
        print("\n4️⃣ Demo de cambios...")
        frequencies = [1000, 2000, 5000, 1000]
        
        for freq in frequencies:
            print(f"\n🎯 Configurando {freq} Hz...")
            solution.change_frequency(freq)
            
            print("⏳ Mostrando por 5 segundos...")
            for i in range(5):
                time.sleep(1)
                print(f"   {5-i} segundos restantes...")
        
        print("\n✅ Demo completado")
        
        # Instrucciones finales
        print("\n" + "="*60)
        print("🎯 VERIFICACIONES FINALES:")
        print("1. 📱 LCD debe mostrar valores (o en consola si no hay LCD)")
        print("2. 🔓 UTG932E: verificar que NO haya candado en pantalla")
        print("3. 💡 UTG932E: LED de CH1 debe estar encendido")
        print("4. 📊 Scope: configurar AC, 500μs/div, 1V/div")
        print("5. 🌊 Scope: deberías ver onda sinusoidal ~1kHz")
        
        print("\n💡 TROUBLESHOOTING:")
        print("   • Sin señal en scope: verificar cable BNC")
        print("   • Candado en UTG932E: presionar [LOCAL]")
        print("   • LCD en blanco: verificar contraste/conexiones")
        
    except KeyboardInterrupt:
        print("\n⚠️ Interrumpido por usuario")
    
    finally:
        solution.cleanup()

if __name__ == "__main__":
    demo_final()