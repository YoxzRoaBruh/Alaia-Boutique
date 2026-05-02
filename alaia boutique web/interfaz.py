import customtkinter as ctk

class InterfazPrincipal(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Sistema A&M - Alaia Boutique")
        self.geometry("1280x720")
        self.configure(fg_color="#F8FAFC") 

        self.grid_columnconfigure(0, weight=0) 
        self.grid_columnconfigure(1, weight=1) 
        self.grid_rowconfigure(0, weight=1)

        # 1. SIDEBAR
        self.sidebar = ctk.CTkFrame(self, width=240, fg_color="#2D3E50", corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.pack_propagate(False)

        ctk.CTkLabel(self.sidebar, text="Sistema A&M", font=("Segoe UI", 22, "bold"), text_color="white").pack(pady=(30, 2))
        ctk.CTkLabel(self.sidebar, text="Venezuela", font=("Segoe UI", 12), text_color="#00BCD4").pack(pady=(0, 30))

        # --- BOTONES DE NAVEGACIÓN ---
        self.btn_inicio = self.crear_btn("🏠   Inicio")
        self.btn_productos = self.crear_btn("📦   Productos")
        self.btn_ventas = self.crear_btn("🛒   Punto de Venta")
        self.btn_historial = self.crear_btn("📋   Historial")
        self.btn_inventario = self.crear_btn("🗄️   Inventario")
        self.btn_reportes = self.crear_btn("📊   Reportes") # <--- BOTÓN NUEVO

        ctk.CTkLabel(self.sidebar, text="").pack(expand=True)
        self.f_admin = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.f_admin.pack(fill="x", pady=20, padx=20)
        ctk.CTkLabel(self.f_admin, text="👤 Admin Alaia", font=("Segoe UI", 13, "bold"), text_color="white").pack(anchor="w")
        
        self.btn_salir = ctk.CTkLabel(self.f_admin, text="Cerrar Sesión", font=("Segoe UI", 11), text_color="#94A3B8", cursor="hand2")
        self.btn_salir.pack(anchor="w")
        self.btn_salir.bind("<Button-1>", lambda e: self.quit())

        # 2. CONTENEDOR DE VISTAS
        self.contenedor_vistas = ctk.CTkFrame(self, fg_color="transparent")
        self.contenedor_vistas.grid(row=0, column=1, sticky="nsew", padx=35, pady=35)

    def crear_btn(self, texto):
        btn = ctk.CTkButton(
            self.sidebar, text=texto, fg_color="transparent", text_color="white",
            hover_color="#3E5871", anchor="w", height=45, corner_radius=8, 
            border_spacing=15, font=("Segoe UI", 13, "bold")
        )
        btn.pack(fill="x", padx=15, pady=5)
        return btn

    def resaltar_boton(self, boton_activo):
        # Actualizamos la lista para incluir el botón de reportes
        botones = [self.btn_inicio, self.btn_productos, self.btn_ventas, 
                   self.btn_historial, self.btn_inventario, self.btn_reportes]
        
        for btn in botones:
            if btn == boton_activo:
                btn.configure(fg_color="#00BCD4", text_color="black") 
            else:
                btn.configure(fg_color="transparent", text_color="white") 

    def limpiar_pantalla(self):
        for widget in self.contenedor_vistas.winfo_children():
            widget.destroy()