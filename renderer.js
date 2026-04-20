// Configuración de las APIs
const API_CONFIG = {
    TOKEN_URL: 'https://pcicardcred.com.ar/api_gettoken',
    CLIENT_URL: 'https://pcicardcred.com.ar/api_alta_cliente',
    CARDS_URL: 'https://pcicardcred.com.ar/api_gettarjetas',
    CLIENT_ID: '547D5BF8-DE80-433C-8A8F-49FFCADB4AB6',
    COD_EMPRESA: '185919'
};

// Variables globales para guardar datos de sesión
let currentToken = null;
let clienteCardcred = null;

// Elementos del DOM
const form = document.getElementById('clientForm');
const submitBtn = document.getElementById('submitBtn');
const loadingDiv = document.getElementById('loading');
const resultDiv = document.getElementById('result');
const errorDiv = document.getElementById('error');
const urlDebitoInput = document.getElementById('urlDebito');
const copyBtn = document.getElementById('copyBtn');
const newClientBtn = document.getElementById('newClientBtn');
const retryBtn = document.getElementById('retryBtn');
const errorMessage = document.getElementById('errorMessage');
const consultarTarjetasBtn = document.getElementById('consultarTarjetasBtn');
const cardsDiv = document.getElementById('cards');
const cardsResult = document.getElementById('cardsResult');
const cardsError = document.getElementById('cardsError');
const cardsErrorMessage = document.getElementById('cardsErrorMessage');
const cardsLoading = document.getElementById('cardsLoading');
const backToResultBtn = document.getElementById('backToResultBtn');
const retryCardsBtn = document.getElementById('retryCardsBtn');
const backToResultFromErrorBtn = document.getElementById('backToResultFromErrorBtn');

// Función para mostrar/ocultar secciones
function showSection(section) {
    document.querySelectorAll('.form-container, .loading, .result, .error, .cards').forEach(el => {
        el.classList.add('hidden');
    });
    section.classList.remove('hidden');
}

// Función para mostrar/ocultar secciones de tarjetas
function showCardsSection(section) {
    document.querySelectorAll('.cards-loading, .cards-result, .cards-error').forEach(el => {
        el.classList.add('hidden');
    });
    if (section) {
        section.classList.remove('hidden');
    }
}

// Función para obtener token
async function getToken() {
    try {
        const response = await fetch(API_CONFIG.TOKEN_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'clientid': API_CONFIG.CLIENT_ID
            }
        });

        if (!response.ok) {
            throw new Error(`Error en la respuesta del servidor: ${response.status}`);
        }

        const data = await response.json();
        
        if (data.request && data.request.length > 0 && data.request[0].token) {
            return data.request[0].token;
        } else {
            throw new Error('No se recibió un token válido del servidor');
        }
    } catch (error) {
        console.error('Error obteniendo token:', error);
        throw new Error(`Error obteniendo token: ${error.message}`);
    }
}

// Función para crear cliente
async function createClient(token, cuil, nombre) {
    try {
        // Extraer idcliente (substring del CUIL, posiciones 3-8)
        const idcliente = cuil.substring(2, 10); // substring(2, 10) para obtener 8 caracteres desde posición 3

        const clientData = {
            cod_empresa: API_CONFIG.COD_EMPRESA,
            cuil: cuil,
            idcliente: idcliente,
            nombre: nombre,
            ddn: "11",
            celular: "43489999",
            f_nac: "1978-04-28",
            sexo: "F"
        };

        const response = await fetch(API_CONFIG.CLIENT_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'token': token
            },
            body: JSON.stringify(clientData)
        });

        if (!response.ok) {
            throw new Error(`Error en la respuesta del servidor: ${response.status}`);
        }

        const data = await response.json();
        
        if (data.request && data.request.length > 0 && data.request[0].url_debito) {
            return data.request[0];
        } else {
            throw new Error('No se recibió una respuesta válida del servidor');
        }
    } catch (error) {
        console.error('Error creando cliente:', error);
        throw new Error(`Error creando cliente: ${error.message}`);
    }
}

// Función para procesar el formulario
async function processForm(cuil, nombre) {
    try {
        showSection(loadingDiv);
        
        // Paso 1: Obtener token
        currentToken = await getToken();
        console.log('Token obtenido:', currentToken);
        
        // Paso 2: Crear cliente
        const clientResult = await createClient(currentToken, cuil, nombre);
        console.log('Cliente creado:', clientResult);
        
        // Guardar el cliente_cardcred para consultas posteriores
        clienteCardcred = clientResult.cliente_cardcred;
        console.log('Cliente CardCred ID:', clienteCardcred);
        
        // Mostrar resultado
        urlDebitoInput.value = clientResult.url_debito;
        showSection(resultDiv);
        
    } catch (error) {
        console.error('Error en el proceso:', error);
        errorMessage.textContent = error.message;
        showSection(errorDiv);
    }
}

// Función para validar CUIL
function validateCUIL(cuil) {
    // Verificar que sea un número de 11 dígitos
    if (!/^[0-9]{11}$/.test(cuil)) {
        return false;
    }
    return true;
}

// Función para consultar tarjetas
async function getTarjetas() {
    try {
        if (!currentToken) {
            throw new Error('No hay token disponible. Primero debe adherir un cliente.');
        }
        
        if (!clienteCardcred) {
            throw new Error('No hay cliente CardCred disponible. Primero debe adherir un cliente.');
        }

        const requestData = {
            cod_empresa: API_CONFIG.COD_EMPRESA,
            idcliente_cardcred: clienteCardcred.toString()
        };

        const response = await fetch(API_CONFIG.CARDS_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'token': currentToken
            },
            body: JSON.stringify(requestData)
        });

        if (!response.ok) {
            throw new Error(`Error en la respuesta del servidor: ${response.status}`);
        }

        const data = await response.json();
        
        if (data.request && data.request.length > 0) {
            return data.request;
        } else {
            throw new Error('No se encontraron tarjetas para este cliente');
        }
    } catch (error) {
        console.error('Error consultando tarjetas:', error);
        throw new Error(`Error consultando tarjetas: ${error.message}`);
    }
}

// Función para mostrar tarjetas
function displayCards(cards) {
    const cardsContainer = document.getElementById('cardsContainer');
    cardsContainer.innerHTML = '';
    
    // Agregar título con contador
    const titleElement = document.createElement('div');
    titleElement.className = 'cards-title';
    titleElement.innerHTML = `
        <h4>Tarjetas encontradas: ${cards.length}</h4>
    `;
    cardsContainer.appendChild(titleElement);
    
    cards.forEach((card, index) => {
        const cardElement = document.createElement('div');
        cardElement.className = 'card-item';
        cardElement.innerHTML = `
            <div class="card-header">
                <span class="card-number">Tarjeta ${index + 1}</span>
                <span class="card-status ${card.ACTIVA === 'SI' ? 'active' : 'inactive'}">${card.ACTIVA === 'SI' ? 'ACTIVA' : 'INACTIVA'}</span>
            </div>
            <div class="card-info">
                <div class="card-field">
                    <label>NUMERO TD:</label>
                    <span>${card.NUMERO}</span>
                </div>
                <div class="card-field">
                    <label>VTO:</label>
                    <span>${card.VTO}</span>
                </div>
                <div class="card-field">
                    <label>BANCO:</label>
                    <span>${card.BANCO}</span>
                </div>
                <div class="card-field">
                    <label>EMISOR:</label>
                    <span>${card.EMISOR}</span>
                </div>
                <div class="card-field">
                    <label>TIPO:</label>
                    <span>${card.TIPO === 'D' ? 'DÉBITO' : card.TIPO === 'C' ? 'CRÉDITO' : card.TIPO}</span>
                </div>
            </div>
        `;
        cardsContainer.appendChild(cardElement);
    });
}

// Event Listeners
form.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const cuil = document.getElementById('cuil').value.trim();
    const nombre = document.getElementById('nombre').value.trim();
    
    // Validaciones
    if (!cuil || !nombre) {
        alert('Por favor complete todos los campos');
        return;
    }
    
    if (!validateCUIL(cuil)) {
        alert('El CUIL debe tener exactamente 11 dígitos');
        return;
    }
    
    // Procesar formulario
    await processForm(cuil, nombre);
});

copyBtn.addEventListener('click', async () => {
    try {
        const url = urlDebitoInput.value;
        await window.electronAPI.copyToClipboard(url);
        
        // Cambiar temporalmente el texto del botón
        const originalText = copyBtn.textContent;
        copyBtn.textContent = '✓';
        copyBtn.style.background = '#28a745';
        
        setTimeout(() => {
            copyBtn.textContent = originalText;
            copyBtn.style.background = '#28a745';
        }, 1000);
        
    } catch (error) {
        console.error('Error copiando al portapapeles:', error);
        alert('Error al copiar la URL');
    }
});

newClientBtn.addEventListener('click', () => {
    // Limpiar formulario y datos
    form.reset();
    currentToken = null;
    clienteCardcred = null;
    showSection(document.querySelector('.form-container'));
});

consultarTarjetasBtn.addEventListener('click', async () => {
    try {
        showCardsSection(cardsLoading);
        
        const cards = await getTarjetas();
        console.log('Tarjetas obtenidas:', cards);
        
        displayCards(cards);
        showCardsSection(cardsResult);
        
    } catch (error) {
        console.error('Error consultando tarjetas:', error);
        cardsErrorMessage.textContent = error.message;
        showCardsSection(cardsError);
    }
});

// Event listeners para botones de tarjetas
backToResultBtn.addEventListener('click', () => {
    showSection(resultDiv);
});

retryCardsBtn.addEventListener('click', async () => {
    try {
        showCardsSection(cardsLoading);
        
        const cards = await getTarjetas();
        console.log('Tarjetas obtenidas:', cards);
        
        displayCards(cards);
        showCardsSection(cardsResult);
        
    } catch (error) {
        console.error('Error consultando tarjetas:', error);
        cardsErrorMessage.textContent = error.message;
        showCardsSection(cardsError);
    }
});

backToResultFromErrorBtn.addEventListener('click', () => {
    showSection(resultDiv);
});

retryBtn.addEventListener('click', () => {
    showSection(document.querySelector('.form-container'));
});

// Validación en tiempo real del CUIL
document.getElementById('cuil').addEventListener('input', (e) => {
    // Solo permitir números
    e.target.value = e.target.value.replace(/[^0-9]/g, '');
    
    // Limitar a 11 dígitos
    if (e.target.value.length > 11) {
        e.target.value = e.target.value.substring(0, 11);
    }
});
});