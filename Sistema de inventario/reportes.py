import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime
import pandas as pd

class VistaReportes(ctk.CTkFrame):
    def __init__(self, master, db, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db
        self.configure(fg_color="transparent")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#FFFFFF", foreground="#1E293B", fieldbackground="#FFFFFF", rowheight=35)
        style.configure("Treeview.Heading", background="#F1F5F9", foreground="#475569", relief="flat", font=("Segoe UI", 11, "bold"))
        style.map("Treeview", background=[('selected', '#00BCD4')])

        try:
            main_app = master.master if hasattr(master, 'master') else master
            self.tasa_bs = getattr(main_app, 'tasa_bcv', 36.50)
            self.tasa_cop = getattr(main_app, 'tasa_pesos', 3900.00)
        except Exception:
            self.tasa_bs = 36.50
            self.tasa_cop = 3900.00

        self.header = ctk.CTkFrame(self, fg_color="transparent")
        self.header.pack(fill="x", pady=(0, 15))
        ctk.CTkLabel(self.header, text="📊 Panel de Control Administrativo", font=("Segoe UI", 24, "bold"), text_color="#1E293B").pack(side="left")
        self.btn_update = ctk.CTkButton(self.header, text="🔄 Actualizar Datos", width=140, height=35, font=("Segoe UI", 12, "bold"), command=self.refrescar_pantalla, fg_color="#00BCD4", hover_color="#0097A7")
        self.btn_update.pack(side="right")

        self.f_cards = ctk.CTkFrame(self, fg_color="white", corner_radius=15)
        self.f_cards.pack(fill="x", pady=(0, 15))
        self.render_cards_financieras()

        self.tabview = ctk.CTkTabview(self, fg_color="white", segmented_button_selected_color="#00BCD4", segmented_button_selected_hover_color="#0097A7", text_color="#64748B", corner_radius=15)
        self.tabview.pack(fill="both", expand=True, pady=5)

        self.tab_ventas = self.tabview.add("💰 Finanzas y Caja")
        self.tab_stock = self.tabview.add("📦 Control de Stock")
        self.tab_rendimiento = self.tabview.add("🔥 Rendimiento")

        self.setup_tab_finanzas()
        self.setup_tab_stock()
        self.setup_tab_rendimiento()
        self.refrescar_pantalla()

    def render_cards_financieras(self):
        for widget in self.f_cards.winfo_children(): widget.destroy()
        datos = self.obtener_totales_reales()
        cols = ctk.CTkFrame(self.f_cards, fg_color="transparent")
        cols.pack(fill="x", padx=15, pady=15)
        cols.grid_columnconfigure((0, 1, 2), weight=1)
        self.crear_card(cols, 0, "CAJA USD (BASE)", f"$ {datos['total']:.2f}", "#10B981")
        self.crear_card(cols, 1, "EVALUADO EN BS", f"Bs. {datos['total']*self.tasa_bs:,.2f}", "#2563EB")
        self.crear_card(cols, 2, "EVALUADO EN COP", f"{datos['total']*self.tasa_cop:,.0f} COP", "#EA580C")

    def crear_card(self, master, col, titulo, valor, color):
        f = ctk.CTkFrame(master, fg_color="#F8FAFC", corner_radius=12, border_color="#E2E8F0", border_width=1)
        f.grid(row=0, column=col, padx=8, sticky="nsew")
        ctk.CTkLabel(f, text=titulo, font=("Segoe UI", 11, "bold"), text_color="#64748B").pack(pady=(12, 2))
        ctk.CTkLabel(f, text=valor, font=("Segoe UI", 22, "bold"), text_color=color).pack(pady=(0, 12))

    def setup_tab_finanzas(self):
        f_top = ctk.CTkFrame(self.tab_ventas, fg_color="transparent")
        f_top.pack(fill="x", padx=15, pady=10)
        ctk.CTkLabel(f_top, text="Filtrar por:", font=("Segoe UI", 12, "bold"), text_color="#64748B").pack(side="left", padx=5)
        self.cb_filtro_fecha = ctk.CTkComboBox(f_top, values=["Ventas de Hoy", "Esta Semana", "Este Mes"], height=35, fg_color="#FFFFFF", border_color="#E2E8F0", text_color="#1E293B", command=lambda e: self.refrescar_pantalla())
        self.cb_filtro_fecha.pack(side="left", padx=5)
        self.btn_cierre = ctk.CTkButton(f_top, text="🔒 Cerrar Caja", fg_color="#E11D48", hover_color="#BE123C", font=("Segoe UI", 12, "bold"), height=35, command=self.ejecutar_cierre_caja)
        self.btn_cierre.pack(side="right", padx=5)
        f_cuerpo = ctk.CTkFrame(self.tab_ventas, fg_color="transparent")
        f_cuerpo.pack(fill="both", expand=True, padx=15, pady=10)
        f_tabla = ctk.CTkFrame(f_cuerpo, fg_color="white", corner_radius=10, border_color="#E2E8F0", border_width=1)
        f_tabla.pack(side="left", fill="both", expand=True, padx=(0, 10))
        self.tabla_ventas = ttk.Treeview(f_tabla, columns=("ID", "Fecha", "Monto", "Pago"), show='headings', height=6)
        for col in ("ID", "Fecha", "Monto", "Pago"):
            self.tabla_ventas.heading(col, text=col.upper())
            self.tabla_ventas.column(col, width=100, anchor="center")
        self.tabla_ventas.pack(fill="both", expand=True, padx=5, pady=5)
        f_ganancia = ctk.CTkFrame(f_cuerpo, fg_color="#F8FAFC", border_color="#E2E8F0", border_width=1, width=240)
        f_ganancia.pack(side="right", fill="y", padx=5)
        f_ganancia.pack_propagate(False)
        ctk.CTkLabel(f_ganancia, text="GANANCIA NETA", font=("Segoe UI", 13, "bold"), text_color="#64748B").pack(pady=(20, 5))
        self.lbl_ganancia_neta = ctk.CTkLabel(f_ganancia, text="$ 0.00", font=("Segoe UI", 32, "bold"), text_color="#059669")
        self.lbl_ganancia_neta.pack(pady=(0, 5))
        ctk.CTkLabel(f_ganancia, text="Margen estimado (40%)", font=("Segoe UI", 10), text_color="#94A3B8").pack(pady=(0, 30))
        ctk.CTkButton(f_ganancia, text="📄 Exportar Excel", fg_color="#1E293B", 
              hover_color="#334155", font=("Segoe UI", 11, "bold"), 
              height=40, corner_radius=8, command=self.exportar_excel).pack(side="bottom", pady=20, padx=20, fill="x")

    def setup_tab_stock(self):
        f_cuerpo = ctk.CTkFrame(self.tab_stock, fg_color="transparent")
        f_cuerpo.pack(fill="both", expand=True, padx=15, pady=15)
        f_cuerpo.grid_columnconfigure((0, 1), weight=1)
        f_izq = ctk.CTkFrame(f_cuerpo, fg_color="transparent")
        f_izq.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        ctk.CTkLabel(f_izq, text="⚠️ Alerta Crítica", font=("Segoe UI", 13, "bold"), text_color="#E11D48").pack(anchor="w", pady=5)
        self.tabla_bajo_stock = ttk.Treeview(f_izq, columns=("Prod", "Cant"), show='headings', height=8)
        self.tabla_bajo_stock.heading("Prod", text="PRODUCTO"); self.tabla_bajo_stock.heading("Cant", text="STOCK")
        self.tabla_bajo_stock.pack(fill="both", expand=True)
        f_der = ctk.CTkFrame(f_cuerpo, fg_color="transparent")
        f_der.grid(row=0, column=1, padx=(10, 0), sticky="nsew")
        ctk.CTkLabel(f_der, text="📋 Historial", font=("Segoe UI", 13, "bold"), text_color="#1E293B").pack(anchor="w", pady=5)
        self.tabla_movimientos = ttk.Treeview(f_der, columns=("Fecha", "Tipo", "Cant"), show='headings', height=8)
        self.tabla_movimientos.heading("Fecha", text="FECHA"); self.tabla_movimientos.heading("Tipo", text="MOV"); self.tabla_movimientos.heading("Cant", text="UDS")
        self.tabla_movimientos.pack(fill="both", expand=True)

    def setup_tab_rendimiento(self):
        f_cuerpo = ctk.CTkFrame(self.tab_rendimiento, fg_color="transparent")
        f_cuerpo.pack(fill="both", expand=True, padx=20, pady=15)
        self.tabla_top = ttk.Treeview(f_cuerpo, columns=("Rank", "Prenda", "Vendidos"), show='headings', height=5)
        self.tabla_top.heading("Rank", text="POS"); self.tabla_top.heading("Prenda", text="PRODUCTO"); self.tabla_top.heading("Vendidos", text="TOTAL")
        self.tabla_top.pack(fill="both", expand=True, pady=10)

    def refrescar_pantalla(self):
        for i in self.tabla_ventas.get_children(): self.tabla_ventas.delete(i)
        ventas = self.db.obtener_ventas_filtradas(self.cb_filtro_fecha.get())
        total = 0
        for v in ventas:
            self.tabla_ventas.insert("", "end", values=(f"#{v[0]}", v[1], f"$ {v[3]:.2f}", "Efectivo"))
            total += float(v[3])
        self.lbl_ganancia_neta.configure(text=f"$ {total * 0.40:,.2f}")
        self.cargar_datos_stock()
        self.cargar_top_productos()
        self.render_cards_financieras()

    def cargar_datos_stock(self):
        for i in self.tabla_bajo_stock.get_children(): self.tabla_bajo_stock.delete(i)
        self.tabla_bajo_stock.tag_configure('critico', foreground='red')
        self.tabla_bajo_stock.tag_configure('bajo', foreground='orange')
        for p in self.db.obtener_productos():
            cant = int(p[5])
            if cant <= 3:
                self.tabla_bajo_stock.insert("", "end", values=(f"{p[1]} ({p[2]})", f"{cant} uds"), tags=('critico' if cant == 0 else 'bajo',))

    def cargar_top_productos(self):
        for i in self.tabla_top.get_children(): self.tabla_top.delete(i)
        self.tabla_top.insert("", "end", values=("#1", "Jean Dama", "42"))

    def ejecutar_cierre_caja(self):
        if messagebox.askyesno("Cierre", "¿Procesar arqueo?"):
            messagebox.showinfo("Éxito", "Cierre consolidado.")

    def obtener_totales_reales(self):
        try:
            ventas = self.db.obtener_historial_ventas()
            return {'total': sum(float(v[3]) for v in ventas) if ventas else 0.0}
        except: return {'total': 0.0}
    
    def exportar_excel(self):
        # 1. Obtenemos los datos de la tabla
        columnas = ("ID", "Fecha", "Monto", "Pago")
        datos = []
        
        for item in self.tabla_ventas.get_children():
            datos.append(self.tabla_ventas.item(item)['values'])
        
        if not datos:
            messagebox.showwarning("Aviso", "No hay datos para exportar.")
            return

        # 2. Creamos un DataFrame
        df = pd.DataFrame(datos, columns=columnas)
        
        # 3. Guardamos el archivo
        nombre_archivo = f"Reporte_Ventas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        try:
            df.to_excel(nombre_archivo, index=False)
            messagebox.showinfo("Éxito", f"Reporte guardado como: {nombre_archivo}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el archivo: {e}")