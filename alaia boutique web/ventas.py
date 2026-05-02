import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime

class VistaVentas(ctk.CTkFrame):
    def __init__(self, master, db, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db
        self.carrito = []
        self.configure(fg_color="#F1F5F9")

        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.f_izquierda = ctk.CTkFrame(self, fg_color="transparent")
        self.f_izquierda.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)

        self.lbl_titulo = ctk.CTkLabel(self.f_izquierda, text="Nueva Venta", font=("Segoe UI", 28, "bold"), text_color="#0F172A")
        self.lbl_titulo.pack(anchor="w", pady=(0, 20))

        self.f_search = ctk.CTkFrame(self.f_izquierda, fg_color="#1E293B", corner_radius=15, height=70)
        self.f_search.pack(fill="x", pady=(0, 20))
        self.f_search.pack_propagate(False)

        self.entry_busqueda = ctk.CTkEntry(self.f_search, placeholder_text="🔍 Buscar por prenda, marca o ID...", fg_color="transparent", border_width=0, font=("Segoe UI", 14), text_color="#10B981")
        self.entry_busqueda.pack(side="left", fill="both", expand=True, padx=20)
        self.entry_busqueda.bind("<KeyRelease>", self.filtrar_productos)

        self.scroll_resultados = ctk.CTkScrollableFrame(self.f_izquierda, fg_color="transparent")
        self.scroll_resultados.pack(fill="both", expand=True)

        self.f_derecha = ctk.CTkFrame(self, fg_color="#0F172A", corner_radius=20)
        self.f_derecha.grid(row=0, column=1, sticky="nsew", padx=(0, 20), pady=20)

        self.lbl_orden = ctk.CTkLabel(self.f_derecha, text="Detalle de Orden", font=("Segoe UI", 18, "bold"), text_color="white")
        self.lbl_orden.pack(pady=30)

        self.scroll_carrito = ctk.CTkScrollableFrame(self.f_derecha, fg_color="transparent")
        self.scroll_carrito.pack(fill="both", expand=True, padx=15)

        self.f_pago = ctk.CTkFrame(self.f_derecha, fg_color="transparent")
        self.f_pago.pack(fill="x", pady=20, padx=20)

        ctk.CTkLabel(self.f_pago, text="TOTAL NETO", font=("Segoe UI", 11, "bold"), text_color="#64748B").pack()
        
        self.lbl_total_num = ctk.CTkLabel(self.f_pago, text="$ 0.00", font=("Segoe UI", 36, "bold"), text_color="#10B981")
        self.lbl_total_num.pack(pady=(0, 20))

        self.btn_confirmar = ctk.CTkButton(self.f_pago, text="CONFIRMAR VENTA →", fg_color="#10B981", hover_color="#059669", text_color="#0F172A", height=55, font=("Segoe UI", 14, "bold"), corner_radius=12, command=self.procesar_venta)
        self.btn_confirmar.pack(fill="x")

        self.actualizar_lista_productos(self.db.obtener_productos())

    def obtener_icono(self, nombre):
        n = nombre.lower()
        if "pantalon" in n or "jean" in n: return "👖"
        if "vestido" in n: return "👗"
        if "gorra" in n: return "🧢"
        if "zapato" in n or "tenis" in n: return "👟"
        if "camisa" in n or "franela" in n: return "👕"
        return "🛍️"

    def crear_tarjeta_producto(self, producto):
        # AQUI ESTÁ LA SOLUCIÓN: Agregamos "imagen" al final
        id_p, nombre, marca, _, precio, stock, imagen = producto
        icono = self.obtener_icono(nombre)

        card = ctk.CTkFrame(self.scroll_resultados, fg_color="white", corner_radius=12, border_width=2, border_color="#E2E8F0", height=90)
        card.pack(fill="x", padx=10, pady=8)
        card.pack_propagate(False)

        avatar = ctk.CTkFrame(card, width=50, height=50, corner_radius=10, fg_color="#F8FAFC")
        avatar.pack(side="left", padx=15)
        ctk.CTkLabel(avatar, text=icono, font=("Segoe UI", 25)).place(relx=0.5, rely=0.5, anchor="center")

        info = ctk.CTkFrame(card, fg_color="transparent")
        info.pack(side="left", fill="y", padx=10)
        ctk.CTkLabel(info, text=nombre, font=("Segoe UI", 15, "bold"), text_color="#0F172A").pack(anchor="w", pady=(15, 0))
        ctk.CTkLabel(info, text=f"{marca} • Stock: {stock}", font=("Segoe UI", 12), text_color="#64748B").pack(anchor="w")

        ctk.CTkLabel(card, text=f"$ {precio:.2f}", font=("Segoe UI", 18, "bold"), text_color="#059669").pack(side="left", padx=30)

        btn_add = ctk.CTkButton(card, text="AGREGAR", width=100, height=35, fg_color="#0F172A", hover_color="#334155", corner_radius=8, font=("Segoe UI", 12, "bold"), command=lambda p=producto: self.agregar_al_carrito(p))
        btn_add.pack(side="right", padx=20)

    def agregar_al_carrito(self, producto):
        # AQUI ESTÁ LA SOLUCIÓN: Agregamos "imagen" al final
        id_p, nombre, _, _, precio, stock, imagen = producto
        for item in self.carrito:
            if item['id'] == id_p:
                if item['cantidad'] < stock:
                    item['cantidad'] += 1
                    self.actualizar_vista_carrito()
                    return
                messagebox.showwarning("Stock", "Límite de stock alcanzado.")
                return

        self.carrito.append({'id': id_p, 'nombre': nombre, 'precio': precio, 'cantidad': 1})
        self.actualizar_vista_carrito()

    def actualizar_vista_carrito(self):
        for w in self.scroll_carrito.winfo_children(): w.destroy()
        total = 0
        for item in self.carrito:
            subtotal = item['precio'] * item['cantidad']
            total += subtotal
            f = ctk.CTkFrame(self.scroll_carrito, fg_color="transparent")
            f.pack(fill="x", pady=5)
            ctk.CTkLabel(f, text=f"{item['cantidad']}x {item['nombre']}", text_color="white", font=("Segoe UI", 12)).pack(side="left")
            ctk.CTkLabel(f, text=f"${subtotal:.2f}", text_color="#10B981", font=("Segoe UI", 12, "bold")).pack(side="right")
        self.lbl_total_num.configure(text=f"$ {total:.2f}")

    def procesar_venta(self):
        if not self.carrito:
            messagebox.showwarning("Vacío", "El carrito está vacío.")
            return

        total = sum(item['precio'] * item['cantidad'] for item in self.carrito)
        if messagebox.askyesno("Venta", f"¿Confirmar venta por $ {total:.2f}?"):
            if self.db.registrar_venta(self.carrito, total):
                messagebox.showinfo("Éxito", "Venta realizada.")
                self.carrito = []
                self.actualizar_vista_carrito()
                self.actualizar_lista_productos(self.db.obtener_productos())
            else:
                messagebox.showerror("Error", "No se pudo registrar.")

    def actualizar_lista_productos(self, productos):
        for w in self.scroll_resultados.winfo_children(): w.destroy()
        for p in productos: self.crear_tarjeta_producto(p)

    def filtrar_productos(self, event):
        t = self.entry_busqueda.get().lower()
        filtrados = [p for p in self.db.obtener_productos() if t in p[1].lower() or t in p[2].lower()]
        self.actualizar_lista_productos(filtrados)