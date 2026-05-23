import customtkinter as ctk
from datetime import datetime
from tkinter import messagebox

class VistaDashboard(ctk.CTkFrame):
    def __init__(self, master, db, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db
        self.main_app = master  # Referencia a la app principal (donde residen las tasas globales)
        self.configure(fg_color="transparent")
        self.render_dashboard()

    def render_dashboard(self):
        """Construye y actualiza los componentes de la interfaz"""
        # Limpiar widgets anteriores si se está refrescando en caliente
        for widget in self.winfo_children():
            widget.destroy()

        # 1. Lógica de Bienvenida
        hora_actual = datetime.now().hour
        if 5 <= hora_actual < 12: saludo = "☀️ Buenos días"
        elif 12 <= hora_actual < 18: saludo = "⛅ Buenas tardes"
        else: saludo = "🌙 Buenas noches"

        # 2. Carga de Datos Segura
        productos_todos = self.db.obtener_productos()
        cantidad_criticos = len(self.db.obtener_stock_critico())
        
        # Cálculo del valor del inventario mitigando valores nulos o vacíos
        valor_inventario = 0.0
        for p in productos_todos:
            try:
                # Mapeo explícito según database.py: p[4] es precio_venta, p[5] es stock
                precio_v = float(p[4]) if p[4] else 0.0
                stock_v = int(p[5]) if p[5] else 0
                valor_inventario += (precio_v * stock_v)
            except (IndexError, ValueError):
                continue

        total_ventas_hoy = self.db.obtener_total_ventas_hoy()
        num_ventas_hoy = len(self.db.obtener_historial_ventas_hoy())

        # --- ENCABEZADO ---
        ctk.CTkLabel(self, text=f"{saludo}, Administrador", font=("Segoe UI", 28, "bold"), text_color="#1E293B").pack(anchor="w")
        ctk.CTkLabel(self, text="Resumen de tu sistema de inventario", font=("Segoe UI", 14), text_color="#64748B").pack(anchor="w", pady=(2, 25))

        # --- PANEL DE TARJETAS (Cards) ---
        self.f_cards = ctk.CTkFrame(self, fg_color="transparent")
        self.f_cards.pack(fill="x", pady=10)
        self.f_cards.grid_columnconfigure((0,1,2,3), weight=1)

        self.crear_card(0, "VENTAS HOY", f"$ {total_ventas_hoy:.2f}", f"{num_ventas_hoy} transacciones", "#00BCD4")
        self.crear_card(1, "PRODUCTOS", str(len(productos_todos)), "Modelos registrados", "#34495E")
        self.crear_card(2, "VALOR INVENTARIO", f"$ {valor_inventario:.2f}", "Capital en tienda", "#00BCD4")
        self.crear_card(3, "STOCK BAJO", str(cantidad_criticos), "Prendas críticas", "#34495E")

        # --- PANEL INFERIOR (Acciones y Estado) ---
        self.f_inf = ctk.CTkFrame(self, fg_color="transparent")
        self.f_inf.pack(fill="both", expand=True, pady=25)
        self.f_inf.grid_columnconfigure(0, weight=1, minsize=320)
        self.f_inf.grid_columnconfigure(1, weight=3)

        # COLUMNA IZQUIERDA: ACCIONES RÁPIDAS
        acc = ctk.CTkFrame(self.f_inf, fg_color="white", corner_radius=15, border_width=1, border_color="#E2E8F0")
        acc.grid(row=0, column=0, sticky="nsew", padx=(0, 20))
        
        ctk.CTkLabel(acc, text="ACCIONES RÁPIDAS", font=("Segoe UI", 11, "bold"), text_color="#94A3B8").pack(pady=20, padx=25, anchor="w")
        
        self.btn_venta_rapida = ctk.CTkButton(acc, text="🛒 Nueva Venta", fg_color="#2D3E50", height=50, corner_radius=10, font=("Segoe UI", 13, "bold"))
        self.btn_venta_rapida.pack(fill="x", padx=25, pady=8)
        
        self.btn_ir_inventario = ctk.CTkButton(acc, text="📦 Gestionar Inventario", fg_color="white", text_color="#2D3E50", border_width=1, border_color="#E2E8F0", height=50, corner_radius=10)
        self.btn_ir_inventario.pack(fill="x", padx=25, pady=8)

        # FILA DOBLE: TASAS Y REPORTES
        f_botones_finales = ctk.CTkFrame(acc, fg_color="transparent")
        f_botones_finales.pack(fill="x", padx=25, pady=8)
        f_botones_finales.grid_columnconfigure((0, 1), weight=1)

        self.btn_tasas = ctk.CTkButton(f_botones_finales, text="💱 Tasas", 
                                       fg_color="white", text_color="#2D3E50", 
                                       border_width=1, border_color="#E2E8F0", 
                                       height=50, corner_radius=10,
                                       command=self.abrir_tasas)
        self.btn_tasas.grid(row=0, column=0, padx=(0, 5), sticky="ew")

        self.btn_reportes = ctk.CTkButton(f_botones_finales, text="📊 Reportes", 
                                          fg_color="white", text_color="#2D3E50", 
                                          border_width=1, border_color="#E2E8F0", 
                                          height=50, corner_radius=10)
        self.btn_reportes.grid(row=0, column=1, padx=(5, 0), sticky="ew")
        
        # COLUMNA DERECHA: ESTADO OPERATIVO
        alt_frame = ctk.CTkFrame(self.f_inf, fg_color="white", corner_radius=15, border_width=1, border_color="#E2E8F0")
        alt_frame.grid(row=0, column=1, sticky="nsew")
        ctk.CTkLabel(alt_frame, text="ESTADO OPERATIVO", font=("Segoe UI", 11, "bold"), text_color="#94A3B8").pack(pady=20, padx=25, anchor="w")

        grid_alertas = ctk.CTkFrame(alt_frame, fg_color="transparent")
        grid_alertas.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        grid_alertas.grid_columnconfigure((0, 1), weight=1)

        self.crear_alerta(grid_alertas, 0, "🛒", "Ventas Hoy", f"{num_ventas_hoy} registradas", f"$ {total_ventas_hoy:.2f}", "#00BCD4", True)
        
        if cantidad_criticos > 0:
            self.crear_alerta(grid_alertas, 1, "⚠️", "Estado Inventario", f"{cantidad_criticos} productos en riesgo", "Reponer stock", "#E11D48", False)
        else:
            self.crear_alerta(grid_alertas, 1, "✔️", "Estado Inventario", "Stock optimizado", "Sincronizado", "#2ECC71", False)

    def crear_card(self, col, tit, val, sub, color):
        c = ctk.CTkFrame(self.f_cards, fg_color=color, corner_radius=15, height=140)
        c.grid(row=0, column=col, padx=8, sticky="nsew")
        c.pack_propagate(False)
        ctk.CTkLabel(c, text=tit, font=("Segoe UI", 10, "bold"), text_color="white").pack(pady=(20,0), padx=20, anchor="w")
        ctk.CTkLabel(c, text=val, font=("Segoe UI", 24, "bold"), text_color="white").pack(padx=20, anchor="w")
        ctk.CTkLabel(c, text=sub, font=("Segoe UI", 11), text_color="white").pack(padx=20, anchor="w")

    def crear_alerta(self, master, col, ico, tit, sub1, monto, color, es_venta):
        f = ctk.CTkFrame(master, fg_color="white", border_width=1, border_color="#F1F5F9", height=155)
        f.grid(row=0, column=col, padx=10, sticky="nsew")
        f.pack_propagate(False)
        ctk.CTkFrame(f, width=4, fg_color=color).place(x=0, y=0, relheight=1)
        
        ctk.CTkLabel(f, text=f"{ico} {tit}", font=("Segoe UI", 14, "bold"), text_color="#1E293B").place(x=20, y=15)
        ctk.CTkLabel(f, text=sub1, font=("Segoe UI", 12), text_color="#64748B").place(x=20, y=45)

        if es_venta:
            ctk.CTkLabel(f, text=monto, font=("Segoe UI", 12, "bold"), text_color="#16A34A").place(x=20, y=65)
            self.lbl_link = ctk.CTkLabel(f, text="Ver historial →", font=("Segoe UI", 11, "bold"), text_color="#00BCD4", cursor="hand2")
            self.lbl_link.place(x=20, y=95)
        else:
            if ico == "⚠️":
                btn_revisar = ctk.CTkButton(f, text="VERIFICAR ALMACÉN", 
                                            fg_color="#E11D48", hover_color="#BE123C",
                                            height=35, font=("Segoe UI", 11, "bold"),
                                            command=self.mostrar_detalles_criticos)
                btn_revisar.place(x=20, y=85, relwidth=0.8)
            else:
                ctk.CTkLabel(f, text=monto, font=("Segoe UI", 11, "bold"), text_color="#2ECC71").place(x=20, y=65)

    def mostrar_detalles_criticos(self):
        ventana = ctk.CTkToplevel(self)
        ventana.title("Alerta de Inventario")
        ventana.geometry("450x400")
        ventana.transient(self)
        ventana.grab_set()
        ventana.configure(fg_color="#F8FAFC")
        
        ctk.CTkLabel(ventana, text="⚠️ STOCK CRÍTICO", font=("Segoe UI", 20, "bold"), text_color="#E11D48").pack(pady=(20, 5))
        scroll = ctk.CTkScrollableFrame(ventana, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=20, pady=10)
        
        criticos = self.db.obtener_stock_critico()
        for p in criticos:
            item = ctk.CTkFrame(scroll, fg_color="white", corner_radius=10, border_width=1, border_color="#E2E8F0")
            item.pack(fill="x", pady=5)
            ctk.CTkLabel(item, text=p[0], font=("Segoe UI", 12, "bold"), text_color="#1E293B").pack(side="left", padx=15, pady=10)
            ctk.CTkLabel(item, text=f"Stock: {p[1]} uds", font=("Segoe UI", 11, "bold"), text_color="#E11D48").pack(side="right", padx=15)

    # --- NUEVA LOGICA: AJUSTE DINÁMICO DE TASAS DE CAMBIO ---
    def abrir_tasas(self):
        """Genera un modal flotante para modificar la tasa cambiaria del negocio"""
        ventana_tasas = ctk.CTkToplevel(self)
        ventana_tasas.title("Configuración de Tasas")
        ventana_tasas.geometry("380x300")
        ventana_tasas.transient(self)
        ventana_tasas.grab_set()
        ventana_tasas.resizable(False, False)

        # Recuperar valores actuales de la app madre o usar los fallbacks
        tasa_bs_actual = getattr(self.main_app, 'tasa_bcv', 36.50)
        tasa_cop_actual = getattr(self.main_app, 'tasa_pesos', 3900.00)

        ctk.CTkLabel(ventana_tasas, text="💱 Ajuste de Divisas", font=("Segoe UI", 18, "bold"), text_color="#1E293B").pack(pady=(20, 15))

        # Input Bolívares
        f_bs = ctk.CTkFrame(ventana_tasas, fg_color="transparent")
        f_bs.pack(fill="x", padx=30, pady=5)
        ctk.CTkLabel(f_bs, text="Tasa USD ➔ VES (Bs):", font=("Segoe UI", 12, "bold")).pack(side="left")
        ent_bs = ctk.CTkEntry(f_bs, width=120, height=35)
        ent_bs.pack(side="right")
        ent_bs.insert(0, str(tasa_bs_actual))

        # Input Pesos Colombianos
        f_cop = ctk.CTkFrame(ventana_tasas, fg_color="transparent")
        f_cop.pack(fill="x", padx=30, pady=5)
        ctk.CTkLabel(f_cop, text="Tasa USD ➔ COP ($):", font=("Segoe UI", 12, "bold")).pack(side="left")
        ent_cop = ctk.CTkEntry(f_cop, width=120, height=35)
        ent_cop.pack(side="right")
        ent_cop.insert(0, str(tasa_cop_actual))

        def guardar_tasas():
            try:
                nueva_bs = float(ent_bs.get())
                nueva_cop = float(ent_cop.get())
                
                if nueva_bs <= 0 or nueva_cop <= 0:
                    raise ValueError

                # Seteamos las variables en la app raíz para que los otros módulos las lean
                setattr(self.main_app, 'tasa_bcv', nueva_bs)
                setattr(self.main_app, 'tasa_pesos', nueva_cop)
                
                messagebox.showinfo("Éxito", "Tasas cambiarias actualizadas con éxito.")
                ventana_tasas.destroy()
                self.render_dashboard() # Forzamos refresco del panel
            except ValueError:
                messagebox.showerror("Error", "Por favor ingresa montos numéricos válidos mayores a cero.")

        ctk.CTkButton(ventana_tasas, text="Actualizar Divisas", fg_color="#00BCD4", hover_color="#0097A7", 
                      height=40, font=("Segoe UI", 12, "bold"), command=guardar_tasas).pack(fill="x", padx=30, pady=25)