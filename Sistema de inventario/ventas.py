import customtkinter as ctk
from tkinter import messagebox

class VistaVentas(ctk.CTkFrame):
    def __init__(self, master, db, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db
        self.carrito = []
        self.configure(fg_color="#F1F5F9")
        
        self.bind("<Button-1>", lambda event: self.focus_set())

        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=1, minsize=360)
        self.grid_rowconfigure(0, weight=1)

        self.f_izquierda = ctk.CTkFrame(self, fg_color="transparent")
        self.f_izquierda.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        self.f_izquierda.bind("<Button-1>", lambda event: self.focus_set())

        self.lbl_titulo = ctk.CTkLabel(self.f_izquierda, text="Nueva Venta", 
                                       font=("Segoe UI", 28, "bold"), text_color="#0F172A")
        self.lbl_titulo.pack(anchor="w", pady=(0, 20))

        self.f_search = ctk.CTkFrame(self.f_izquierda, fg_color="#1E293B", corner_radius=15, height=60)
        self.f_search.pack(fill="x", pady=(0, 20))
        self.f_search.pack_propagate(False)
        self.f_search.bind("<Button-1>", lambda event: self.entry_busqueda.focus_set())

        self.entry_busqueda = ctk.CTkEntry(self.f_search, placeholder_text="🔍 Buscar por prenda, marca...",
                                           fg_color="transparent", border_width=0,
                                           font=("Segoe UI", 14), text_color="#10B981")
        self.entry_busqueda.pack(side="left", fill="both", expand=True, padx=20)
        self.entry_busqueda.bind("<KeyRelease>", self.filtrar_productos)

        self.scroll_resultados = ctk.CTkScrollableFrame(self.f_izquierda, fg_color="transparent")
        self.scroll_resultados.pack(fill="both", expand=True)
        self.scroll_resultados.bind("<Button-1>", lambda event: self.focus_set())

        self.f_derecha = ctk.CTkFrame(self, fg_color="#0F172A", corner_radius=20)
        self.f_derecha.grid(row=0, column=1, sticky="nsew", padx=(0, 20), pady=20)
        self.f_derecha.bind("<Button-1>", lambda event: self.focus_set())

        self.lbl_orden = ctk.CTkLabel(self.f_derecha, text="Detalle de Orden", 
                                      font=("Segoe UI", 18, "bold"), text_color="white")
        self.lbl_orden.pack(pady=(25, 15))

        self.scroll_carrito = ctk.CTkScrollableFrame(self.f_derecha, fg_color="transparent")
        self.scroll_carrito.pack(fill="both", expand=True, padx=15)
        self.scroll_carrito.bind("<Button-1>", lambda event: self.focus_set())

        self.f_pago = ctk.CTkFrame(self.f_derecha, fg_color="transparent")
        self.f_pago.pack(fill="x", pady=20, padx=20)

        ctk.CTkLabel(self.f_pago, text="TOTAL NETO", font=("Segoe UI", 11, "bold"), text_color="#64748B").pack()
        
        self.lbl_total_num = ctk.CTkLabel(self.f_pago, text="$ 0.00", 
                                          font=("Segoe UI", 36, "bold"), text_color="#10B981")
        self.lbl_total_num.pack(pady=(0, 15))

        self.btn_confirmar = ctk.CTkButton(self.f_pago, text="CONFIRMAR VENTA →", 
                                           fg_color="#10B981", hover_color="#059669",
                                           text_color="#0F172A", height=55, 
                                           font=("Segoe UI", 14, "bold"), corner_radius=12,
                                           command=self.procesar_venta)
        self.btn_confirmar.pack(fill="x")

        self.refrescar_catalogo()

    def obtener_icono(self, nombre):
        n = nombre.lower()
        if "pantalon" in n or "jean" in n: return "👖"
        if "short" in n or "bermuda" in n: return "🩳"
        if "vestido" in n or "falda" in n: return "👗"
        if "camisa" in n or "franela" in n or "top" in n or "blusa" in n: return "👕"
        if "sueter" in n or "suéter" in n: return "🧥"
        return "☷"

    def refrescar_catalogo(self):
        productos = self.db.obtener_productos()
        self.actualizar_lista_productos(productos)

    def crear_tarjeta_producto(self, producto):
        id_p, nombre, marca, _, precio, stock = producto
        icono = self.obtener_icono(nombre)

        fuera_de_stock = (stock <= 0)
        bg_card = "#F8FAFC" if fuera_de_stock else "white"
        txt_color_stock = "#E11D48" if fuera_de_stock else "#64748B"

        card = ctk.CTkFrame(self.scroll_resultados, fg_color=bg_card, corner_radius=12, 
                            border_width=2, border_color="#E2E8F0", height=90)
        card.pack(fill="x", padx=10, pady=6)
        card.pack_propagate(False)

        avatar = ctk.CTkFrame(card, width=50, height=50, corner_radius=10, fg_color="#F1F5F9")
        avatar.pack(side="left", padx=15)
        ctk.CTkLabel(avatar, text=icono, font=("Segoe UI", 24), text_color="#000000").place(relx=0.5, rely=0.5, anchor="center")

        info = ctk.CTkFrame(card, fg_color="transparent")
        info.pack(side="left", fill="y", padx=10)
        ctk.CTkLabel(info, text=nombre, font=("Segoe UI", 14, "bold"), text_color="#0F172A").pack(anchor="w", pady=(12, 0))
        ctk.CTkLabel(info, text=f"{marca} • Stock: {stock}", font=("Segoe UI", 11), text_color=txt_color_stock).pack(anchor="w")

        ctk.CTkLabel(card, text=f"$ {precio:.2f}", font=("Segoe UI", 16, "bold"), text_color="#059669").pack(side="left", padx=20)

        btn_add = ctk.CTkButton(
            card, 
            text="AGREGAR" if not fuera_de_stock else "AGOTADO", 
            width=90, height=35, 
            fg_color="#0F172A" if not fuera_de_stock else "#94A3B8", 
            hover_color="#334155",
            state="normal" if not fuera_de_stock else "disabled",
            corner_radius=8, font=("Segoe UI", 11, "bold"),
            command=lambda p=producto: self.agregar_al_carrito(p)
        )
        btn_add.pack(side="right", padx=15)

    def agregar_al_carrito(self, producto):
        id_p, nombre, _, _, precio, stock = producto
        for item in self.carrito:
            if item['id'] == id_p:
                if item['cantidad'] < stock:
                    item['cantidad'] += 1
                    self.actualizar_vista_carrito()
                else:
                    messagebox.showwarning("Límite", "Stock insuficiente.")
                return
        if stock > 0:
            self.carrito.append({'id': id_p, 'nombre': nombre, 'precio': precio, 'cantidad': 1})
            self.actualizar_vista_carrito()

    def remover_del_carrito(self, id_p):
        for item in self.carrito:
            if item['id'] == id_p:
                if item['cantidad'] > 1:
                    item['cantidad'] -= 1
                else:
                    self.carrito.remove(item)
                break
        self.actualizar_vista_carrito()

    def actualizar_vista_carrito(self):
        for w in self.scroll_carrito.winfo_children(): w.destroy()
        total = 0.0
        for item in self.carrito:
            subtotal = item['precio'] * item['cantidad']
            total += subtotal
            f = ctk.CTkFrame(self.scroll_carrito, fg_color="transparent")
            f.pack(fill="x", pady=6)
            btn_del = ctk.CTkButton(f, text="✕", width=20, height=20, fg_color="#EA580C", 
                                    hover_color="#DC2626", text_color="white", corner_radius=5,
                                    font=("Segoe UI", 9, "bold"),
                                    command=lambda i=item['id']: self.remover_del_carrito(i))
            btn_del.pack(side="left", padx=(0, 8))
            ctk.CTkLabel(f, text=f"{item['cantidad']}x {item['nombre']}", text_color="white", font=("Segoe UI", 12)).pack(side="left")
            ctk.CTkLabel(f, text=f"${subtotal:.2f}", text_color="#10B981", font=("Segoe UI", 12, "bold")).pack(side="right")
        self.lbl_total_num.configure(text=f"$ {total:.2f}")

    def procesar_venta(self):
        if not self.carrito:
            messagebox.showwarning("Carrito Vacío", "No hay artículos.")
            return
        total = sum(item['precio'] * item['cantidad'] for item in self.carrito)
        tasa = getattr(self.master, 'tasa_bcv', 36.50)
        if messagebox.askyesno("Confirmar", f"¿Cobrar $ {total:.2f}?"):
            try:
                if self.db.registrar_venta(self.carrito, total, tasa):
                    messagebox.showinfo("Éxito", "Venta procesada.")
                    self.carrito = []
                    self.actualizar_vista_carrito()
                    self.refrescar_catalogo()
            except Exception as e:
                messagebox.showerror("Error", f"Fallo: {e}")

    def actualizar_lista_productos(self, productos):
        for w in self.scroll_resultados.winfo_children(): w.destroy()
        if not productos:
            ctk.CTkLabel(self.scroll_resultados, text="Sin resultados.", font=("Segoe UI", 13, "italic"), text_color="#64748B").pack(pady=30)
            return
        for p in productos: 
            self.crear_tarjeta_producto(p)

    def filtrar_productos(self, event):
        t = self.entry_busqueda.get().lower().strip()
        if not t:
            self.refrescar_catalogo()
            return
        filtrados = [p for p in self.db.obtener_productos() if t in p[1].lower() or t in p[2].lower() or t in str(p[0])]
        self.actualizar_lista_productos(filtrados)