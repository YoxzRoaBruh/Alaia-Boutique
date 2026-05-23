import customtkinter as ctk
from tkinter import messagebox

class VistaInventarioGeneral(ctk.CTkFrame):
    def __init__(self, master, db, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db
        self.configure(fg_color="#F8FAFC") 

        self.mapeo_categorias = {
            "": [], 
            "Camisa": ["camisa", "franela", "top", "blusa"],
            "Sueter": ["sueter", "suéter"],
            "Vestido": ["vestido", "falda"],
            "Pantalon": ["pantalon", "jean"],
            "Short": ["short", "bermuda"]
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
        
        ctk.CTkLabel(self.f_titulo, text="📊", font=("Segoe UI", 32), text_color="#000000").pack(side="left", padx=(0,10))
        ctk.CTkLabel(self.f_titulo, text="Inventario Global", font=("Segoe UI", 28, "bold"), text_color="#1E293B").pack(side="left")

        self.entry_busqueda = ctk.CTkEntry(self.f_header, placeholder_text="🔍 Buscar por nombre o marca...", 
                                           width=350, height=45, corner_radius=20, 
                                           border_width=2, border_color="#E2E8F0")
        self.entry_busqueda.pack(side="right", padx=10)
        self.entry_busqueda.bind("<KeyRelease>", lambda e: self.cargar_tarjetas())

        self.f_filtros = ctk.CTkFrame(self, fg_color="transparent")
        self.f_filtros.pack(fill="x", padx=30, pady=15)

        categorias = [
            ("📁 Todo", ""), 
            ("👕 Camisas", "Camisa"), 
            ("🧥 Sueteres", "Sueter"),
            ("👗 Vestidos", "Vestido"), 
            ("👖 Pantalones", "Pantalon"),
            ("🩳 Shorts", "Short")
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

        self.bind("<Button-1>", lambda event: self.focus_set())
        self.scroll_container.bind("<Button-1>", lambda event: self.focus_set())

    def set_filtro(self, valor):
        self.filtro_actual = valor
        self.entry_busqueda.delete(0, 'end')
        self.focus_set()
        self.actualizar_estilo_botones()
        self.cargar_tarjetas()

    def actualizar_estilo_botones(self):
        for valor, btn in self.botones_filtros.items():
            if valor == self.filtro_actual:
                btn.configure(fg_color="#00BCD4", text_color="white", border_width=0)
            else:
                btn.configure(fg_color="white", text_color="#475569", border_width=1)

    def obtener_simbolo_por_nombre(self, nombre):
        n = nombre.lower()
        if any(k in n for k in ["pantalon", "jean"]): return "👖"
        if any(k in n for k in ["short", "bermuda"]): return "🩳"
        if any(k in n for k in ["vestido", "falda"]): return "👗"
        if any(k in n for k in ["sueter", "suéter"]): return "🧥"
        if any(k in n for k in ["camisa", "franela", "top", "blusa"]): return "👚"
        return "☷"

    def crear_tarjeta(self, producto, fila, columna):
        try:
            if len(producto) == 6:
                id_p, nombre, marca, p_c, precio, stock = producto
            else:
                nombre, marca, p_c, precio, stock = producto
        except Exception:
            return 

        try:
            stock = int(stock)
            precio = float(precio)
        except (ValueError, TypeError):
            stock, precio = 0, 0.0

        if stock <= 0:
            c_fuerte, c_fondo, t_stock = ("#E11D48", "#FFF1F2", "Agotado")
        elif stock <= 5:
            c_fuerte, c_fondo, t_stock = ("#D97706", "#FFFBEB", f"{stock} unidades")
        else:
            c_fuerte, c_fondo, t_stock = ("#059669", "#ECFDF5", f"{stock} disponibles")

        card = ctk.CTkFrame(self.scroll_container, fg_color="white", corner_radius=20, border_width=1, border_color="#F1F5F9")
        card.grid(row=fila, column=columna, padx=15, pady=15, sticky="nsew")

        simbolo = self.obtener_simbolo_por_nombre(nombre)
        ctk.CTkLabel(card, text=simbolo, font=("Segoe UI", 50), text_color="#000000").pack(pady=(20, 5))

        ctk.CTkLabel(card, text=str(nombre).upper(), font=("Segoe UI", 14, "bold"), text_color="#1E293B").pack()
        ctk.CTkLabel(card, text=str(marca), font=("Segoe UI", 11), text_color="#94A3B8").pack()
        ctk.CTkLabel(card, text=f"${precio:,.2f}", font=("Segoe UI", 22, "bold"), text_color="#0F172A").pack(pady=(10, 2))

        try:
            app_principal = self.master.master
            tasa_bcv = getattr(app_principal, 'tasa_bcv', 36.50)
            tasa_pesos = getattr(app_principal, 'tasa_pesos', 3900.00)
        except Exception:
            tasa_bcv, tasa_pesos = 36.50, 3900.00

        ctk.CTkLabel(card, text=f"{precio * tasa_bcv:,.2f} Bs.", font=("Segoe UI", 12, "bold"), text_color="#2563EB").pack(pady=1)
        ctk.CTkLabel(card, text=f"{precio * tasa_pesos:,.0f} COP", font=("Segoe UI", 11, "italic"), text_color="#64748B").pack(pady=(1, 10))

        badge = ctk.CTkFrame(card, fg_color=c_fondo, corner_radius=12)
        badge.pack(pady=(0, 20), padx=20)
        ctk.CTkLabel(badge, text=t_stock, font=("Segoe UI", 11, "bold"), text_color=c_fuerte).pack(padx=15, pady=4)

    def cargar_tarjetas(self):
        for widget in self.scroll_container.winfo_children():
            widget.destroy()

        termino = self.entry_busqueda.get().lower()
        productos = self.db.obtener_productos()

        if not productos:
            lbl_vacio = ctk.CTkLabel(self.scroll_container, text="No hay productos registrados.", font=("Segoe UI", 14, "italic"), text_color="#94A3B8")
            lbl_vacio.grid(row=0, column=0, columnspan=4, pady=50)
            return

        fila, columna = 0, 0
        keywords = self.mapeo_categorias.get(self.filtro_actual, [])

        for p in productos:
            try:
                nombre_p = str(p[1]).lower() if len(p) == 6 else str(p[0]).lower()
                marca_p = str(p[2]).lower() if len(p) == 6 else str(p[1]).lower()
            except IndexError:
                continue

            match_categoria = True if not self.filtro_actual else any(k in nombre_p for k in keywords)
            match_busqueda = termino in nombre_p or termino in marca_p
            
            if match_categoria and match_busqueda:
                self.crear_tarjeta(p, fila, columna)
                columna += 1
                if columna > 3:
                    columna = 0
                    fila += 1