import pyvisa
import time

class UTG932E:
    def __init__(self):
        # Usar el backend pyvisa-py para Raspberry Pi
        self.rm = pyvisa.ResourceManager('@py')
        self.instrument = None
        
    def connect(self):
        """Conecta con el generador UTG932E"""
        try:
            # Lista todos los recursos disponibles
            resources = self.rm.list_resources()
            print(f"Recursos disponibles: {resources}")
            
            # Busca el dispositivo UTG específicamente por USB
            utg_devices = []
            
            # Buscar por diferentes patrones USB
            for res in resources:
                if any(pattern in res.upper() for pattern in ['UTG', 'UNI-T', '6656', '0834']):
                    utg_devices.append(res)
            
            # Si no encuentra por nombre, intenta con USB directo
            if not utg_devices:
                # Intenta acceso directo por USB usando el vendor/product ID
                usb_patterns = [
                    'USB0::0x6656::0x0834::3290308637::INSTR',
                    'USB::0x6656::0x0834::3290308637::INSTR', 
                    'USB::6656::2100::3290308637::INSTR',
                    'ASRL/dev/ttyUSB0::INSTR',
                    'ASRL/dev/ttyACM0::INSTR'
                ]
                
                for pattern in usb_patterns:
                    try:
                        print(f"Probando patrón USB: {pattern}")
                        test_instrument = self.rm.open_resource(pattern)
                        test_instrument.close()
                        utg_devices.append(pattern)
                        break
                    except:
                        continue
            
            # Si aún no encuentra, usar todos los recursos disponibles
            if not utg_devices:
                utg_devices = resources
                print("Probando con todos los recursos disponibles...")
            
            # Intenta conectar con cada dispositivo encontrado
            for device in utg_devices:
                try:
                    print(f"Intentando conectar con: {device}")
                    self.instrument = self.rm.open_resource(device)
                    
                    # Configura parámetros según el tipo de conexión
                    if 'ASRL' in device:
                        # Configuración para puerto serie
                        self.instrument.baud_rate = 115200
                        self.instrument.data_bits = 8
                        self.instrument.parity = pyvisa.constants.Parity.none
                        self.instrument.stop_bits = pyvisa.constants.StopBits.one
                        self.instrument.read_termination = '\n'
                        self.instrument.write_termination = '\n'
                    
                    self.instrument.timeout = 5000  # 5 segundos
                    
                    # Prueba de identificación
                    print("Enviando comando *IDN?...")
                    idn = self.instrument.query('*IDN?')
                    print(f"Respuesta del dispositivo: {idn}")
                    
                    if any(keyword in idn.upper() for keyword in ['UTG', 'UNI-T', 'UNI', 'UNIT']):
                        print("✓ Conexión exitosa con UTG932E")
                        return True
                    else:
                        print(f"Dispositivo no es UTG932E: {idn}")
                        self.instrument.close()
                        
                except Exception as e:
                    print(f"Error conectando con {device}: {e}")
                    if self.instrument:
                        try:
                            self.instrument.close()
                        except:
                            pass
                    continue
                    
            print("No se pudo conectar con el UTG932E")
            return False
            
        except Exception as e:
            print(f"Error general de conexión: {e}")
            return False
    
    def disconnect(self):
        """Desconecta del generador"""
        if self.instrument:
            self.instrument.close()
            print("Desconectado del UTG932E")
    
    def get_info(self):
        """Obtiene información del dispositivo"""
        if not self.instrument:
            print("No hay conexión activa")
            return None
        try:
            idn = self.instrument.query('*IDN?')
            return idn.strip()
        except Exception as e:
            print(f"Error obteniendo información: {e}")
            return None
    
    def set_frequency(self, channel, frequency):
        """Establece la frecuencia de un canal (en Hz)"""
        if not self.instrument:
            print("No hay conexión activa")
            return False
        try:
            cmd = f':SOUR{channel}:FREQ {frequency}'
            self.instrument.write(cmd)
            print(f"Frecuencia del canal {channel} establecida a {frequency} Hz")
            return True
        except Exception as e:
            print(f"Error estableciendo frecuencia: {e}")
            return False
    
    def set_amplitude(self, channel, amplitude):
        """Establece la amplitud de un canal (en V)"""
        if not self.instrument:
            print("No hay conexión activa")
            return False
        try:
            cmd = f':SOUR{channel}:VOLT {amplitude}'
            self.instrument.write(cmd)
            print(f"Amplitud del canal {channel} establecida a {amplitude} V")
            return True
        except Exception as e:
            print(f"Error estableciendo amplitud: {e}")
            return False
    
    def set_waveform(self, channel, waveform):
        """Establece la forma de onda (SIN, SQU, TRI, etc.)"""
        if not self.instrument:
            print("No hay conexión activa")
            return False
        try:
            cmd = f':SOUR{channel}:FUNC {waveform}'
            self.instrument.write(cmd)
            print(f"Forma de onda del canal {channel} establecida a {waveform}")
            return True
        except Exception as e:
            print(f"Error estableciendo forma de onda: {e}")
            return False
    
    def enable_output(self, channel, enable=True):
        """Habilita o deshabilita la salida de un canal"""
        if not self.instrument:
            print("No hay conexión activa")
            return False
        try:
            state = "ON" if enable else "OFF"
            cmd = f':OUTP{channel} {state}'
            self.instrument.write(cmd)
            action = "habilitada" if enable else "deshabilitada"
            print(f"Salida del canal {channel} {action}")
            return True
        except Exception as e:
            print(f"Error configurando salida: {e}")
            return False

# Función principal para pruebas
def main():
    # Crear instancia del generador
    gen = UTG932E()
    
    # Conectar
    if gen.connect():
        # Obtener información del dispositivo
        info = gen.get_info()
        print(f"\nInformación del dispositivo:\n{info}")
        
        # Configuración de ejemplo del canal 1
        print("\n--- Configurando Canal 1 ---")
        gen.set_waveform(1, "SIN")      # Onda sinusoidal
        gen.set_frequency(1, 1000)      # 1 kHz
        gen.set_amplitude(1, 3.3)       # 3.3V pico a pico
        gen.enable_output(1, True)      # Habilitar salida
        
        print("\n✓ Configuración completada")
        print("El canal 1 está generando una onda sinusoidal de 1kHz a 3.3V")
        
        # Mantener conexión por unos segundos
        time.sleep(2)
        
        # Desconectar
        gen.disconnect()
    else:
        print("No se pudo establecer conexión con el UTG932E")

if __name__ == "__main__":
    main()