#!/usr/bin/env python3
"""
Test directo del UTG932E - Diagnóstico de comandos
Probaremos diferentes formatos de comandos SCPI
"""

import time
import os

def test_usbtmc_raw():
    """Test directo via /dev/usbtmc0"""
    print("🔧 TEST DIRECTO USBTMC")
    print("=" * 40)
    
    try:
        device = open('/dev/usbtmc0', 'w+b', buffering=0)
        print("✅ Dispositivo abierto correctamente")
        
        # Lista de comandos a probar
        test_commands = [
            "*IDN?",           # Identificación
            "*RST",            # Reset
            "*CLS",            # Clear status
            "OUTP1?",          # Estado salida
            "OUTP1 ON",        # Encender salida
            "OUTP1 OFF",       # Apagar salida
            "SOUR1:FUNC?",     # Función actual
            "SOUR1:FUNC SIN",  # Cambiar a sinusoidal
            "SOUR1:FREQ?",     # Frecuencia actual
            "SOUR1:FREQ 1000", # Cambiar frecuencia
            "SOUR1:VOLT?",     # Voltaje actual
            "SOUR1:VOLT 3.3",  # Cambiar voltaje
        ]
        
        print("\n📤 Enviando comandos de prueba...")
        for i, cmd in enumerate(test_commands):
            try:
                print(f"\n{i+1:2d}. Enviando: {cmd}")
                
                # Enviar comando
                device.write(f"{cmd}\n".encode())
                device.flush()
                print(f"    ✅ Comando enviado")
                
                # Si es una query (?), intentar leer respuesta
                if cmd.endswith('?'):
                    try:
                        device.settimeout(2)  # Timeout corto
                        response = device.read(100).decode().strip()
                        print(f"    📥 Respuesta: {response}")
                    except Exception as read_error:
                        print(f"    ⚠️ Sin respuesta: {read_error}")
                
                time.sleep(0.5)  # Pausa entre comandos
                
            except Exception as cmd_error:
                print(f"    ❌ Error: {cmd_error}")
        
        device.close()
        print("\n✅ Test completado")
        
    except Exception as e:
        print(f"❌ Error abriendo dispositivo: {e}")

def test_alternative_commands():
    """Probar comandos alternativos"""
    print("\n🔧 TEST COMANDOS ALTERNATIVOS")
    print("=" * 40)
    
    try:
        device = open('/dev/usbtmc0', 'w+b', buffering=0)
        
        # Comandos alternativos para UTG932E
        alt_commands = [
            # Formato alternativo sin :
            "OUTPUT1 ON",
            "OUTPUT1 OFF", 
            "FUNC SIN",
            "FREQ 2000",
            "AMPL 2.5",
            
            # Formato con CH1
            "CH1:OUTPUT ON",
            "CH1:OUTPUT OFF",
            "CH1:FUNC SIN",
            "CH1:FREQ 1500",
            "CH1:AMPL 3.0",
            
            # Formato simplificado
            "OUTPUT ON",
            "OUTPUT OFF",
            "FREQUENCY 1000",
            "AMPLITUDE 2.0",
        ]
        
        print("📤 Probando formatos alternativos...")
        for cmd in alt_commands:
            try:
                print(f"Enviando: {cmd}")
                device.write(f"{cmd}\n".encode())
                device.flush()
                time.sleep(0.3)
                print("    ✅ Enviado")
            except Exception as e:
                print(f"    ❌ Error: {e}")
        
        device.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

def check_physical_status():
    """Instrucciones para verificación física"""
    print("\n🔍 VERIFICACIÓN FÍSICA REQUERIDA")
    print("=" * 50)
    print("Mientras ejecutamos estos tests, verifica en el UTG932E:")
    print("1. ¿Cambia algo en la pantalla LCD del generador?")
    print("2. ¿El LED del CH1 se enciende/apaga?")
    print("3. ¿Aparece/desaparece el símbolo de candado?")
    print("4. ¿Los valores de frecuencia/amplitud cambian?")
    print("5. ¿Hay algún indicador de comunicación USB?")
    print("\nPresiona ENTER cuando hayas verificado...")
    input()

def main():
    print("🛠️ DIAGNÓSTICO UTG932E - COMANDOS SCPI")
    print("=" * 50)
    
    # Verificar conexión
    if not os.path.exists('/dev/usbtmc0'):
        print("❌ /dev/usbtmc0 no existe - verifica conexión USB")
        return
    
    if not os.access('/dev/usbtmc0', os.R_OK | os.W_OK):
        print("❌ Sin permisos - ejecuta: sudo chmod 666 /dev/usbtmc0")
        return
    
    print("✅ Dispositivo accesible")
    
    # Test directo
    test_usbtmc_raw()
    
    # Verificación física
    check_physical_status()
    
    # Test comandos alternativos
    test_alternative_commands()
    
    print("\n🔍 VERIFICACIÓN FINAL")
    print("=" * 30)
    print("¿Observaste ALGÚN cambio en el UTG932E durante los tests?")
    print("- ¿LED CH1 parpadeó o cambió?")
    print("- ¿Pantalla mostró cambios?")
    print("- ¿Símbolo de candado apareció/desapareció?")
    
    response = input("\n¿Hubo algún cambio visible? (s/n): ").lower()
    
    if response.startswith('s'):
        print("✅ Hay comunicación! Algunos comandos funcionan")
        print("💡 Necesitamos identificar el formato correcto")
    else:
        print("⚠️ Sin respuesta física - posibles causas:")
        print("  1. Generador en modo local (no remoto)")
        print("  2. Comandos SCPI incorrectos para este modelo")
        print("  3. Puerto USB solo para firmware updates")
        print("  4. Necesita activación manual del modo remoto")

if __name__ == "__main__":
    main()