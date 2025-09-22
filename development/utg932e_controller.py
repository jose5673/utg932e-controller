#!/usr/bin/env python3
"""
Controlador final para UTG932E - Raspberry Pi 5
Funciones principales para controlar el generador de ondas
"""

import time
import os

class UTG932E:
    """Clase principal para controlar el UTG932E via USBTMC"""
    
    def __init__(self, device_path='/dev/usbtmc0'):
        self.device_path = device_path
        self.device = None
        self.connected = False
        
    def connect(self):
        """Conecta con el UTG932E"""
        try:
            if not os.path.exists(self.device_path):
                print(f"❌ Dispositivo {self.device_path} no encontrado")
                print("💡 Sugerencia: ejecuta 'sudo chmod 666 /dev/usbtmc0'")
                return False
            
            print(f"🔌 Conectando a {self.device_path}...")
            self.device = open(self.device_path, 'w+b', buffering=0)
            self.connected = True
            
            # Identificación del dispositivo
            if self.send_command("*IDN?"):
                time.sleep(0.2)
                response = self.read_response()
                
                if response and 'UNI-T' in response:
                    print(f"✅ Conexión exitosa: {response}")
                    return True
            
            print("❌ El dispositivo no responde correctamente")
            self.disconnect()
            return False
                
        except Exception as e:
            print(f"❌ Error de conexión: {e}")
            self.connected = False
            return False
    
    def send_command(self, command):
        """Envía comando al dispositivo"""
        if not self.connected:
            return False
        try:
            if not command.endswith('\n'):
                command += '\n'
            self.device.write(command.encode())
            self.device.flush()
            return True
        except Exception as e:
            print(f"❌ Error enviando '{command.strip()}': {e}")
            return False
    
    def read_response(self):
        """Lee respuesta del dispositivo"""
        if not self.connected:
            return None
        try:
            return self.device.read(256).decode('utf-8', errors='ignore').strip()
        except:
            return None
    
    def query(self, command):
        """Envía comando y lee respuesta"""
        if self.send_command(command):
            time.sleep(0.1)
            return self.read_response()
        return None
    
    # === FUNCIONES PRINCIPALES ===
    
    def get_device_info(self):
        """Obtiene información del dispositivo"""
        info = self.query("*IDN?")
        if info:
            parts = info.split(',')
            return {
                'fabricante': parts[0] if len(parts) > 0 else 'N/A',
                'modelo': parts[1] if len(parts) > 1 else 'N/A', 
                'serie': parts[2] if len(parts) > 2 else 'N/A',
                'firmware': parts[3] if len(parts) > 3 else 'N/A'
            }
        return None
    
    def configure_sine_wave(self, channel, frequency, amplitude):
        """Configura una onda sinusoidal básica"""
        print(f"🎵 Configurando onda sinusoidal en canal {channel}")
        success = True
        
        success &= self.send_command(f":SOUR{channel}:FUNC SIN")
        time.sleep(0.1)
        success &= self.send_command(f":SOUR{channel}:FREQ {frequency}")
        time.sleep(0.1)
        success &= self.send_command(f":SOUR{channel}:VOLT {amplitude}")
        time.sleep(0.1)
        
        if success:
            print(f"✅ Canal {channel}: {frequency} Hz, {amplitude} V sinusoidal")
        return success
    
    def configure_square_wave(self, channel, frequency, amplitude):
        """Configura una onda cuadrada"""
        print(f"⬜ Configurando onda cuadrada en canal {channel}")
        success = True
        
        success &= self.send_command(f":SOUR{channel}:FUNC SQU")
        time.sleep(0.1)
        success &= self.send_command(f":SOUR{channel}:FREQ {frequency}")
        time.sleep(0.1)
        success &= self.send_command(f":SOUR{channel}:VOLT {amplitude}")
        time.sleep(0.1)
        
        if success:
            print(f"✅ Canal {channel}: {frequency} Hz, {amplitude} V cuadrada")
        return success
    
    def configure_triangle_wave(self, channel, frequency, amplitude):
        """Configura una onda triangular"""
        print(f"🔺 Configurando onda triangular en canal {channel}")
        success = True
        
        success &= self.send_command(f":SOUR{channel}:FUNC TRI")
        time.sleep(0.1)
        success &= self.send_command(f":SOUR{channel}:FREQ {frequency}")
        time.sleep(0.1)
        success &= self.send_command(f":SOUR{channel}:VOLT {amplitude}")
        time.sleep(0.1)
        
        if success:
            print(f"✅ Canal {channel}: {frequency} Hz, {amplitude} V triangular")
        return success
    
    def enable_output(self, channel, enable=True):
        """Habilita/deshabilita la salida"""
        state = "ON" if enable else "OFF"
        action = "habilitada" if enable else "deshabilitada"
        
        if self.send_command(f":OUTP{channel} {state}"):
            print(f"🔛 Salida canal {channel} {action}")
            return True
        return False
    
    def set_frequency(self, channel, frequency):
        """Cambia solo la frecuencia"""
        if self.send_command(f":SOUR{channel}:FREQ {frequency}"):
            print(f"📐 Frecuencia canal {channel}: {frequency} Hz")
            return True
        return False
    
    def set_amplitude(self, channel, amplitude):
        """Cambia solo la amplitud"""
        if self.send_command(f":SOUR{channel}:VOLT {amplitude}"):
            print(f"📏 Amplitud canal {channel}: {amplitude} V")
            return True
        return False
    
    def disconnect(self):
        """Desconecta del dispositivo"""
        if self.device:
            self.device.close()
            self.connected = False
            print("🔌 Desconectado del UTG932E")

# === FUNCIONES DE EJEMPLO ===

def example_basic_test():
    """Ejemplo básico de uso"""
    print("=== EJEMPLO BÁSICO UTG932E ===")
    
    gen = UTG932E()
    
    if gen.connect():
        # Mostrar info del dispositivo
        info = gen.get_device_info()
        if info:
            print(f"📋 Dispositivo: {info['fabricante']} {info['modelo']}")
            print(f"📋 Serie: {info['serie']}, Firmware: {info['firmware']}")
        
        # Configurar canal 1: onda sinusoidal 1kHz, 3.3V
        gen.configure_sine_wave(1, 1000, 3.3)
        gen.enable_output(1, True)
        
        print("\n⏳ Generando señal por 5 segundos...")
        time.sleep(5)
        
        # Cambiar a onda cuadrada 500Hz
        gen.configure_square_wave(1, 500, 2.0)
        
        print("\n⏳ Nueva configuración por 3 segundos...")
        time.sleep(3)
        
        # Deshabilitar salida
        gen.enable_output(1, False)
        
        gen.disconnect()
    else:
        print("❌ No se pudo conectar con el UTG932E")

def example_dual_channel():
    """Ejemplo con dos canales"""
    print("=== EJEMPLO DOBLE CANAL ===")
    
    gen = UTG932E()
    
    if gen.connect():
        # Canal 1: Sinusoidal 1kHz
        gen.configure_sine_wave(1, 1000, 3.0)
        gen.enable_output(1, True)
        
        # Canal 2: Cuadrada 2kHz  
        gen.configure_square_wave(2, 2000, 1.5)
        gen.enable_output(2, True)
        
        print("\n⏳ Ambos canales activos por 5 segundos...")
        time.sleep(5)
        
        # Deshabilitar ambos
        gen.enable_output(1, False)
        gen.enable_output(2, False)
        
        gen.disconnect()

if __name__ == "__main__":
    print("🌊 Controlador UTG932E para Raspberry Pi 5")
    print("=" * 50)
    
    # Ejecutar ejemplo básico
    example_basic_test()
    
    print("\n" + "=" * 50)
    print("✅ Demo completada. El UTG932E está listo para usar!")
    print("\n💡 Para usar en tus scripts:")
    print("   from utg932e_controller import UTG932E")
    print("   gen = UTG932E()")
    print("   gen.connect()")
    print("   gen.configure_sine_wave(1, 1000, 3.3)")
    print("   gen.enable_output(1, True)")