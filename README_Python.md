# CardCred - Adherir Cliente Manual (Python)

Aplicación de escritorio liviana para adherir clientes manualmente al sistema CardCred.

## 🚀 Características

- **Interfaz gráfica moderna** con tkinter
- **Aplicación liviana** (menos de 20MB compilada)
- **Compilación rápida** a ejecutable (.exe)
- **Validación en tiempo real** del CUIL
- **Consulta de múltiples tarjetas** (hasta 3)
- **Funcionalidad de copiado** al portapapeles
- **Manejo robusto de errores** y timeouts

## 📋 Funcionalidades

### ✅ Adherir Cliente
1. **Formulario con validación:**
   - CUIL: 11 dígitos (validación automática)
   - Nombre: Campo obligatorio

2. **Proceso automático:**
   - Obtiene token de API
   - Crea cliente en CardCred
   - Muestra URL de débito
   - Guarda datos para consultas posteriores

### ✅ Consultar Tarjetas
1. **Búsqueda automática** usando datos del cliente adherido
2. **Visualización completa:**
   - Contador de tarjetas encontradas
   - NUMERO TD (enmascarado)
   - VTO (vencimiento)
   - BANCO (nombre completo)
   - EMISOR (Visa, Mastercard, etc.)
   - TIPO (Débito/Crédito)
   - ESTADO (Activa/Inactiva)

## 🛠️ Instalación y Uso

### Opción 1: Ejecutar desde código
```bash
# Ejecutar directamente
python main.py

# O usar el batch helper
run_dev.bat
```

### Opción 2: Compilar a ejecutable
```bash
# Compilar a EXE
compilar_exe.bat
```

### Opción 3: Manual
```bash
# Instalar dependencias
pip install -r requirements.txt

# Compilar
pyinstaller --onefile --windowed --name "CardCred_Adherir_Manual" main.py
```

## 📁 Archivos del Proyecto

```
├── main.py              # Aplicación principal
├── requirements.txt     # Dependencias Python  
├── compilar_exe.bat     # Script para compilar
├── run_dev.bat          # Script para desarrollo
└── README_Python.md    # Esta documentación
```

## 🔧 Dependencias

- **requests**: Para llamadas a APIs REST
- **pyperclip**: Para funcionalidad de copiado
- **pyinstaller**: Para compilación a ejecutable
- **tkinter**: Interfaz gráfica (incluido en Python)

## 🌐 APIs Utilizadas

1. **Token API:** `https://pcicardcred.com.ar/api_gettoken`
   - Header: `clientid = 547D5BF8-DE80-433C-8A8F-49FFCADB4AB6`

2. **Alta Cliente API:** `https://pcicardcred.com.ar/api_alta_cliente`
   - Header: `token` (obtenido del paso anterior)
   - Body: Datos del cliente con valores fijos configurados

3. **Consulta Tarjetas API:** `https://pcicardcred.com.ar/api_gettarjetas`
   - Header: `token` (reutilizado)
   - Body: `cod_empresa` + `idcliente_cardcred`

## ⚙️ Configuración Técnica

### Datos Fijos Configurados:
- **cod_empresa:** 185919
- **ddn:** 11
- **celular:** 43489999
- **f_nac:** 1978-04-28
- **sexo:** F
- **idcliente:** Se genera automáticamente (substring CUIL posiciones 3-8)

### Características Técnicas:
- **Validación automática** de CUIL (solo números, máximo 11)
- **Threading** para no bloquear la UI durante las llamadas API
- **Timeout de 30 segundos** en todas las requests
- **Manejo robusto de errores** de conexión y API
- **Interfaz responsive** que se adapta al contenido

## 📊 Flujo de la Aplicación

```
Formulario → Validación → Token API → Alta Cliente → 
Mostrar URL → [Consultar Tarjetas] → Mostrar Tarjetas → Volver
```

## 🎯 Ventajas sobre Electron

- ✅ **Tamaño:** ~15MB vs ~100MB+
- ✅ **Velocidad:** Compilación en segundos vs minutos
- ✅ **Recursos:** Menor uso de RAM
- ✅ **Distribución:** Un solo archivo .exe
- ✅ **Dependencias:** Solo Python vs Node.js completo

## 🚀 Compilación Final

El comando de compilación genera un archivo **ejecutable único** (`CardCred_Adherir_Manual.exe`) que:
- No requiere Python instalado
- Incluye todas las dependencias
- Se puede distribuir directamente
- Funciona en cualquier Windows

**¡Ejecuta `compilar_exe.bat` y en pocos segundos tendrás tu ejecutable listo!**