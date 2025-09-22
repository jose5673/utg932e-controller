#!/usr/bin/env python3
"""
🔍 Diagnóstico completo UTG932E + Scope
Verifica estado físico y conexiones
"""

def check_utg932e_physical():
    """Guía para verificación física del UTG932E"""
    print("🔍 VERIFICACIÓN FÍSICA UTG932E")
    print("="*40)
    
    print("\n📱 En la pantalla del UTG932E, deberías ver:")
    print("   ✅ CH1: [ON] (no [OFF])")
    print("   ✅ SIN (onda sinusoidal)")
    print("   ✅ 1.000 kHz")
    print("   ✅ 3.30 Vpp")
    print("   ✅ NO debe haber un símbolo de candado 🔒")
    print("   ✅ LED verde/azul en CH1 OUTPUT debe estar encendido")
    
    print("\n🔌 Conexiones del UTG932E:")
    print("   1. Cable USB conectado a Raspberry Pi")
    print("   2. Alimentación 12V conectada")
    print("   3. Cable BNC desde CH1 OUT hacia CH1 del scope")
    
    return input("\n❓ ¿Ves todo esto correctamente? (s/n): ").lower().startswith('s')

def check_scope_connection():
    """Guía para verificar el scope"""
    print("\n🔬 VERIFICACIÓN OSCILOSCOPIO UTD2102CEX")
    print("="*45)
    
    print("📋 Configuración recomendada del scope:")
    print("   • Canal 1: ON")
    print("   • Acoplamiento: AC (para señales sin DC offset)")
    print("   • Escala horizontal: 500μs/div o 200μs/div")
    print("   • Escala vertical: 1V/div")
    print("   • Trigger: Auto o Normal")
    print("   • Trigger level: ~0V")
    
    print("\n🔗 Conexión física:")
    print("   • Cable BNC de CH1 OUT (UTG932E) → CH1 IN (scope)")
    print("   • Usa un cable BNC de 50Ω si es posible")
    print("   • Verifica que el cable no esté roto")
    
    print("\n🎯 Lo que deberías ver:")
    print("   • Onda sinusoidal limpia")
    print("   • Frecuencia: ~1kHz (período ≈ 1ms)")
    print("   • Amplitud: ~3.3V pico a pico")
    
    return input("\n❓ ¿Está todo configurado así? (s/n): ").lower().startswith('s')

def manual_utg932e_config():
    """Guía para configuración manual del UTG932E"""
    print("\n🔧 CONFIGURACIÓN MANUAL UTG932E")
    print("="*40)
    
    print("Si el control por USB no funciona 100%, configura manualmente:")
    print("\n1️⃣ Encender UTG932E")
    print("2️⃣ Presionar [CH1] para seleccionar canal 1")
    print("3️⃣ Presionar [WAVE] y seleccionar SINE")
    print("4️⃣ Usar perilla FREQ para ajustar a 1.000 kHz")
    print("5️⃣ Usar perilla AMPL para ajustar a 3.30 Vpp")
    print("6️⃣ Presionar [OUTPUT] para habilitar CH1")
    print("7️⃣ Verificar que LED de CH1 esté encendido")
    
    print("\n💡 IMPORTANTE:")
    print("   • Si hay candado 🔒, presiona [LOCAL] o [ESC]")
    print("   • Verifica que no esté en modo BURST o SWEEP")
    print("   • Impedancia de salida: 50Ω (por defecto)")
    
    return input("\n❓ ¿Configuraste manualmente? (s/n): ").lower().startswith('s')

def test_with_multimeter():
    """Guía para test con multímetro"""
    print("\n🔧 TEST CON MULTÍMETRO (si tienes uno)")
    print("="*45)
    
    print("📋 Para verificar que hay señal:")
    print("   1. Configurar multímetro en AC Voltage")
    print("   2. Conectar puntas al CH1 OUT del UTG932E")
    print("   3. Deberías leer ~1.1V AC RMS")
    print("      (3.3Vpp ÷ 2√2 ≈ 1.17V RMS)")
    
    print("\n⚠️  Si no hay señal:")
    print("   • Verificar que OUTPUT esté ON")
    print("   • Verificar cable BNC")
    print("   • Probar con CH2 como backup")

def create_test_script():
    """Crear script de test simple"""
    test_code = '''#!/usr/bin/env python3
# Test mínimo UTG932E
import os, time

try:
    device = open('/dev/usbtmc0', 'w+b', buffering=0)
    
    # Reset y configuración básica
    device.write(b'*RST\\n')
    time.sleep(2)
    
    device.write(b':SOUR1:FUNC SIN\\n')
    time.sleep(0.2)
    device.write(b':SOUR1:FREQ 1000\\n')
    time.sleep(0.2)
    device.write(b':SOUR1:VOLT 3.3\\n')
    time.sleep(0.2)
    device.write(b':OUTP1 ON\\n')
    time.sleep(0.2)
    
    print("✅ Comandos enviados al UTG932E")
    print("🔍 Verifica la pantalla y el scope")
    
    device.close()
    
except Exception as e:
    print(f"❌ Error: {e}")
'''
    
    with open('/home/jose/generador de ondas/test_simple.py', 'w') as f:
        f.write(test_code)
    
    print("📄 Script de test creado: test_simple.py")
    print("   Ejecuta: python3 test_simple.py")

def main():
    """Diagnóstico completo paso a paso"""
    print("🔍" + "="*60)
    print("   DIAGNÓSTICO COMPLETO UTG932E + SCOPE")
    print("   Resolución de problemas físicos")
    print("="*62)
    
    # Paso 1: UTG932E
    utg_ok = check_utg932e_physical()
    
    if not utg_ok:
        print("\n🔧 UTG932E necesita configuración...")
        manual_utg932e_config()
    
    # Paso 2: Scope
    scope_ok = check_scope_connection()
    
    if not scope_ok:
        print("\n⚠️ Revisar configuración del scope")
    
    # Paso 3: Test alternativo
    print("\n🧪 Test alternativo con multímetro:")
    test_with_multimeter()
    
    # Paso 4: Script simple
    print("\n📄 Creando script de test simple...")
    create_test_script()
    
    # Resumen final
    print("\n" + "="*60)
    print("🎯 RESUMEN DE ACCIONES:")
    print("1. ✅ Verificar pantalla UTG932E (sin candado, CH1 ON)")
    print("2. ✅ Configurar scope (AC, 500μs/div, 1V/div)")
    print("3. ✅ Verificar cable BNC UTG932E → Scope")
    print("4. 🔧 Si nada funciona: configuración manual UTG932E")
    print("5. 📄 Ejecutar: python3 test_simple.py")
    
    print("\n💡 PROBLEMAS COMUNES:")
    print("   • Candado: Presionar [LOCAL] en UTG932E")
    print("   • Cable roto: Probar otro cable BNC")
    print("   • Scope mal configurado: DC coupling o escala incorrecta")
    print("   • UTG932E en modo incorrecto: Reset manual")

if __name__ == "__main__":
    main()