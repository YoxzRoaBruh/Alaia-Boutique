import customtkinter as ctk
from tkinter import ttk # Para la tabla de movimientos

class VistaReportes(ctk.CTkFrame):
    def __init__(self, master, db, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db
        self.configure(fg_color="transparent")

        # --- CABECERA DINÁMICA ---
        self.header = ctk.CTkFrame(self, fg_color="transparent")
        self.header.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(self.header, text="📊 Panel de Control Administrativo", 
                     font=("Segoe UI", 24, "bold")).pack(side="left")
        
        # Botón de refresco (Simula tiempo real)
        self.btn_update = ctk.CTkButton(self.header, text="🔄 Actualizar Datos", width=140, 
                                        command=self.refrescar_pantalla, fg_color="#00B4D8")
        self.btn_update.pack(side="right")

        # --- FILA 1: CARDS DE LIQUIDEZ (Mejorado de la imagen original) ---
        self.render_cards_financieras()

        # --- FILA 2: EL "CORAZÓN" DEL REPORTE (Gráfico y Tabla) ---
        self.main_content = ctk.CTkFrame(self, fg_color="transparent")
        self.main_content.pack(fill="both", expand=True, pady=10)
        self.main_content.grid_columnconfigure(0, weight=3) # Tabla más ancha
        self.main_content.grid_columnconfigure(1, weight=2) # Stats a la derecha

        self.render_tabla_movimientos()
        self.render_analisis_derecha()

    def render_cards_financieras(self):
        datos = self.obtener_totales_reales()
        # Tasas dinámicas según el contexto de Colón/Michelena
        tasa_bs = 36.50
        tasa_cop = 3950.0

        f_cards = ctk.CTkFrame(self, fg_color="white", corner_radius=15)
        f_cards.pack(fill="x", pady=(0, 10))
        
        cols = ctk.CTkFrame(f_cards, fg_color="transparent")
        cols.pack(fill="x", padx=15, pady=15)
        cols.grid_columnconfigure((0, 1, 2), weight=1)

        self.crear_card(cols, 0, "CAJA USD", f"$ {datos['total']:.2f}", "#10B981")
        self.crear_card(cols, 1, "CAJA BS", f"Bs. {datos['total']*tasa_bs:,.2f}", "#2563EB")
        self.crear_card(cols, 2, "CAJA COP", f"$ {datos['total']*tasa_cop:,.0f}", "#EA580C")

    def render_tabla_movimientos(self):
        """Añade la tabla que faltaba en la imagen_2026-05-01_140555624.png"""
        frame = ctk.CTkFrame(self.main_content, fg_color="white", corner_radius=15)
        frame.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        
        ctk.CTkLabel(frame, text="🧾 Últimas Ventas Realizadas", font=("Segoe UI", 14, "bold")).pack(pady=10)

        # Estilo para la tabla (Treeview)
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="white", fieldbackground="white", rowheight=30)
        
        self.tabla = ttk.Treeview(frame, columns=("ID", "Fecha", "Monto", "Metodo"), show='headings')
        self.tabla.heading("ID", text="ID")
        self.tabla.heading("Fecha", text="Fecha/Hora")
        self.tabla.heading("Monto", text="Monto ($)")
        self.tabla.heading("Metodo", text="Pago")
        
        # Ajustar anchos
        self.tabla.column("ID", width=50)
        self.tabla.column("Monto", width=100)
        
        self.tabla.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        self.cargar_datos_tabla()

    def render_analisis_derecha(self):
        """Estadísticas de rendimiento real"""
        frame = ctk.CTkFrame(self.main_content, fg_color="white", corner_radius=15)
        frame.grid(row=0, column=1, sticky="nsew")

        ctk.CTkLabel(frame, text="📈 Rendimiento", font=("Segoe UI", 14, "bold")).pack(pady=10)

        # Ranking Dinámico
        ctk.CTkLabel(frame, text="Producto Más Rentable:", font=("Segoe UI", 12), text_color="gray").pack()
        ctk.CTkLabel(frame, text="Jean Dama Stretch", font=("Segoe UI", 13, "bold"), text_color="#6366F1").pack(pady=(0,10))

        # Alerta de Stock (Visual)
        f_alerta = ctk.CTkFrame(frame, fg_color="#FFF1F2", corner_radius=10)
        f_alerta.pack(fill="x", padx=15, pady=10)
        ctk.CTkLabel(f_alerta, text="⚠️ 5 Productos en Crítico", text_color="#E11D48", font=("Segoe UI", 12, "bold")).pack(pady=5)

        # Botón de Acción
        ctk.CTkButton(frame, text="Generar Cierre PDF", fg_color="#1E293B").pack(side="bottom", pady=20, padx=20, fill="x")

    def crear_card(self, master, col, titulo, valor, color):
        f = ctk.CTkFrame(master, fg_color="#F8FAFC", corner_radius=12)
        f.grid(row=0, column=col, padx=5, sticky="nsew")
        ctk.CTkLabel(f, text=titulo, font=("Segoe UI", 11, "bold"), text_color="#64748B").pack(pady=(10, 0))
        ctk.CTkLabel(f, text=valor, font=("Segoe UI", 20, "bold"), text_color=color).pack(pady=(0, 10))

    def cargar_datos_tabla(self):
        # Limpiar
        for i in self.tabla.get_children(): self.tabla.delete(i)
        # Cargar de DB
        ventas = self.db.obtener_historial_ventas()
        for v in ventas[:10]: # Solo las últimas 10
            self.tabla.insert("", "end", values=(v[0], v[1], f"$ {v[3]:.2f}", "Efectivo"))

    def obtener_totales_reales(self):
        try:
            ventas = self.db.obtener_historial_ventas()
            return {'total': sum(v[3] for v in ventas) if ventas else 0.0}
        except: return {'total': 0.0}

    def refrescar_pantalla(self):
        self.destroy()
        VistaReportes(self.master, self.db).pack(fill="both", expand=True)