# CardCred - Adherir Cliente Manual

Aplicación de escritorio para adherir clientes manualmente al sistema CardCred.

## Características

- Formulario simple con validación de CUIL y Nombre
- Conexión automática a las APIs de CardCred
- Consulta de tarjetas del cliente (hasta 3 tarjetas)
- Visualización detallada de información de tarjetas
- Interfaz moderna y fácil de usar
- Función de copiado de URL de débito
- Manejo de errores y estados de carga

## Instalación y Configuración

### Requisitos
- Node.js (versión 16 o superior)
- NPM

### Pasos para instalar

1. **Instalar dependencias:**
   ```bash
   npm install
   ```

2. **Ejecutar en modo desarrollo:**
   ```bash
   npm start
   ```

3. **Compilar para Windows:**
   ```bash
   npm run build-win
   ```

## Uso

1. **Llenar el formulario:**
   - **CUIL:** Ingrese el CUIL de 11 dígitos (solo números)
   - **NOMBRE:** Ingrese el nombre completo del cliente

2. **Adherir Cliente:**
   - Haga clic en "Adherir Cliente"
   - La aplicación se conectará automáticamente a las APIs
   - Se mostrará la URL de débito generada

3. **Copiar URL:**
   - Use el botón 📋 para copiar la URL al portapapeles
   - La URL estará lista para usar

4. **Consultar Tarjetas:**
   - Haga clic en "Consultar Tarjetas" después de adherir un cliente
   - Se mostrarán todas las tarjetas del cliente (hasta 3)
   - Información mostrada: NUMERO TD, VTO, BANCO, EMISOR, TIPO, ESTADO

## Estructura de Archivos

```
├── main.js          # Proceso principal de Electron
├── preload.js       # Script de seguridad para IPC
├── index.html       # Interfaz de usuario
├── styles.css       # Estilos de la aplicación
├── renderer.js      # Lógica del frontend y APIs
├── package.json     # Configuración del proyecto
└── README.md        # Este archivo
```

## APIs Utilizadas

1. **Token API:** `https://pcicardcred.com.ar/api_gettoken`
   - Header: `clientid = 547D5BF8-DE80-433C-8A8F-49FFCADB4AB6`

2. **Alta Cliente API:** `https://pcicardcred.com.ar/api_alta_cliente`
   - Header: `token` (obtenido del paso anterior)

3. **Consulta Tarjetas API:** `https://pcicardcred.com.ar/api_gettarjetas`
   - Header: `token` (reutilizado del primer paso)
   - Body: `cod_empresa` + `idcliente_cardcred` (obtenido del alta cliente)

## Datos Fijos

Los siguientes datos están configurados como valores fijos en la aplicación:

- **cod_empresa:** 185919
- **ddn:** 11
- **celular:** 43489999
- **f_nac:** 1978-04-28
- **sexo:** F
- **idcliente:** Se genera automáticamente como substring del CUIL (posiciones 3-8)

## Compilación

El proyecto incluye configuración para generar un ejecutable de Windows:

```bash
npm run build-win
```

Esto creará un instalador en la carpeta `dist/`.

## Notas Técnicas

- La aplicación valida que el CUIL tenga exactamente 11 dígitos
- Se maneja automáticamente la obtención del token y la creación del cliente
- Se guarda el `cliente_cardcred` ID para consultas posteriores
- La consulta de tarjetas puede devolver hasta 3 registros
- Cada tarjeta muestra: NUMERO TD, VTO, BANCO, EMISOR, TIPO (D/C), ESTADO (ACTIVA/INACTIVA)
- La interfaz muestra estados de carga y manejo de errores
- La función de copiado utiliza la API del sistema operativo
- El token se reutiliza para la consulta de tarjetas