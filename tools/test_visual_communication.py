#!/usr/bin/env python3
"""
Test de Comunicación UTG932E - Verificación Visual
Test específico para confirmar si hay comunicación real
"""

import time
import os

def test_output_toggle():
    """Test específico para verificar si el toggle de salida funciona"""
    print("🔌 TEST DE SALIDA ON/OFF")
    print("=" * 30)
    print("Este test alternará la salida repetidamente")
    print("OBSERVA el UTG932E:")
    print("• ¿El LED de CH1 se enciende/apaga?")
    print("• ¿Cambia 'CH1: ON' a 'CH1: OFF' en pantalla?")
    print("• ¿Hay algún indicador visual?")
    print()
    
    try:
        device = open('/dev/usbtmc0', 'wb', buffering=0)
        
        # Secuencia clara de ON/OFF repetida
        for cycle in range(5):
            print(f"🔄 Ciclo {cycle + 1}/5:")
            
            # ON
            print("   📤 OUTP1 ON")
            device.write(b'OUTP1 ON\n')
            device.flush()
            time.sleep(2)  # 2 segundos para observar
            
            # OFF  
            print("   📤 OUTP1 OFF")
            device.write(b'OUTP1 OFF\n')
            device.flush()
            time.sleep(2)  # 2 segundos para observar
            
            print("   ⏰ Pausa para observación...")
            time.sleep(1)
        
        # Dejar en ON al final
        print("🔚 Final: OUTP1 ON")
        device.write(b'OUTP1 ON\n')
        device.flush()
        
        device.close()
        print("✅ Test completado")
        
    except Exception as e:
        print(f"❌ Error: {e}")

def test_frequency_sweep():
    """Test de barrido de frecuencia visible"""
    print("\n📐 TEST DE BARRIDO DE FRECUENCIA")
    print("=" * 35)
    print("Cambiando frecuencia de 100Hz a 10kHz")
    print("OBSERVA si cambian los valores en la pantalla del UTG932E")
    print()
    
    try:
        device = open('/dev/usbtmc0', 'wb', buffering=0)
        
        # Habilitar salida primero
        device.write(b'OUTP1 ON\n')
        device.flush()
        time.sleep(1)
        
        frequencies = [100, 500, 1000, 2000, 5000, 10000]
        
        for freq in frequencies:
            print(f"📡 Configurando {freq} Hz...")
            cmd = f'SOUR1:FREQ {freq}\n'.encode()
            device.write(cmd)
            device.flush()
            time.sleep(3)  # 3 segundos para ver el cambio
            
        device.close()
        print("✅ Barrido completado")
        
    except Exception as e:
        print(f"❌ Error: {e}")

def test_waveform_change():
    """Test de cambio de forma de onda"""
    print("\n🌊 TEST DE FORMAS DE ONDA")
    print("=" * 25)
    print("Cambiando entre SIN, SQU, TRI, RAMP")
    print("OBSERVA si cambia el tipo de onda en pantalla")
    print()
    
    try:
        device = open('/dev/usbtmc0', 'wb', buffering=0)
        
        # Configurar frecuencia fija
        device.write(b'SOUR1:FREQ 1000\n')
        device.flush()
        device.write(b'OUTP1 ON\n')
        device.flush()
        time.sleep(1)
        
        waveforms = ['SIN', 'SQU', 'TRI', 'RAMP']
        
        for wave in waveforms:
            print(f"🎵 Configurando {wave}...")
            cmd = f'SOUR1:FUNC {wave}\n'.encode()
            device.write(cmd)
            device.flush()
            time.sleep(4)  # 4 segundos para ver el cambio
            
        device.close()
        print("✅ Test formas de onda completado")
        
    except Exception as e:
        print(f"❌ Error: {e}")

def monitor_usb_activity():
    """Monitorear actividad USB"""
    print("\n📊 MONITOREO USB")
    print("=" * 20)
    print("Ejecutando comando mientras monitoreamos USB...")
    
    # Lanzar monitoreo en background
    os.system("sudo usbmon -i 3 -f 0x01 > /tmp/usb_monitor.log 2>&1 &")
    
    try:
        device = open('/dev/usbtmc0', 'wb', buffering=0)
        
        # Comandos simples
        device.write(b'*IDN?\n')
        device.flush()
        time.sleep(1)
        
        device.write(b'OUTP1 ON\n')
        device.flush()
        time.sleep(1)
        
        device.write(b'OUTP1 OFF\n')
        device.flush()
        time.sleep(1)
        
        device.close()
        
    except Exception as e:
        print(f"Error en monitoreo: {e}")
    
    # Parar monitoreo
    os.system("sudo pkill usbmon")
    
    # Mostrar log si existe
    if os.path.exists('/tmp/usb_monitor.log'):
        print("📋 Actividad USB detectada:")
        os.system("tail -20 /tmp/usb_monitor.log")

def main():
    print("🧪 TEST COMPLETO DE COMUNICACIÓN UTG932E")
    print("=" * 45)
    print("Este test está diseñado para verificar visualmente")
    print("si hay comunicación real con el UTG932E")
    print()
    
    # Verificar acceso
    if not os.path.exists('/dev/usbtmc0'):
        print("❌ /dev/usbtmc0 no existe")
        return
    
    if not os.access('/dev/usbtmc0', os.R_OK | os.W_OK):
        print("❌ Sin permisos para /dev/usbtmc0")
        return
    
    print("📱 IMPORTANTE: Mantén la vista en el UTG932E durante todo el test")
    print("🔍 Específicamente observa:")
    print("   • LED del CH1 (debe parpadear)")
    print("   • Valores en pantalla (frecuencia, tipo de onda)")
    print("   • Estado 'CH1: ON/OFF'")
    print("   • Cualquier indicador de comunicación")
    print()
    
    input("Presiona ENTER cuando estés listo para comenzar...")
    
    # Tests secuenciales
    test_output_toggle()
    
    input("\n¿Viste cambios en el LED o pantalla? Presiona ENTER para continuar...")
    
    test_frequency_sweep()
    
    input("\n¿Cambiaron los valores de frecuencia? Presiona ENTER para continuar...")
    
    test_waveform_change()
    
    input("\n¿Cambió el tipo de onda mostrado? Presiona ENTER para finalizar...")
    
    print("\n📋 EVALUACIÓN FINAL")
    print("=" * 20)
    
    response = input("¿Observaste ALGÚN cambio visual en el UTG932E? (s/n): ").lower()
    
    if response.startswith('s'):
        print("🎉 ¡EXCELENTE! Hay comunicación funcionando")
        print("El UTG932E está respondiendo a los comandos")
        print("✅ La conexión en el nuevo puerto USB es exitosa")
        
        verify = input("¿Los cambios coincidían con los comandos enviados? (s/n): ").lower()
        if verify.startswith('s'):
            print("✅ Comunicación SCPI totalmente funcional")
            print("💡 El problema anterior era del puerto USB")
        else:
            print("⚠️ Hay comunicación pero posible desfase")
            print("💡 Puede necesitar ajustes en timing o comandos")
    else:
        print("❌ Sin respuesta visual confirmada")
        print("🔍 Posibles causas:")
        print("   1. UTG932E en modo Local (no Remote)")
        print("   2. Comandos SCPI incorrectos")
        print("   3. Necesita activación manual de modo PC")
        print("   4. Problema de compatibilidad del modelo")

if __name__ == "__main__":
    main()