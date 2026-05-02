import customtkinter as ctk
from interfaz import InterfazPrincipal
from dashboard import VistaDashboard
from gestion_productos import VistaGestionProductos
from ventas import VistaVentas  
from database import Database
from historial import VistaHistorial 
from inventario_general import VistaInventarioGeneral 
from reportes import VistaReportes 

class Aplicacion:
    def __init__(self):
        # 1. Inicialización de componentes base
        self.db = Database()
        self.root = InterfazPrincipal()
        
        # Llenado de datos iniciales para la demostración
        self.verificar_datos_iniciales()
        
        # 2. VINCULACIÓN DE NAVEGACIÓN (Sidebar)
        # Conectamos los botones de la interfaz con los métodos de esta clase
        self.root.btn_inicio.configure(command=self.mostrar_dashboard)
        self.root.btn_productos.configure(command=self.mostrar_gestion_productos)
        self.root.btn_ventas.configure(command=self.mostrar_ventas)
        self.root.btn_historial.configure(command=self.mostrar_historial)
        self.root.btn_inventario.configure(command=self.mostrar_inventario_general) # Directo a tabla
        self.root.btn_reportes.configure(command=self.mostrar_sala_reportes) # Directo a análisis
        
        # 3. LANZAMIENTO
        self.mostrar_dashboard()

    def verificar_datos_iniciales(self):
        """Asegura que el sistema no inicie vacío para la evaluación"""
        if not self.db.obtener_productos():
            productos_demo = [
                ("Camisa Slim Fit", "Zara", 12.0, 25.0, 10),
                ("Jean Azul", "Levi's", 20.0, 45.0, 3),
                ("Gorra Deportiva", "Nike", 8.0, 15.0, 20)
            ]
            for p in productos_demo:
                self.db.insertar_producto(*p)

    # --- MÉTODOS DE NAVEGACIÓN (Controladores de Vista) ---

    def mostrar_dashboard(self):
        self.root.limpiar_pantalla()
        self.root.resaltar_boton(self.root.btn_inicio)
        
        self.dash = VistaDashboard(self.root.contenedor_vistas, db=self.db)
        self.dash.pack(fill="both", expand=True)
        
        # Conexiones internas del Dashboard (Botones de acceso rápido)
        self.dash.btn_venta_rapida.configure(command=self.mostrar_ventas)
        self.dash.btn_ir_inventario.configure(command=self.mostrar_inventario_general)
        self.dash.btn_reportes.configure(command=self.mostrar_sala_reportes)
        
        if hasattr(self.dash, 'btn_tasas'):
            self.dash.btn_tasas.configure(command=self.abrir_ventana_tasas)
        
        if hasattr(self.dash, 'lbl_link'):
            self.dash.lbl_link.bind("<Button-1>", lambda e: self.mostrar_historial())

    def mostrar_gestion_productos(self):
        """Vista para añadir/editar productos individuales"""
        self.root.limpiar_pantalla()
        self.root.resaltar_boton(self.root.btn_productos)
        self.vista_prod = VistaGestionProductos(self.root.contenedor_vistas, self.db)
        self.vista_prod.pack(fill="both", expand=True)

    def mostrar_ventas(self):
        """Módulo de punto de venta"""
        self.root.limpiar_pantalla()
        self.root.resaltar_boton(self.root.btn_ventas)
        self.vista_v = VistaVentas(self.root.contenedor_vistas, self.db)
        self.vista_v.pack(fill="both", expand=True)

    def mostrar_historial(self):
        """Registro detallado de transacciones pasadas"""
        self.root.limpiar_pantalla()
        self.root.resaltar_boton(self.root.btn_historial)
        self.vista_h = VistaHistorial(self.root.contenedor_vistas, self.db)
        self.vista_h.pack(fill="both", expand=True)

    def mostrar_inventario_general(self):
        """Vista directa de la tabla de stock global"""
        self.root.limpiar_pantalla()
        self.root.resaltar_boton(self.root.btn_inventario)
        self.vista_inv = VistaInventarioGeneral(self.root.contenedor_vistas, self.db)
        self.vista_inv.pack(fill="both", expand=True)

    def mostrar_sala_reportes(self):
        """Nueva Sala de Reportes: Balances financieros y exportación"""
        self.root.limpiar_pantalla()
        self.root.resaltar_boton(self.root.btn_reportes)
        
        self.sala_rep = VistaReportes(self.root.contenedor_vistas, self.db)
        self.sala_rep.pack(fill="both", expand=True)
        
        # Vinculación de los botones de la sala de reportes
        if hasattr(self.sala_rep, 'btn_resumen_ventas'):
            self.sala_rep.btn_resumen_ventas.configure(command=self.generar_resumen_ventas)
        
        if hasattr(self.sala_rep, 'btn_exportar'):
            # Aquí podrías conectar a una función de PDF en el futuro
            self.sala_rep.btn_exportar.configure(command=lambda: print("Generando reporte..."))

    # --- LÓGICA DE NEGOCIO Y VENTANAS EMERGENTES ---

    def generar_resumen_ventas(self):
        """Calcula y muestra el balance financiero en una ventana emergente"""
        try:
            # Intentamos obtener los datos (ajustado para evitar el AttributeError anterior)
            if hasattr(self.db, 'obtener_historial_ventas'):
                ventas = self.db.obtener_historial_ventas()
            else:
                ventas = self.db.obtener_historial_ventas_hoy() # Fallback por si el nombre es diferente
            
            total_dolares = sum(v[3] for v in ventas) if ventas else 0.0
            cantidad = len(ventas)
        except Exception as e:
            print(f"Error al cargar ventas: {e}")
            return

        # Ventana elegante de resultados
        ventana = ctk.CTkToplevel(self.root)
        ventana.title("Balance General - Alaia Boutique")
        ventana.geometry("400x350")
        ventana.attributes("-topmost", True)
        ventana.grab_set()

        ctk.CTkLabel(ventana, text="📊 Balance de Caja", font=("Segoe UI", 22, "bold")).pack(pady=20)
        
        frame_stats = ctk.CTkFrame(ventana, fg_color="#F1F5F9", corner_radius=10)
        frame_stats.pack(pady=10, padx=30, fill="x")

        ctk.CTkLabel(frame_stats, text=f"Ventas realizadas: {cantidad}", font=("Segoe UI", 14), text_color="#475569").pack(pady=(15, 5))
        ctk.CTkLabel(frame_stats, text=f"${total_dolares:.2f}", 
                     font=("Segoe UI", 32, "bold"), text_color="#10B981").pack(pady=(5, 15))

        ctk.CTkButton(ventana, text="Entendido", command=ventana.destroy, 
                      fg_color="#2D3E50", height=40).pack(pady=30, padx=60, fill="x")

    def abrir_ventana_tasas(self):
        """Módulo para actualizar precios según la moneda local"""
        ventana = ctk.CTkToplevel(self.root)
        ventana.title("Configuración de Divisas")
        ventana.geometry("380x420")
        ventana.attributes("-topmost", True)
        ventana.grab_set()

        ctk.CTkLabel(ventana, text="💱 Tasas de Cambio", font=("Segoe UI", 20, "bold")).pack(pady=25)

        # Campos de entrada con diseño consistente
        self.crear_input_tasa(ventana, "Tasa BCV (Bs/$):", "Ej: 36.50")
        self.crear_input_tasa(ventana, "Tasa Pesos (COP/$):", "Ej: 3950")

        ctk.CTkButton(ventana, text="Guardar Cambios", fg_color="#10B981", 
                      height=45, font=("Segoe UI", 13, "bold"),
                      command=lambda: ventana.destroy()).pack(pady=40, padx=40, fill="x")

    def crear_input_tasa(self, master, label, placeholder):
        """Helper para mantener la estética de los inputs"""
        ctk.CTkLabel(master, text=label, font=("Segoe UI", 12)).pack(anchor="w", padx=45)
        entry = ctk.CTkEntry(master, placeholder_text=placeholder, height=35)
        entry.pack(fill="x", padx=45, pady=(5, 15))
        return entry

    def iniciar(self):
        self.root.mainloop()

if __name__ == "__main__":
    import threading
    import time

    def iniciar_servidor_web():
        from app import app as servidor_flask
        servidor_flask.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)

    print("🚀 Encendiendo servidor web en segundo plano...")
    hilo_web = threading.Thread(target=iniciar_servidor_web, daemon=True)
    hilo_web.start()

    time.sleep(1)

    print("💻 Iniciando sistema de escritorio...")
    app = Aplicacion()
    app.iniciar()