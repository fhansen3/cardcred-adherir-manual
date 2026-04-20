import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import requests
import json
import re
import pyperclip
import threading
from tkinter import font
import logging
import os
from datetime import datetime

class CardCredApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CardCred - Adherir Cliente Manual")
        self.root.geometry("600x500")
        self.root.resizable(False, False)
        
        # Configurar logging
        self.setup_logging()
        self.logger.info("=== INICIANDO APLICACION CARDCRED ===")
        self.logger.info(f"Timestamp: {datetime.now()}")
        
        # Configuración de APIs
        self.API_CONFIG = {
            'TOKEN_URL': 'https://pcicardcred.com.ar/api_gettoken',
            'CLIENT_URL': 'https://pcicardcred.com.ar/api_alta_cliente',
            'CARDS_URL': 'https://pcicardcred.com.ar/api_gettarjetas',
            'CLIENT_ID': '547D5BF8-DE80-433C-8A8F-49FFCADB4AB6',
            'COD_EMPRESA': '185919'
        }
        
        # Variables globales
        self.current_token = None
        self.cliente_cardcred = None
        
        self.logger.info("Configuración inicial completada")
        self.setup_ui()
        self.logger.info("Interfaz de usuario configurada")
    
    def setup_logging(self):
        """Configurar el sistema de logging"""
        try:
            # Crear directorio de logs si no existe
            if not os.path.exists('logs'):
                os.makedirs('logs')
            
            # Configurar logging
            log_filename = f"logs/cardcred_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
            
            logging.basicConfig(
                level=logging.DEBUG,
                format='%(asctime)s - %(levelname)s - %(message)s',
                handlers=[
                    logging.FileHandler(log_filename, encoding='utf-8'),
                    logging.StreamHandler()  # También mostrar en consola
                ]
            )
            
            self.logger = logging.getLogger(__name__)
            self.logger.info(f"Sistema de logging iniciado. Archivo: {log_filename}")
            
        except Exception as e:
            # Si falla el logging, crear uno básico
            logging.basicConfig(level=logging.DEBUG)
            self.logger = logging.getLogger(__name__)
            self.logger.error(f"Error configurando logging avanzado: {e}")
        
    def setup_ui(self):
        # Estilo
        style = ttk.Style()
        style.theme_use('clam')
        
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Título
        title_font = font.Font(family="Arial", size=16, weight="bold")
        title_label = ttk.Label(main_frame, text="CardCred", font=title_font)
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 5))
        
        subtitle_label = ttk.Label(main_frame, text="Adherir Cliente Manual")
        subtitle_label.grid(row=1, column=0, columnspan=2, pady=(0, 20))
        
        # Frame del formulario
        form_frame = ttk.LabelFrame(main_frame, text="Datos del Cliente", padding="15")
        form_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 20))
        
        # CUIL
        ttk.Label(form_frame, text="CUIL:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.cuil_var = tk.StringVar()
        self.cuil_entry = ttk.Entry(form_frame, textvariable=self.cuil_var, width=20)
        self.cuil_entry.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        self.cuil_entry.bind('<KeyRelease>', self.validate_cuil)
        
        cuil_help = ttk.Label(form_frame, text="Ingrese 11 dígitos sin guiones", font=("Arial", 8))
        cuil_help.grid(row=2, column=0, sticky=tk.W, pady=(0, 15))
        
        # Nombre
        ttk.Label(form_frame, text="NOMBRE:").grid(row=3, column=0, sticky=tk.W, pady=(0, 5))
        self.nombre_var = tk.StringVar()
        self.nombre_entry = ttk.Entry(form_frame, textvariable=self.nombre_var, width=40)
        self.nombre_entry.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        # Botón adherir
        self.adherir_btn = ttk.Button(form_frame, text="Adherir Cliente", command=self.adherir_cliente)
        self.adherir_btn.grid(row=5, column=0, pady=10)
        
        # Frame de resultado
        self.result_frame = ttk.LabelFrame(main_frame, text="Resultado", padding="15")
        self.result_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        self.result_frame.grid_remove()  # Oculto inicialmente
        
        # URL de débito
        ttk.Label(self.result_frame, text="URL de Débito:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        
        url_frame = ttk.Frame(self.result_frame)
        url_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        self.url_var = tk.StringVar()
        self.url_entry = ttk.Entry(url_frame, textvariable=self.url_var, state='readonly', width=50)
        self.url_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        self.copy_btn = ttk.Button(url_frame, text="📋 Copiar", command=self.copy_url)
        self.copy_btn.grid(row=0, column=1)
        
        # Botones de acción
        buttons_frame = ttk.Frame(self.result_frame)
        buttons_frame.grid(row=2, column=0, pady=10)
        
        self.consultar_btn = ttk.Button(buttons_frame, text="Consultar Tarjetas", command=self.consultar_tarjetas)
        self.consultar_btn.grid(row=0, column=0, padx=(0, 10))
        
        self.nuevo_btn = ttk.Button(buttons_frame, text="Nuevo Cliente", command=self.nuevo_cliente)
        self.nuevo_btn.grid(row=0, column=1)
        
        # Frame de tarjetas
        self.cards_frame = ttk.LabelFrame(main_frame, text="Tarjetas del Cliente", padding="15")
        self.cards_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        self.cards_frame.grid_remove()  # Oculto inicialmente
        
        # Área de texto para mostrar tarjetas
        self.cards_text = scrolledtext.ScrolledText(self.cards_frame, height=8, width=70, state='disabled')
        self.cards_text.grid(row=0, column=0, columnspan=2, pady=(0, 10))
        
        self.volver_btn = ttk.Button(self.cards_frame, text="Volver a Resultado", command=self.volver_resultado)
        self.volver_btn.grid(row=1, column=0, pady=5)
        
        # Configurar el grid para que se expanda
        main_frame.columnconfigure(0, weight=1)
        form_frame.columnconfigure(0, weight=1)
        self.result_frame.columnconfigure(0, weight=1)
        url_frame.columnconfigure(0, weight=1)
        self.cards_frame.columnconfigure(0, weight=1)
    
    def validate_cuil(self, event):
        # Solo permitir números y limitar a 11 dígitos
        value = self.cuil_var.get()
        filtered_value = re.sub(r'[^0-9]', '', value)[:11]
        if filtered_value != value:
            self.cuil_var.set(filtered_value)
    
    def show_loading(self, message="Procesando..."):
        self.adherir_btn.config(text=message, state='disabled')
        self.root.update()
    
    def hide_loading(self):
        self.adherir_btn.config(text="Adherir Cliente", state='normal')
        self.root.update()
    
    def get_token(self):
        self.logger.info("=== INICIANDO OBTENCIÓN DE TOKEN ===")
        try:
            self.logger.info(f"URL: {self.API_CONFIG['TOKEN_URL']}")
            self.logger.info(f"Client ID: {self.API_CONFIG['CLIENT_ID']}")
            
            headers = {
                'Content-Type': 'application/json',
                'clientid': self.API_CONFIG['CLIENT_ID']
            }
            self.logger.debug(f"Headers: {headers}")
            
            self.logger.info("Enviando request POST...")
            response = requests.post(
                self.API_CONFIG['TOKEN_URL'],
                headers=headers,
                timeout=30
            )
            
            self.logger.info(f"Status Code recibido: {response.status_code}")
            self.logger.debug(f"Headers de respuesta: {dict(response.headers)}")
            
            if not response.ok:
                self.logger.error(f"Error HTTP: {response.status_code}")
                self.logger.error(f"Contenido de error: {response.text}")
                raise Exception(f"Error en la respuesta del servidor: {response.status_code}")
            
            self.logger.info("Parseando respuesta JSON...")
            data = response.json()
            self.logger.debug(f"Respuesta completa: {json.dumps(data, indent=2)}")
            
            if data.get('request') and len(data['request']) > 0 and data['request'][0].get('token'):
                token = data['request'][0]['token']
                self.logger.info(f"Token obtenido exitosamente: {token[:10]}...")
                return token
            else:
                self.logger.error("Estructura de respuesta inválida")
                self.logger.error(f"Data recibida: {data}")
                raise Exception('No se recibió un token válido del servidor')
                
        except requests.exceptions.Timeout as e:
            self.logger.error(f"Timeout en request: {str(e)}")
            raise Exception(f"Timeout de conexión (30s): {str(e)}")
        except requests.exceptions.ConnectionError as e:
            self.logger.error(f"Error de conexión: {str(e)}")
            raise Exception(f"Error de conexión: {str(e)}")
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error de request: {str(e)}")
            raise Exception(f"Error de conexión: {str(e)}")
        except json.JSONDecodeError as e:
            self.logger.error(f"Error parseando JSON: {str(e)}")
            self.logger.error(f"Contenido recibido: {response.text}")
            raise Exception(f"Error parseando respuesta JSON: {str(e)}")
        except Exception as e:
            self.logger.error(f"Error no controlado en get_token: {str(e)}")
            raise Exception(f"Error obteniendo token: {str(e)}")
    
    def create_client(self, token, cuil, nombre):
        self.logger.info("=== INICIANDO CREACIÓN DE CLIENTE ===")
        try:
            # Extraer idcliente (substring del CUIL, posiciones 3-8)
            idcliente = cuil[2:10]  # substring(2, 10) para obtener 8 caracteres desde posición 3
            self.logger.info(f"CUIL: {cuil}")
            self.logger.info(f"ID Cliente generado: {idcliente}")
            self.logger.info(f"Nombre: {nombre}")
            
            client_data = {
                "cod_empresa": self.API_CONFIG['COD_EMPRESA'],
                "cuil": cuil,
                "idcliente": idcliente,
                "nombre": nombre,
                "ddn": "11",
                "celular": "43489999",
                "f_nac": "1978-04-28",
                "sexo": "F"
            }
            
            self.logger.debug(f"Datos del cliente: {json.dumps(client_data, indent=2)}")
            self.logger.info(f"URL: {self.API_CONFIG['CLIENT_URL']}")
            self.logger.info(f"Token: {token[:10]}...")
            
            headers = {
                'Content-Type': 'application/json',
                'token': token
            }
            self.logger.debug(f"Headers: {headers}")
            
            self.logger.info("Enviando request POST para crear cliente...")
            response = requests.post(
                self.API_CONFIG['CLIENT_URL'],
                headers=headers,
                json=client_data,
                timeout=30
            )
            
            self.logger.info(f"Status Code recibido: {response.status_code}")
            self.logger.debug(f"Headers de respuesta: {dict(response.headers)}")
            
            if not response.ok:
                self.logger.error(f"Error HTTP: {response.status_code}")
                self.logger.error(f"Contenido de error: {response.text}")
                raise Exception(f"Error en la respuesta del servidor: {response.status_code}")
            
            self.logger.info("Parseando respuesta JSON...")
            data = response.json()
            self.logger.debug(f"Respuesta completa: {json.dumps(data, indent=2)}")
            
            if data.get('request') and len(data['request']) > 0 and data['request'][0].get('url_debito'):
                result = data['request'][0]
                self.logger.info(f"Cliente creado exitosamente!")
                self.logger.info(f"Cliente CardCred ID: {result.get('cliente_cardcred')}")
                self.logger.info(f"URL Débito: {result.get('url_debito')}")
                return result
            else:
                self.logger.error("Estructura de respuesta inválida")
                self.logger.error(f"Data recibida: {data}")
                raise Exception('No se recibió una respuesta válida del servidor')
                
        except requests.exceptions.Timeout as e:
            self.logger.error(f"Timeout en request: {str(e)}")
            raise Exception(f"Timeout de conexión (30s): {str(e)}")
        except requests.exceptions.ConnectionError as e:
            self.logger.error(f"Error de conexión: {str(e)}")
            raise Exception(f"Error de conexión: {str(e)}")
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error de request: {str(e)}")
            raise Exception(f"Error de conexión: {str(e)}")
        except json.JSONDecodeError as e:
            self.logger.error(f"Error parseando JSON: {str(e)}")
            self.logger.error(f"Contenido recibido: {response.text}")
            raise Exception(f"Error parseando respuesta JSON: {str(e)}")
        except Exception as e:
            self.logger.error(f"Error no controlado en create_client: {str(e)}")
            raise Exception(f"Error creando cliente: {str(e)}")
    
    def get_tarjetas(self):
        self.logger.info("=== INICIANDO CONSULTA DE TARJETAS ===")
        try:
            if not self.current_token:
                self.logger.error("Token no disponible")
                raise Exception('No hay token disponible. Primero debe adherir un cliente.')
            
            if not self.cliente_cardcred:
                self.logger.error("Cliente CardCred ID no disponible")
                raise Exception('No hay cliente CardCred disponible. Primero debe adherir un cliente.')
            
            self.logger.info(f"Token disponible: {self.current_token[:10]}...")
            self.logger.info(f"Cliente CardCred ID: {self.cliente_cardcred}")
            
            request_data = {
                "cod_empresa": self.API_CONFIG['COD_EMPRESA'],
                "idcliente_cardcred": str(self.cliente_cardcred)
            }
            
            self.logger.debug(f"Datos de consulta: {json.dumps(request_data, indent=2)}")
            self.logger.info(f"URL: {self.API_CONFIG['CARDS_URL']}")
            
            headers = {
                'Content-Type': 'application/json',
                'token': self.current_token
            }
            self.logger.debug(f"Headers: {headers}")
            
            self.logger.info("Enviando request POST para consultar tarjetas...")
            response = requests.post(
                self.API_CONFIG['CARDS_URL'],
                headers=headers,
                json=request_data,
                timeout=30
            )
            
            self.logger.info(f"Status Code recibido: {response.status_code}")
            self.logger.debug(f"Headers de respuesta: {dict(response.headers)}")
            
            if not response.ok:
                self.logger.error(f"Error HTTP: {response.status_code}")
                self.logger.error(f"Contenido de error: {response.text}")
                raise Exception(f"Error en la respuesta del servidor: {response.status_code}")
            
            self.logger.info("Parseando respuesta JSON...")
            data = response.json()
            self.logger.debug(f"Respuesta completa: {json.dumps(data, indent=2)}")
            
            if data.get('request') and len(data['request']) > 0:
                tarjetas = data['request']
                self.logger.info(f"Tarjetas encontradas: {len(tarjetas)}")
                for i, tarjeta in enumerate(tarjetas):
                    self.logger.info(f"Tarjeta {i+1}: {tarjeta.get('NUMERO', 'N/A')} - {tarjeta.get('BANCO', 'N/A')}")
                return tarjetas
            else:
                self.logger.warning("No se encontraron tarjetas")
                self.logger.debug(f"Data recibida: {data}")
                raise Exception('No se encontraron tarjetas para este cliente')
                
        except requests.exceptions.Timeout as e:
            self.logger.error(f"Timeout en request: {str(e)}")
            raise Exception(f"Timeout de conexión (30s): {str(e)}")
        except requests.exceptions.ConnectionError as e:
            self.logger.error(f"Error de conexión: {str(e)}")
            raise Exception(f"Error de conexión: {str(e)}")
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error de request: {str(e)}")
            raise Exception(f"Error de conexión: {str(e)}")
        except json.JSONDecodeError as e:
            self.logger.error(f"Error parseando JSON: {str(e)}")
            self.logger.error(f"Contenido recibido: {response.text}")
            raise Exception(f"Error parseando respuesta JSON: {str(e)}")
        except Exception as e:
            self.logger.error(f"Error no controlado en get_tarjetas: {str(e)}")
            raise Exception(f"Error consultando tarjetas: {str(e)}")
    
    def adherir_cliente(self):
        cuil = self.cuil_var.get().strip()
        nombre = self.nombre_var.get().strip()
        
        self.logger.info("=== INICIANDO PROCESO DE ADHERIR CLIENTE ===")
        self.logger.info(f"CUIL ingresado: {cuil}")
        self.logger.info(f"Nombre ingresado: {nombre}")
        
        # Validaciones
        if not cuil or not nombre:
            self.logger.warning("Campos vacíos detectados")
            messagebox.showerror("Error", "Por favor complete todos los campos")
            return
        
        if not re.match(r'^[0-9]{11}$', cuil):
            self.logger.warning(f"CUIL inválido: {cuil}")
            messagebox.showerror("Error", "El CUIL debe tener exactamente 11 dígitos")
            return
        
        self.logger.info("Validaciones pasadas correctamente")
        
        def process():
            try:
                self.logger.info("=== INICIANDO HILO DE PROCESAMIENTO ===")
                self.show_loading("Obteniendo token...")
                
                # Paso 1: Obtener token
                self.logger.info("Paso 1: Obteniendo token")
                self.current_token = self.get_token()
                self.logger.info(f"Token obtenido exitosamente: {self.current_token[:10]}...")
                
                self.show_loading("Creando cliente...")
                
                # Paso 2: Crear cliente
                self.logger.info("Paso 2: Creando cliente")
                client_result = self.create_client(self.current_token, cuil, nombre)
                self.logger.info(f"Cliente creado exitosamente")
                
                # Guardar el cliente_cardcred para consultas posteriores
                self.cliente_cardcred = client_result['cliente_cardcred']
                self.logger.info(f"Cliente CardCred ID guardado: {self.cliente_cardcred}")
                
                # Mostrar resultado en el hilo principal
                self.logger.info("Mostrando resultado en UI")
                self.root.after(0, lambda: self.show_result(client_result['url_debito']))
                self.logger.info("=== PROCESO COMPLETADO EXITOSAMENTE ===")
                
            except Exception as e:
                self.logger.error(f"=== ERROR EN PROCESO ===")
                self.logger.error(f"Error: {str(e)}")
                self.logger.error(f"Tipo de error: {type(e).__name__}")
                import traceback
                self.logger.error(f"Traceback completo:\n{traceback.format_exc()}")
                self.root.after(0, lambda: self.show_error(str(e)))
            finally:
                self.logger.info("Finalizando proceso y ocultando loading")
                self.root.after(0, self.hide_loading)
        
        # Ejecutar en un hilo separado para no bloquear la UI
        self.logger.info("Iniciando hilo de procesamiento")
        threading.Thread(target=process, daemon=True).start()
    
    def show_result(self, url_debito):
        self.url_var.set(url_debito)
        self.result_frame.grid()
        self.cards_frame.grid_remove()
    
    def show_error(self, error_message):
        messagebox.showerror("Error", error_message)
    
    def copy_url(self):
        try:
            url = self.url_var.get()
            pyperclip.copy(url)
            
            # Cambiar temporalmente el texto del botón
            original_text = self.copy_btn.cget('text')
            self.copy_btn.config(text="✓ Copiado")
            self.root.after(1000, lambda: self.copy_btn.config(text=original_text))
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al copiar la URL: {str(e)}")
    
    def consultar_tarjetas(self):
        self.logger.info("=== INICIANDO CONSULTA DE TARJETAS (UI) ===")
        
        def process():
            try:
                self.logger.info("Hilo de consulta de tarjetas iniciado")
                self.root.after(0, lambda: self.consultar_btn.config(text="Consultando...", state='disabled'))
                
                cards = self.get_tarjetas()
                self.logger.info(f"Tarjetas obtenidas exitosamente: {len(cards)} tarjetas")
                
                # Mostrar tarjetas en el hilo principal
                self.root.after(0, lambda: self.show_cards(cards))
                self.logger.info("=== CONSULTA DE TARJETAS COMPLETADA ===")
                
            except Exception as e:
                self.logger.error(f"=== ERROR EN CONSULTA DE TARJETAS ===")
                self.logger.error(f"Error: {str(e)}")
                self.logger.error(f"Tipo de error: {type(e).__name__}")
                import traceback
                self.logger.error(f"Traceback completo:\n{traceback.format_exc()}")
                self.root.after(0, lambda: messagebox.showerror("Error", str(e)))
            finally:
                self.logger.info("Finalizando consulta y habilitando botón")
                self.root.after(0, lambda: self.consultar_btn.config(text="Consultar Tarjetas", state='normal'))
        
        # Ejecutar en un hilo separado
        self.logger.info("Iniciando hilo de consulta de tarjetas")
        threading.Thread(target=process, daemon=True).start()
    
    def show_cards(self, cards):
        # Limpiar el área de texto
        self.cards_text.config(state='normal')
        self.cards_text.delete(1.0, tk.END)
        
        # Agregar título con contador
        self.cards_text.insert(tk.END, f"═══════════════════════════════════════════\n")
        self.cards_text.insert(tk.END, f"         TARJETAS ENCONTRADAS: {len(cards)}\n")
        self.cards_text.insert(tk.END, f"═══════════════════════════════════════════\n\n")
        
        # Mostrar cada tarjeta
        for i, card in enumerate(cards, 1):
            status = "ACTIVA" if card.get('ACTIVA') == 'SI' else "INACTIVA"
            tipo = "DÉBITO" if card.get('TIPO') == 'D' else "CRÉDITO" if card.get('TIPO') == 'C' else card.get('TIPO', '')
            
            self.cards_text.insert(tk.END, f"┌─────────────────────────────────────────┐\n")
            self.cards_text.insert(tk.END, f"│                TARJETA {i}                  │\n")
            self.cards_text.insert(tk.END, f"│              {status:^10}              │\n")
            self.cards_text.insert(tk.END, f"├─────────────────────────────────────────┤\n")
            self.cards_text.insert(tk.END, f"│ NUMERO TD: {card.get('NUMERO', 'N/A'):^25} │\n")
            self.cards_text.insert(tk.END, f"│ VTO:       {card.get('VTO', 'N/A'):^25} │\n")
            self.cards_text.insert(tk.END, f"│ BANCO:     {card.get('BANCO', 'N/A')[:25]:^25} │\n")
            self.cards_text.insert(tk.END, f"│ EMISOR:    {card.get('EMISOR', 'N/A'):^25} │\n")
            self.cards_text.insert(tk.END, f"│ TIPO:      {tipo:^25} │\n")
            self.cards_text.insert(tk.END, f"└─────────────────────────────────────────┘\n\n")
        
        self.cards_text.config(state='disabled')
        
        # Mostrar el frame de tarjetas
        self.result_frame.grid_remove()
        self.cards_frame.grid()
    
    def volver_resultado(self):
        self.cards_frame.grid_remove()
        self.result_frame.grid()
    
    def nuevo_cliente(self):
        # Limpiar todos los datos
        self.cuil_var.set("")
        self.nombre_var.set("")
        self.url_var.set("")
        self.current_token = None
        self.cliente_cardcred = None
        
        # Ocultar frames de resultado
        self.result_frame.grid_remove()
        self.cards_frame.grid_remove()
        
        # Limpiar área de tarjetas
        self.cards_text.config(state='normal')
        self.cards_text.delete(1.0, tk.END)
        self.cards_text.config(state='disabled')

def main():
    try:
        # Configurar logging básico antes de crear la app
        logging.basicConfig(level=logging.INFO)
        logger = logging.getLogger(__name__)
        logger.info("=== INICIANDO APLICACION PRINCIPAL ===")
        
        root = tk.Tk()
        app = CardCredApp(root)
        
        logger.info("Aplicación creada, iniciando mainloop")
        root.mainloop()
        logger.info("=== APLICACION FINALIZADA ===")
        
    except Exception as e:
        logging.error(f"Error crítico en main: {str(e)}")
        import traceback
        logging.error(f"Traceback: {traceback.format_exc()}")
        messagebox.showerror("Error Crítico", f"Error fatal: {str(e)}")

if __name__ == "__main__":
    main()