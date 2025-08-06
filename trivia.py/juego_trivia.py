import tkinter as tk
from tkinter import messagebox
import json
import os
import pygame

# --- CONFIGURACIÓN DE RUTA INTELIGENTE ---
# Esta técnica asegura que el programa encuentre sus archivos (JSON, MP3) sin importar
# desde dónde se ejecute el script.
# os.path.abspath(__file__) obtiene la ruta completa del script actual.
# os.path.dirname(...) extrae solo la ruta de la carpeta que contiene el script.
RUTA_BASE = os.path.dirname(os.path.abspath(__file__))

# Inicializa el mezclador de audio de pygame para poder reproducir sonidos.
pygame.mixer.init()

# --- CONSTANTES Y CONFIGURACIÓN DE ARCHIVOS ---
# Se definen rutas absolutas para los archivos de datos y sonidos.
# os.path.join() une la ruta base con el nombre del archivo de forma segura,
# funcionando correctamente en cualquier sistema operativo ().
ARCH_USUARIOS = os.path.join(RUTA_BASE, 'usuarios.json')
ARCH_PREGUNTAS = os.path.join(RUTA_BASE, 'preguntas.json')
SONIDO_CORRECTO_PATH = os.path.join(RUTA_BASE, 'correcto.mp3')
SONIDO_INCORRECTO_PATH = os.path.join(RUTA_BASE, 'incorrecto.mp3')

# --- CONSTANTES DE ESTILO ---
# Centralizar los colores y fuentes en constantes hace que sea muy fácil
# cambiar el aspecto de toda la aplicación modificando solo estas líneas.
COLOR_FONDO = "#192d40"      # Un azul oscuro y elegante
COLOR_TEXTO = '#ecf0f1'      # Un blanco grisáceo que contrasta bien
COLOR_BOTON = "#4c9f4b"      # Un verde  para los botones
FONT_TITULO = ('Helvetica', 24, 'bold')
FONT_NORMAL = ('Helvetica', 12)
FONT_BOTON = ('Helvetica', 12, 'bold')


# --- FUNCIONES DE AYUDA (HELPER FUNCTIONS) ---
# Estas funciones reutilizables se encargan de la lógica de archivos.

def cargar_datos(archivo):

    if not os.path.exists(archivo):
        # Si el archivo no existe, decidimos qué estructura vacía devolver.
        return {} if 'usuarios' in os.path.basename(archivo) else []
    try:
        with open(archivo, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        # Si hay un error al leer, devolvemos una estructura vacía para evitar que el programa falle.
        return {} if 'usuarios' in os.path.basename(archivo) else []

def guardar_datos(datos, archivo):
    """
    Guarda una estructura de datos (dict o list) en un archivo JSON.
    - 'w' abre el archivo en modo escritura (sobrescribe el contenido anterior).
    - 'encoding='utf-8'' asegura que caracteres especiales (acentos, ñ) se guarden correctamente.
    - 'indent=4' formatea el JSON para que sea legible por humanos.
    - 'ensure_ascii=False' también ayuda a la correcta codificación de caracteres no ingleses.
    - Args:
        datos (dict or list): Los datos a guardar.
        archivo (str): La ruta completa del archivo JSON donde se guardarán los datos.
    """
    with open(archivo, 'w', encoding='utf-8') as f:
        json.dump(datos, f, indent=4, ensure_ascii=False)


# --- CLASES DE LA APLICACIÓN ---
# La aplicación se estructura en clases para organizar mejor el código.

class TriviaApp(tk.Tk):
    """
    La clase principal de la aplicación. Hereda de tk.Tk, la ventana raíz.
    Actúa como un controlador que gestiona todas las "páginas" o "pantallas" (Frames).
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # --- Configuración de la ventana principal ---
        self.title("Juego de Trivia")
        self.geometry("600x500")
        self.configure(bg=COLOR_FONDO)

        # --- Contenedor de frames ---
        # Se crea un Frame contenedor que ocupará toda la ventana.
        # Las diferentes pantallas (Login, Menú, etc.) se apilarán aquí.
        container = tk.Frame(self, bg=COLOR_FONDO)
        container.pack(side="top", fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        # --- Creación y almacenamiento de los frames ---
        self.frames = {}
        # Itera sobre una tupla de clases de Frame para crear una instancia de cada una.
        for F in (LoginFrame, MenuFrame, JuegoFrame, CreditosFrame, InstruccionesFrame):
            page_name = F.__name__  # Obtiene el nombre de la clase como string (ej. "LoginFrame")
            frame = F(parent=container, controller=self)
            self.frames[page_name] = frame
            # Coloca cada frame en la misma celda de la rejilla. Se superponen.
            frame.grid(row=0, column=0, sticky="nsew")

        # Muestra la pantalla inicial.
        self.mostrar_frame("LoginFrame")
    
    def mostrar_frame(self, page_name, **kwargs):
        """
        Muestra un frame específico, poniéndolo al frente de los demás.
        - Args:
            page_name (str): El nombre de la clase del frame a mostrar.
            **kwargs: Argumentos opcionales (como el nombre de usuario) para pasar al frame.
        """
        frame = self.frames[page_name]
        # Si el frame tiene un método 'on_show', lo llama para que se actualice.
        if hasattr(frame, 'on_show'):
            frame.on_show(**kwargs)
        # El método tkraise() pone el frame al frente.
        frame.tkraise()

class LoginFrame(tk.Frame):
    """Pantalla de inicio de sesión y registro."""
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_FONDO)
        self.controller = controller

        # --- Creación de Widgets (elementos visuales) ---
        label = tk.Label(self, text="Inicio de Sesión", font=FONT_TITULO, bg=COLOR_FONDO, fg=COLOR_TEXTO)
        label.pack(pady=40)

        tk.Label(self, text="Usuario:", font=FONT_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(10,0))
        self.usuario_entry = tk.Entry(self, font=FONT_NORMAL, width=30, bg='#95a5a6', fg='black')
        self.usuario_entry.pack(pady=5)

        tk.Label(self, text="Contraseña:", font=FONT_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(10,0))
        self.contra_entry = tk.Entry(self, show="*", font=FONT_NORMAL, width=30, bg='#95a5a6', fg='black')
        self.contra_entry.pack(pady=5)

        # Frame para agrupar los botones
        btn_frame = tk.Frame(self, bg=COLOR_FONDO)
        btn_frame.pack(pady=20)

        login_btn = tk.Button(btn_frame, text="Iniciar Sesión", font=FONT_BOTON, bg=COLOR_BOTON, fg=COLOR_TEXTO, command=self.login)
        login_btn.grid(row=0, column=0, padx=10)

        reg_btn = tk.Button(btn_frame, text="Registrarse", font=FONT_BOTON, bg=COLOR_BOTON, fg=COLOR_TEXTO, command=self.registrar)
        reg_btn.grid(row=0, column=1, padx=10)

    def on_show(self, **kwargs):
        """Limpia los campos de entrada cada vez que se muestra esta pantalla."""
        self.usuario_entry.delete(0, 'end')
        self.contra_entry.delete(0, 'end')

    def login(self):
        """Valida las credenciales del usuario."""
        usuario = self.usuario_entry.get()
        contra = self.contra_entry.get()
        usuarios = cargar_datos(ARCH_USUARIOS)

        if usuario in usuarios and usuarios[usuario]['contrasena'] == contra:
            messagebox.showinfo("Éxito", f"¡Bienvenid@, {usuario}!")
            self.controller.mostrar_frame("MenuFrame", usuario=usuario)
        else:
            messagebox.showerror("Error", "Usuario o contraseña incorrectos.")

    def registrar(self):
        """Registra un nuevo usuario."""
        usuario = self.usuario_entry.get()
        contra = self.contra_entry.get()

        if not usuario or not contra:
            messagebox.showwarning("Campo Vacío", "Por favor, ingresa un usuario y contraseña.")
            return

        usuarios = cargar_datos(ARCH_USUARIOS)
        if usuario in usuarios:
            messagebox.showerror("Error", "El nombre de usuario ya existe.")
            return

        usuarios[usuario] = {"contrasena": contra, "puntaje": 0}
        guardar_datos(usuarios, ARCH_USUARIOS)
        messagebox.showinfo("Éxito", "¡Usuario registrado correctamente! Ahora puedes iniciar sesión.")

class MenuFrame(tk.Frame):
    """Pantalla del menú principal."""
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_FONDO)
        self.controller = controller
        self.usuario_actual = ""

        # --- Widgets del Menú ---
        self.bienvenida_label = tk.Label(self, text="", font=FONT_TITULO, bg=COLOR_FONDO, fg=COLOR_TEXTO)
        self.bienvenida_label.pack(pady=40)
        
        self.puntaje_label = tk.Label(self, text="", font=FONT_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO)
        self.puntaje_label.pack(pady=10)

        tk.Button(self, text="🎮 Jugar", font=FONT_BOTON, bg=COLOR_BOTON, fg=COLOR_TEXTO, command=self.iniciar_juego).pack(fill='x', padx=150, pady=5)
        tk.Button(self, text="📜 Instrucciones", font=FONT_BOTON, bg=COLOR_BOTON, fg=COLOR_TEXTO, command=self.ver_instrucciones).pack(fill='x', padx=150, pady=5)
        tk.Button(self, text="🏆 Créditos", font=FONT_BOTON, bg=COLOR_BOTON, fg=COLOR_TEXTO, command=self.ver_creditos).pack(fill='x', padx=150, pady=5)
        tk.Button(self, text="↩ Salir", font=FONT_BOTON, bg='#e74c3c', fg=COLOR_TEXTO, command=self.logout).pack(fill='x', padx=150, pady=5)

    def on_show(self, **kwargs):
        """Actualiza el mensaje de bienvenida y el puntaje al mostrarse."""
        self.usuario_actual = kwargs.get('usuario', '')
        self.bienvenida_label.config(text=f"¡Hola, {self.usuario_actual}!")
        
        usuarios = cargar_datos(ARCH_USUARIOS)
        puntaje = usuarios.get(self.usuario_actual, {}).get('puntaje', 0)
        self.puntaje_label.config(text=f"Tu puntaje máximo: {puntaje}")

    # --- Métodos de navegación ---
    def iniciar_juego(self):
        self.controller.mostrar_frame("JuegoFrame", usuario=self.usuario_actual)

    def ver_instrucciones(self):
        self.controller.mostrar_frame("InstruccionesFrame", usuario=self.usuario_actual)

    def ver_creditos(self):
        self.controller.mostrar_frame("CreditosFrame", usuario=self.usuario_actual)

    def logout(self):
        self.controller.mostrar_frame("LoginFrame")

class JuegoFrame(tk.Frame):
    """Pantalla donde se desarrolla la trivia."""
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_FONDO)
        self.controller = controller

        # --- Carga de sonidos ---
        try:
            self.sonido_correcto = pygame.mixer.Sound(SONIDO_CORRECTO_PATH)
            self.sonido_incorrecto = pygame.mixer.Sound(SONIDO_INCORRECTO_PATH)
            self.sonido_correcto.set_volume(0.5)
            self.sonido_incorrecto.set_volume(0.5)
        except pygame.error as e:
            messagebox.showwarning("Advertencia", f"No se pudo cargar un archivo de sonido.\nRevisa que los archivos .mp3 estén en la misma carpeta que el script.\n\nError: {e}")
            self.sonido_correcto, self.sonido_incorrecto = None, None

        # --- Widgets del Juego ---
        self.pregunta_label = tk.Label(self, text="Cargando...", font=('Helvetica', 16, 'bold'), wraplength=550, bg=COLOR_FONDO, fg=COLOR_TEXTO)
        self.pregunta_label.pack(pady=(40, 20))

        self.botones_opciones = []
        for i in range(4):
            # Se usa lambda i=i para capturar el valor correcto de 'i' en cada iteración del bucle.
            # Sin esto, todos los botones llamarían a la función con el último valor de 'i' (3).
            btn = tk.Button(self, text="", font=FONT_BOTON, bg=COLOR_BOTON, fg=COLOR_TEXTO, command=lambda i=i: self.verificar_respuesta(i))
            btn.pack(fill='x', padx=100, pady=5)
            self.botones_opciones.append(btn)

        self.feedback_label = tk.Label(self, text="", font=FONT_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO)
        self.feedback_label.pack(pady=10)

        self.volver_btn = tk.Button(self, text="↩ Volver al Menú", font=FONT_BOTON, bg='#e74c3c', fg=COLOR_TEXTO, command=self.volver_al_menu)
        self.volver_btn.pack(pady=(20, 0))

    def on_show(self, **kwargs):
        """Reinicia el estado del juego cada vez que se entra a esta pantalla."""
        self.usuario_actual = kwargs.get('usuario', '')
        self.preguntas = cargar_datos(ARCH_PREGUNTAS)
        self.pregunta_actual_idx = 0
        self.puntaje = 0
        self.feedback_label.config(text="")
        self.volver_btn.config(state="normal")
        # Llama a mostrar_pregunta después de 100ms para dar tiempo a que la GUI se dibuje.
        self.after(100, self.mostrar_pregunta)

    def mostrar_pregunta(self):
        """Muestra la pregunta y opciones actuales."""
        if self.pregunta_actual_idx >= len(self.preguntas):
            self.finalizar_juego()
            return
        
        for btn in self.botones_opciones:
            btn.config(state="normal") # Reactiva los botones para la nueva pregunta
        self.volver_btn.config(state="normal")

        pregunta_data = self.preguntas[self.pregunta_actual_idx]
        self.pregunta_label.config(text=pregunta_data["pregunta"])
        for i, opcion_text in enumerate(pregunta_data["opciones"]):
            self.botones_opciones[i].config(text=opcion_text)

    def verificar_respuesta(self, seleccion_usuario):
        # Deshabilita los botones para evitar clics múltiples mientras se muestra el feedback.
        for btn in self.botones_opciones:
            btn.config(state="disabled")
        self.volver_btn.config(state="disabled")

        # Obtiene el índice de la respuesta correcta para la pregunta actual.
        respuesta_correcta_idx = self.preguntas[self.pregunta_actual_idx]["correcta"]
        
        # Compara la selección del usuario con la respuesta correcta.
        if seleccion_usuario == respuesta_correcta_idx:
            self.puntaje += 10
            self.feedback_label.config(text="¡Correcto!", fg="#00e70c")
            if self.sonido_correcto:
                self.sonido_correcto.play()
        else:
            # --- SECCIÓN MODIFICADA ---
            # Si la respuesta es incorrecta, ahora mostramos cuál era la correcta.
            
            # 1. Obtenemos el texto de la respuesta correcta.
            opciones = self.preguntas[self.pregunta_actual_idx]["opciones"]
            texto_respuesta_correcta = opciones[respuesta_correcta_idx]
            
            # 2. Creamos el nuevo mensaje de feedback.
            mensaje_feedback = f"Incorrecto. La respuesta era: '{texto_respuesta_correcta}'"
            
            # 3. Actualizamos la etiqueta y reproducimos el sonido.
            self.feedback_label.config(text=mensaje_feedback, fg="#e74c3c")
            if self.sonido_incorrecto:
                self.sonido_incorrecto.play()
        
        # Avanza a la siguiente pregunta.
        self.pregunta_actual_idx += 1
        
        # Espera 1.5 segundos antes de mostrar la siguiente pregunta para que el usuario pueda leer el feedback.
        self.after(1500, self.mostrar_pregunta)

    def finalizar_juego(self):
        """Se ejecuta cuando se acaban las preguntas."""
        messagebox.showinfo("Juego Terminado", f"¡Juego terminado!\nTu puntaje final es: {self.puntaje}")
        self.guardar_puntaje()
        self.controller.mostrar_frame("MenuFrame", usuario=self.usuario_actual)

    def guardar_puntaje(self):
        """Guarda el puntaje si es un nuevo récord para el usuario."""
        usuarios = cargar_datos(ARCH_USUARIOS)
        if self.puntaje > usuarios.get(self.usuario_actual, {}).get('puntaje', 0):
            usuarios[self.usuario_actual]['puntaje'] = self.puntaje
            guardar_datos(usuarios, ARCH_USUARIOS)
            messagebox.showinfo("Nuevo Récord", "¡Has establecido un nuevo puntaje máximo!")

    def volver_al_menu(self):
        """Permite al usuario salir del juego antes de terminar."""
        if messagebox.askyesno("Confirmar Salida", "¿Estás seguro? Tu progreso no se guardará."):
            self.controller.mostrar_frame("MenuFrame", usuario=self.usuario_actual)

class BaseInfoFrame(tk.Frame):
    """
    Una clase base para pantallas de información simples (Créditos, Instrucciones).
    Evita repetir código, siguiendo el principio DRY (Don't Repeat Yourself).
    """
    def __init__(self, parent, controller, titulo, texto):
        super().__init__(parent, bg=COLOR_FONDO)
        self.controller = controller

        tk.Label(self, text=titulo, font=FONT_TITULO, bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=20)
        tk.Label(self, text=texto, font=FONT_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO, justify="left", wraplength=500).pack(pady=10, padx=20)
        tk.Button(self, text="↩ Volver al Menú", font=FONT_BOTON, bg=COLOR_BOTON, fg=COLOR_TEXTO, command=self.volver).pack(pady=20)

    def on_show(self, **kwargs):
        """Guarda el usuario actual para saber a dónde volver."""
        self.usuario_actual = kwargs.get('usuario', '')

    def volver(self):
        """Navega de vuelta al menú principal."""
        self.controller.mostrar_frame("MenuFrame", usuario=self.usuario_actual)

class CreditosFrame(BaseInfoFrame):
    """Pantalla de créditos, hereda de BaseInfoFrame."""
    def __init__(self, parent, controller):
        texto_creditos = "Juego de Trivia \n\nDesarrollado por:\nCarlos Acuña\n\n¡Gracias por jugar! ❤️"
        super().__init__(parent, controller, "Créditos 🏆", texto_creditos)

class InstruccionesFrame(BaseInfoFrame):
    """Pantalla de instrucciones, hereda de BaseInfoFrame."""
    def __init__(self, parent, controller):
        texto_instrucciones = "1. En el menú, elige 'Jugar'.\n2. Gana 10 puntos por cada respuesta correcta.\n3. ¡Diviértete y consigue el puntaje más alto!"
        super().__init__(parent, controller, "Instrucciones 📜", texto_instrucciones)

# --- PUNTO DE ENTRADA DE LA APLICACIÓN ---
# El bloque `if __name__ == "__main__":` asegura que este código solo se ejecute
# cuando el script es el programa principal, y no cuando es importado por otro script.
if __name__ == "__main__":
    app = TriviaApp()  # Crea una instancia de la aplicación.
    app.mainloop()     # Inicia el bucle principal de eventos de tkinter, que mantiene la ventana abierta y receptiva.
