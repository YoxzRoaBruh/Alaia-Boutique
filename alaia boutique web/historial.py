import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime, timedelta

# =========================================================
# CONFIGURACIÓN DE TASAS (Puedes cambiarlas aquí rápido)
# =========================================================
TASA_BS = 36.50  
TASA_COP = 3900.00

class VistaHistorial(ctk.CTkFrame):
    def __init__(self, master, db, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db
        self.configure(fg_color="#E2E8F0") 

        # --- ENCABEZADO ---
        self.f_header = ctk.CTkFrame(self, fg_color="transparent")
        self.f_header.pack(fill="x", padx=30, pady=(20, 10))

        self.titulo = ctk.CTkLabel(self.f_header, text="📜 Historial de Ventas", 
                                   font=("Segoe UI", 28, "bold"), text_color="#0F172A")
        self.titulo.pack(side="left")

        # --- PANEL DE CONTROL ---
        self.f_filtros = ctk.CTkFrame(self, fg_color="white", corner_radius=15, height=110) # Un poco más alto
        self.f_filtros.pack(fill="x", padx=30, pady=10)
        self.f_filtros.pack_propagate(False)

        # Botones de navegación rápida
        self.f_botones = ctk.CTkFrame(self.f_filtros, fg_color="transparent")
        self.f_botones.pack(side="left", padx=20)

        ctk.CTkLabel(self.f_botones, text="Navegación Rápida:", font=("Segoe UI", 11, "bold"), text_color="#64748B").pack(pady=(5, 2))

        self.btn_hoy = ctk.CTkButton(self.f_botones, text="Hoy", width=90, height=32,
                                     fg_color="#1E293B", text_color="white", font=("Segoe UI", 12, "bold"),
                                     command=lambda: self.set_fecha_auto(0))
        self.btn_hoy.pack(side="left", padx=5)

        self.btn_ayer = ctk.CTkButton(self.f_botones, text="Ayer", width=90, height=32,
                                      fg_color="#475569", text_color="white", font=("Segoe UI", 12, "bold"),
                                      command=lambda: self.set_fecha_auto(1))
        self.btn_ayer.pack(side="left", padx=5)

        # Entrada Manual
        self.entry_fecha = ctk.CTkEntry(self.f_filtros, width=150, height=38, 
                                          fg_color="#0F172A", text_color="#10B981", 
                                          font=("Segoe UI", 14, "bold"), border_color="#334155")
        self.entry_fecha.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.entry_fecha.pack(side="left", padx=20, pady=30)

        self.btn_buscar = ctk.CTkButton(self.f_filtros, text="🔍 Buscar", width=100, height=38,
                                        fg_color="#0EA5E9", hover_color="#0284C7",
                                        text_color="white", font=("Segoe UI", 13, "bold"),
                                        command=self.cargar_historial)
        self.btn_buscar.pack(side="left", padx=5)

        # --- SECCIÓN DEL TOTAL MULTIMONEDA (ACTUALIZADA) ---
        self.f_total = ctk.CTkFrame(self.f_filtros, fg_color="transparent")
        self.f_total.pack(side="right", padx=30)

        ctk.CTkLabel(self.f_total, text="Total del día:", font=("Segoe UI", 11, "bold"), text_color="#64748B").pack(anchor="e")
        
        self.lbl_recaudado = ctk.CTkLabel(self.f_total, text="$ 0.00", font=("Segoe UI", 26, "bold"), text_color="#059669")
        self.lbl_recaudado.pack(anchor="e")

        # Etiqueta para Bs y COP (Nueva)
        self.lbl_multimoneda = ctk.CTkLabel(self.f_total, text="Bs. 0.00  |  COP 0", 
                                            font=("Segoe UI", 12, "bold"), text_color="#475569")
        self.lbl_multimoneda.pack(anchor="e")

        # --- CONTENEDOR DE RESULTADOS ---
        self.scroll_historial = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_historial.pack(fill="both", expand=True, padx=20, pady=10)

        self.cargar_historial()

    def set_fecha_auto(self, dias_atras):
        nueva_fecha = (datetime.now() - timedelta(days=dias_atras)).strftime("%Y-%m-%d")
        self.entry_fecha.delete(0, "end")
        self.entry_fecha.insert(0, nueva_fecha)
        self.cargar_historial()

    def cargar_historial(self):
        fecha = self.entry_fecha.get()
        for w in self.scroll_historial.winfo_children():
            w.destroy()

        try:
            ventas = self.db.obtener_ventas_por_fecha(fecha) 
            total_dia_usd = 0

            if not ventas:
                ctk.CTkLabel(self.scroll_historial, text=f"No hay ventas registradas el {fecha}", 
                               font=("Segoe UI", 16, "bold"), text_color="#64748B").pack(pady=80)
                self.lbl_recaudado.configure(text="$ 0.00")
                self.lbl_multimoneda.configure(text="Bs. 0.00  |  COP 0")
                return

            for v in ventas:
                id_v, f_completa, prods, total = v
                total_dia_usd += total
                
                card = ctk.CTkFrame(self.scroll_historial, fg_color="white", corner_radius=12, 
                                    border_width=2, border_color="#CBD5E1")
                card.pack(fill="x", padx=15, pady=8)

                hora = f_completa.split(" ")[1] if " " in f_completa else "--:--:--"

                ctk.CTkLabel(card, text=f"#{id_v:03}", font=("Segoe UI", 13, "bold"), text_color="#1E293B", width=60).pack(side="left", padx=15)
                ctk.CTkLabel(card, text=hora, font=("Segoe UI", 12, "bold"), text_color="#475569", width=90).pack(side="left")

                ctk.CTkLabel(card, text=prods[:70] + "..." if len(prods)>70 else prods, 
                               font=("Segoe UI", 14, "bold"), 
                               text_color="#0F172A", 
                               anchor="w").pack(side="left", padx=25, fill="x", expand=True)

                # --- PANEL DE PRECIOS EN LA TARJETA ---
                f_precio_card = ctk.CTkFrame(card, fg_color="transparent")
                f_precio_card.pack(side="right", padx=30)

                # Precio en Dólares (Verde)
                ctk.CTkLabel(f_precio_card, text=f"$ {total:.2f}", 
                             font=("Segoe UI", 18, "bold"), text_color="#059669").pack()
                
                # Precio en Bolívares (Gris pequeño)
                ctk.CTkLabel(f_precio_card, text=f"Bs. {total * TASA_BS:,.2f}", 
                             font=("Segoe UI", 10, "bold"), text_color="#64748B").pack()

            # --- ACTUALIZACIÓN DE TOTALES SUPERIORES ---
            total_bs = total_dia_usd * TASA_BS
            total_cop = total_dia_usd * TASA_COP

            self.lbl_recaudado.configure(text=f"$ {total_dia_usd:.2f}")
            self.lbl_multimoneda.configure(text=f"Bs. {total_bs:,.2f}  |  COP {total_cop:,.0f}")

        except Exception as e:
            messagebox.showerror("Error", f"Error en historial: {e}")