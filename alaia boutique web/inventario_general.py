import customtkinter as ctk
from tkinter import messagebox

class VistaInventarioGeneral(ctk.CTkFrame):
    def __init__(self, master, db, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db
        self.configure(fg_color="#F8FAFC") 

        self.mapeo_categorias = {
            "": [], 
            "Camisa": ["camisa", "franela", "sueter", "top"],
            "Vestido": ["vestido", "falda"],
            "Pantalon": ["pantalon", "jean", "short", "bermuda"]
        }

        self.filtro_actual = ""
        self.botones_filtros = {} 
        self.setup_ui()
        self.cargar_tarjetas()

    def setup_ui(self):
        self.f_header = ctk.CTkFrame(self, fg_color="transparent")
        self.f_header.pack(fill="x", padx=30, pady=(20, 10))

        self.f_titulo = ctk.CTkFrame(self.f_header, fg_color="transparent")
        self.f_titulo.pack(side="left")
        
        ctk.CTkLabel(self.f_titulo, text="📊", font=("Segoe UI", 32)).pack(side="left", padx=(0,10))
        ctk.CTkLabel(self.f_titulo, text="Inventario Global", font=("Segoe UI", 28, "bold"), text_color="#1E293B").pack(side="left")

        self.entry_busqueda = ctk.CTkEntry(self.f_header, placeholder_text="🔍 Buscar por nombre o marca...", width=350, height=45, corner_radius=20, border_width=2, border_color="#E2E8F0")
        self.entry_busqueda.pack(side="right", padx=10)
        self.entry_busqueda.bind("<KeyRelease>", lambda e: self.cargar_tarjetas())

        self.f_filtros = ctk.CTkFrame(self, fg_color="transparent")
        self.f_filtros.pack(fill="x", padx=30, pady=15)

        categorias = [
            ("📁 Todo", ""), 
            ("👕 Camisas", "Camisa"), 
            ("👗 Vestidos", "Vestido"), 
            ("👖 Pantalones", "Pantalon")
        ]

        for nombre, valor in categorias:
            btn = ctk.CTkButton(self.f_filtros, text=nombre, width=120, height=38,
                                 fg_color="white", text_color="#475569", 
                                 hover_color="#F1F5F9", border_width=1, 
                                 border_color="#CBD5E1", corner_radius=12,
                                 font=("Segoe UI", 12, "bold"),
                                 command=lambda v=valor: self.set_filtro(v))
            btn.pack(side="left", padx=5)
            self.botones_filtros[valor] = btn
        
        self.actualizar_estilo_botones()

        self.scroll_container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_container.pack(fill="both", expand=True, padx=20, pady=10)
        self.scroll_container.grid_columnconfigure((0, 1, 2, 3), weight=1)

    def set_filtro(self, valor):
        self.filtro_actual = valor
        self.actualizar_estilo_botones()
        self.cargar_tarjetas()

    def actualizar_estilo_botones(self):
        for valor, btn in self.botones_filtros.items():
            if valor == self.filtro_actual:
                btn.configure(fg_color="#00BCD4", text_color="white", border_width=0)
            else:
                btn.configure(fg_color="white", text_color="#475569", border_width=1)

    def crear_tarjeta(self, producto, fila, columna):
        id_p, nombre, marca, p_c, precio, stock, imagen = producto
        
        if stock <= 0:
            c_fuerte, c_fondo, t_stock = ("#E11D48", "#FFF1F2", "Agotado")
        elif stock <= 5:
            c_fuerte, c_fondo, t_stock = ("#D97706", "#FFFBEB", f"{stock} unidades")
        else:
            c_fuerte, c_fondo, t_stock = ("#059669", "#ECFDF5", f"{stock} disponibles")

        card = ctk.CTkFrame(self.scroll_container, fg_color="white", corner_radius=20, border_width=1, border_color="#F1F5F9")
        card.grid(row=fila, column=columna, padx=15, pady=15, sticky="nsew")

        icono = "👕"
        n_low = nombre.lower()
        if any(k in n_low for k in ["vestido", "falda"]): icono = "👗"
        if any(k in n_low for k in ["pantalon", "jean", "short"]): icono = "👖"
        
        ctk.CTkLabel(card, text=icono, font=("Segoe UI", 50)).pack(pady=(25, 5))
        ctk.CTkLabel(card, text=nombre.upper(), font=("Segoe UI", 14, "bold"), text_color="#1E293B").pack()
        ctk.CTkLabel(card, text=marca, font=("Segoe UI", 11), text_color="#94A3B8").pack()

        ctk.CTkLabel(card, text=f"${precio:,.2f}", font=("Segoe UI", 24, "bold"), text_color="#0F172A").pack(pady=15)

        badge = ctk.CTkFrame(card, fg_color=c_fondo, corner_radius=12)
        badge.pack(pady=(0, 25), padx=20)
        ctk.CTkLabel(badge, text=t_stock, font=("Segoe UI", 11, "bold"), text_color=c_fuerte).pack(padx=15, pady=4)

    def cargar_tarjetas(self):
        for widget in self.scroll_container.winfo_children():
            widget.destroy()

        termino = self.entry_busqueda.get().lower()
        productos = self.db.obtener_productos()

        fila, columna = 0, 0
        keywords = self.mapeo_categorias.get(self.filtro_actual, [])

        for p in productos:
            nombre_p = p[1].lower()
            marca_p = p[2].lower()
            
            if not self.filtro_actual:
                match_categoria = True
            else:
                match_categoria = any(k in nombre_p for k in keywords)

            match_busqueda = termino in nombre_p or termino in marca_p
            
            if match_categoria and match_busqueda:
                self.crear_tarjeta(p, fila, columna)
                columna += 1
                if columna > 3:
                    columna = 0
                    fila += 1