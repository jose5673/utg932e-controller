#!/bin/bash
# Script para configurar UTG932E en Raspberry Pi 5

echo "🔧 Configurando UTG932E para Raspberry Pi 5..."

# Crear regla udev para permisos automáticos
echo "📝 Creando regla udev..."
sudo tee /etc/udev/rules.d/99-utg932e.rules > /dev/null << 'EOF'
# Regla para UTG932E - dar permisos automáticamente
SUBSYSTEM=="usbtmc", ATTRS{idVendor}=="6656", ATTRS{idProduct}=="0834", MODE="0666", GROUP="dialout"
SUBSYSTEM=="usb", ATTRS{idVendor}=="6656", ATTRS{idProduct}=="0834", MODE="0666", GROUP="dialout"
EOF

# Recargar reglas udev
echo "🔄 Recargando reglas udev..."
sudo udevadm control --reload-rules
sudo udevadm trigger

# Verificar que el dispositivo esté conectado
echo "🔍 Verificando conexión USB..."
if lsusb | grep -q "6656:0834"; then
    echo "✅ UTG932E detectado en USB"
else
    echo "❌ UTG932E no detectado. Verificar conexión física."
    exit 1
fi

# Verificar módulo usbtmc
echo "🔍 Verificando módulo USBTMC..."
if lsmod | grep -q usbtmc; then
    echo "✅ Módulo usbtmc cargado"
else
    echo "📦 Cargando módulo usbtmc..."
    sudo modprobe usbtmc
fi

# Verificar dispositivo usbtmc
echo "🔍 Verificando dispositivo USBTMC..."
if [ -e /dev/usbtmc0 ]; then
    echo "✅ Dispositivo /dev/usbtmc0 disponible"
    ls -la /dev/usbtmc0
else
    echo "❌ Dispositivo /dev/usbtmc0 no encontrado"
    echo "💡 Intenta desconectar y reconectar el UTG932E"
    exit 1
fi

echo "✅ Configuración completada"
echo ""
echo "💡 Ahora puedes usar:"
echo "   python3 utg932e_controller.py"
echo ""
echo "🔄 Si sigues teniendo problemas, desconecta y reconecta el UTG932E"