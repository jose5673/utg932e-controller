#!/usr/bin/env python3
"""
Activador de modo remoto UTG932E
Intenta diferentes métodos para activar el control remoto
"""

import time
import os

def try_remote_activation():
    """Intenta activar modo remoto con diferentes comandos"""
    print("🔐 INTENTANDO ACTIVAR MODO REMOTO")
    print("=" * 40)
    
    try:
        device = open('/dev/usbtmc0', 'w+b', buffering=0)
        
        # Secuencia de activación
        activation_commands = [
            # Comandos estándar de activación remota
            "SYST:REM",           # System Remote
            "SYST:REMOTE",        # System Remote (alternativo)
            "*RST",               # Reset completo
            "SYST:LOCK OFF",      # Quitar lock
            "SYST:UNLOCK",        # Unlock alternativo
            
            # Comandos IEEE 488.2
            "*CLS",               # Clear status
            "*OPC",               # Operation complete
            "*WAI",               # Wait
            
            # Comandos específicos UTG
            "SYST:COMM:LOCK OFF", # Communication lock off
            "DISP:TEXT:CLEAR",    # Clear display text
            "SYST:ERROR?",        # Check errors
            
            # Intentar control directo
            "OUTP1:STATE ON",     # Salida con STATE
            "OUTP1:STAT ON",      # Salida con STAT
            "OUTPUT1:STATE ON",   # Formato alternativo
            
            # Comandos de configuración básica
            "SOUR1:FUNC SIN",
            "SOUR1:FREQ 1000",
            "SOUR1:VOLT 2.0",
            "OUTP1 ON",
            
            # Pausa y verificación
            "OUTP1 OFF",
            "OUTP1 ON",
        ]
        
        print("📤 Enviando secuencia de activación...")
        for i, cmd in enumerate(activation_commands):
            try:
                print(f"{i+1:2d}. {cmd}")
                device.write(f"{cmd}\n".encode())
                device.flush()
                
                # Pausa más larga para comandos críticos
                if cmd in ["*RST", "SYST:REM", "SYST:REMOTE"]:
                    time.sleep(2)
                else:
                    time.sleep(0.5)
                    
            except Exception as e:
                print(f"    ❌ Error: {e}")
        
        device.close()
        print("✅ Secuencia completada")
        
    except Exception as e:
        print(f"❌ Error: {e}")

def test_with_delays():
    """Test con delays largos entre comandos"""
    print("\n⏱️ TEST CON DELAYS LARGOS")
    print("=" * 30)
    
    try:
        device = open('/dev/usbtmc0', 'w+b', buffering=0)
        
        # Comandos básicos con delays largos
        slow_commands = [
            ("*RST", 3),          # Reset con 3 segundos
            ("*CLS", 1),          # Clear con 1 segundo
            ("SYST:REM", 2),      # Remote con 2 segundos
            ("OUTP1 OFF", 1),     # OFF
            ("OUTP1 ON", 1),      # ON
            ("OUTP1 OFF", 1),     # OFF otra vez
            ("SOUR1:FUNC SIN", 1),
            ("SOUR1:FREQ 500", 1),
            ("OUTP1 ON", 1),      # ON final
        ]
        
        for cmd, delay in slow_commands:
            print(f"📤 {cmd} (delay {delay}s)")
            device.write(f"{cmd}\n".encode())
            device.flush()
            time.sleep(delay)
        
        device.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

def check_manual_activation():
    """Instrucciones para activación manual"""
    print("\n🔧 ACTIVACIÓN MANUAL")
    print("=" * 25)
    print("Mientras ejecutamos comandos, intenta esto en el UTG932E:")
    print("1. Presiona botón [UTILITY] o [SYSTEM]")
    print("2. Busca opción 'Remote Control' o 'PC Control'")
    print("3. Actívala si está disponible")
    print("4. También prueba presionar [OUTPUT] manualmente")
    print("5. ¿Hay algún menú de configuración USB/PC?")
    print("\nPresiona ENTER para continuar...")
    input()

def verify_usb_mode():
    """Verificar si está en modo correcto USB"""
    print("\n🔍 VERIFICACIÓN MODO USB")
    print("=" * 30)
    
    # Verificar con dmesg
    os.system("dmesg | tail -20 | grep -i usb")
    print("\n¿Ves mensajes de USBTMC o TMC en la salida anterior?")
    
    # Verificar módulos
    print("\n📋 Módulos cargados:")
    os.system("lsmod | grep usbtmc")

def main():
    print("🔐 ACTIVADOR MODO REMOTO UTG932E")
    print("=" * 40)
    
    # Verificar acceso
    if not os.path.exists('/dev/usbtmc0'):
        print("❌ /dev/usbtmc0 no existe")
        return
    
    print("📱 OBSERVA EL UTG932E durante todo el proceso")
    print("   ¿Aparece 'RMT' o símbolo de PC en pantalla?")
    print("   ¿El LED CH1 parpadea o cambia?")
    print("   ¿Los valores en pantalla cambian?")
    print()
    
    # Activación remota
    try_remote_activation()
    
    print("\n🔍 ¿Viste algún cambio? Si no, presiona ENTER para continuar...")
    input()
    
    # Activación manual
    check_manual_activation()
    
    # Test lento
    test_with_delays()
    
    print("\n🔍 ¿Ahora hay respuesta? Si no, presiona ENTER...")
    input()
    
    # Verificar USB
    verify_usb_mode()
    
    print("\n📋 RESUMEN:")
    print("Si no hay respuesta aún, las opciones son:")
    print("1. El UTG932E necesita activación manual específica")
    print("2. El modelo requiere comandos SCPI diferentes") 
    print("3. El USB es solo para firmware, no control")
    print("4. Necesita drivers específicos en Windows")
    
    response = input("\n¿Quieres intentar un último test con comandos hexadecimales? (s/n): ")
    
    if response.lower().startswith('s'):
        print("Enviando comandos en formato hex...")
        try:
            device = open('/dev/usbtmc0', 'wb', buffering=0)
            # Comandos básicos en hex
            hex_commands = [
                b'\x2A\x52\x53\x54\x0A',      # *RST\n
                b'\x4F\x55\x54\x50\x31\x20\x4F\x4E\x0A',  # OUTP1 ON\n
            ]
            
            for hex_cmd in hex_commands:
                device.write(hex_cmd)
                device.flush()
                time.sleep(1)
            
            device.close()
            print("✅ Comandos hex enviados")
            
        except Exception as e:
            print(f"❌ Error hex: {e}")

if __name__ == "__main__":
    main()