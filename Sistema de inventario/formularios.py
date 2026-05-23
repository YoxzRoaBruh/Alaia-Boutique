import customtkinter as ctk
from tkinter import messagebox

class VentanaNuevoProducto(ctk.CTkToplevel):
    def __init__(self, master, callback_guardar, **kwargs):
        super().__init__(master, **kwargs)
        self.title("Producto - Alaia Boutique")
        self.geometry("450x620")
        
        self.configure(fg_color="white")
        
        self.transient(master) 
        self.grab_set() 
        
        main_app = master.master if hasattr(master, 'master') else master
        self.tasa_bs = getattr(main_app, 'tasa_bcv', 36.50)
        self.tasa_cop = getattr(main_app, 'tasa_pesos', 3900.00)
        
        self.callback_guardar = callback_guardar
        self.setup_ui()
        
        self.after(100, self.focus_force)

    def setup_ui(self):
        self.main_frame = ctk.CTkScrollableFrame(self, fg_color="white")
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(self.main_frame, text="Descripción del Producto:", font=("Segoe UI", 12, "bold"), text_color="#1E293B").pack(anchor="w", pady=(10, 0))
        self.ent_nom = ctk.CTkEntry(self.main_frame, placeholder_text="Ej: Camisa Slim Fit", height=40, fg_color="white", text_color="#1E293B")
        self.ent_nom.pack(fill="x", pady=5)

        ctk.CTkLabel(self.main_frame, text="Marca / Categoría:", font=("Segoe UI", 12, "bold"), text_color="#1E293B").pack(anchor="w", pady=(10, 0))
        self.cb_mar = ctk.CTkComboBox(self.main_frame, values=["Zara", "Levi's", "Puma", "Nike", "Otras"], height=40, fg_color="white", text_color="#1E293B")
        self.cb_mar.pack(fill="x", pady=5)

        ctk.CTkLabel(self.main_frame, text="Precio de Entrada:", font=("Segoe UI", 12, "bold"), text_color="#1E293B").pack(anchor="w", pady=(15, 0))
        
        self.f_precio = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.f_precio.pack(fill="x", pady=5)

        self.ent_pre = ctk.CTkEntry(self.f_precio, placeholder_text="0.00", height=40, width=180, fg_color="white", text_color="#1E293B")
        self.ent_pre.pack(side="left", padx=(0, 10))
        self.ent_pre.bind("<KeyRelease>", self.actualizar_calculo_dolar)

        self.tipo_moneda = ctk.CTkOptionMenu(
            self.f_precio, 
            values=["USD ($)", "VES (Bs.)", "COP (Pesos)"],
            command=self.actualizar_calculo_dolar,
            height=40,
            fg_color="#2D3E50",
            button_color="#00BCD4",
            button_hover_color="#0097A7"
        )
        self.tipo_moneda.pack(side="left", fill="x", expand=True)

        # Etiqueta dinámica de control cambiario
        self.lbl_info_dolar = ctk.CTkLabel(
            self.main_frame, 
            text="Monto equivalente: $ 0.00", 
            font=("Segoe UI", 13, "bold"),
            text_color="#059669"
        )
        self.lbl_info_dolar.pack(pady=10)

        ctk.CTkLabel(self.main_frame, text="Cantidad en Existencia:", font=("Segoe UI", 12, "bold"), text_color="#1E293B").pack(anchor="w", pady=(15, 0))
        self.ent_sto = ctk.CTkEntry(self.main_frame, placeholder_text="0", height=40, fg_color="white", text_color="#1E293B")
        self.ent_sto.pack(fill="x", pady=5)

        self.btn_guardar = ctk.CTkButton(
            self, 
            text="💾 Guardar Cambios", 
            height=50, 
            font=("Segoe UI", 14, "bold"),
            fg_color="#00BCD4", 
            hover_color="#0097A7",
            command=self.enviar_datos
        )
        self.btn_guardar.pack(fill="x", padx=40, pady=25)

    def actualizar_calculo_dolar(self, event=None):
        """Calcula de manera inversa el costo ingresado convirtiéndolo a USD base"""
        try:
            texto_precio = self.ent_pre.get().strip()
            if not texto_precio:
                self.lbl_info_dolar.configure(text="Esperando monto válido...", text_color="#94A3B8")
                return 0.0

            monto = float(texto_precio)
            moneda = self.tipo_moneda.get()

            if "VES" in moneda:
                res = monto / self.tasa_bs
            elif "COP" in moneda:
                res = monto / self.tasa_cop
            else:
                res = monto
            
            self.lbl_info_dolar.configure(text=f"Monto equivalente: $ {res:.2f}", text_color="#059669")
            return res
        except ValueError:
            self.lbl_info_dolar.configure(text="⚠️ Error: Ingrese solo números", text_color="#E11D48")
            return -1.0

    def enviar_datos(self):
        """Valida rigurosamente la información antes de ejecutar el callback de inserción o edición"""
        nom = self.ent_nom.get().strip()
        mar = self.cb_mar.get()
        sto_raw = self.ent_sto.get().strip()
        
        precio_final_usd = self.actualizar_calculo_dolar()

        if not nom:
            messagebox.showwarning("Campo Faltante", "La descripción del producto es obligatoria.")
            return

        if precio_final_usd < 0:
            messagebox.showwarning("Dato Inválido", "Por favor rectifique el formato numérico del precio.")
            return

        if precio_final_usd == 0:
            messagebox.showwarning("Monto Requerido", "El precio del producto debe ser mayor a cero.")
            return

        # Validación estricta del stock para evitar enteros corruptos
        try:
            sto = int(sto_raw)
            if sto < 0: raise ValueError
        except ValueError:
            messagebox.showwarning("Cantidad Inválida", "La existencia debe ser un número entero positivo.")
            return

        exito = self.callback_guardar(nom, mar, precio_final_usd, sto)
        if exito:
            self.grab_release()
            self.destroy()