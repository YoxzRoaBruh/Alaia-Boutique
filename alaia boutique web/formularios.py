import customtkinter as ctk
from tkinter import messagebox, filedialog
import os
import shutil

TASA_BS = 36.50
TASA_COP = 3900.00

class VentanaNuevoProducto(ctk.CTkToplevel):
    def __init__(self, master, callback_guardar, **kwargs):
        super().__init__(master, **kwargs)
        self.title("Producto - Alaia Boutique")
        self.geometry("450x650")
        self.after(10, self.focus_force) 
        
        self.callback_guardar = callback_guardar
        self.ruta_imagen = "" # Aquí guardaremos la ruta
        self.setup_ui()

    def setup_ui(self):
        self.main_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(self.main_frame, text="Descripción del Producto:", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(10, 0))
        self.ent_nom = ctk.CTkEntry(self.main_frame, placeholder_text="Ej: Camisa Slim Fit", height=40)
        self.ent_nom.pack(fill="x", pady=5)

        ctk.CTkLabel(self.main_frame, text="Marca / Categoría:", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(10, 0))
        self.cb_mar = ctk.CTkComboBox(self.main_frame, values=["Zara", "Levi's", "Puma", "Nike", "Otras"], height=40)
        self.cb_mar.pack(fill="x", pady=5)

        ctk.CTkLabel(self.main_frame, text="Precio de Entrada:", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(15, 0))
        
        self.f_precio = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.f_precio.pack(fill="x", pady=5)

        self.ent_pre = ctk.CTkEntry(self.f_precio, placeholder_text="0.00", height=40, width=180)
        self.ent_pre.pack(side="left", padx=(0, 10))
        self.ent_pre.bind("<KeyRelease>", self.actualizar_calculo_dolar)

        self.tipo_moneda = ctk.CTkOptionMenu(
            self.f_precio, values=["USD ($)", "VES (Bs.)", "COP (Pesos)"],
            command=self.actualizar_calculo_dolar, height=40, fg_color="#1E293B", button_color="#0EA5E9"
        )
        self.tipo_moneda.pack(side="left", fill="x", expand=True)

        self.lbl_info_dolar = ctk.CTkLabel(self.main_frame, text="Monto equivalente: $ 0.00", font=("Segoe UI", 13, "bold"), text_color="#10B981")
        self.lbl_info_dolar.pack(pady=5)

        ctk.CTkLabel(self.main_frame, text="Cantidad en Existencia:", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(15, 0))
        self.ent_sto = ctk.CTkEntry(self.main_frame, placeholder_text="0", height=40)
        self.ent_sto.pack(fill="x", pady=5)

        # --- SECCIÓN DE IMAGEN NUEVA ---
        ctk.CTkLabel(self.main_frame, text="Fotografía para la Web:", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(15, 0))
        self.btn_img = ctk.CTkButton(self.main_frame, text="📸 Seleccionar Imagen", fg_color="#475569", height=40, command=self.seleccionar_imagen)
        self.btn_img.pack(fill="x", pady=5)

        self.btn_guardar = ctk.CTkButton(self, text="💾 Guardar Cambios", height=50, font=("Segoe UI", 14, "bold"),
                                         fg_color="#00BCD4", hover_color="#0097A7", command=self.enviar_datos)
        self.btn_guardar.pack(fill="x", padx=40, pady=25)

    def seleccionar_imagen(self):
        ruta_origen = filedialog.askopenfilename(title="Seleccionar foto de prenda", filetypes=[("Imágenes", "*.png;*.jpg;*.jpeg;*.webp")])
        if ruta_origen:
            # Creamos la carpeta donde Flask buscará las imágenes
            os.makedirs("static/imagenes", exist_ok=True)
            nombre_archivo = os.path.basename(ruta_origen)
            destino = os.path.join("static", "imagenes", nombre_archivo)
            
            try:
                shutil.copy(ruta_origen, destino)
                self.ruta_imagen = destino # Guardamos la ruta relativa para la DB
                self.btn_img.configure(text=f"✅ {nombre_archivo}", fg_color="#10B981")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo copiar la imagen: {e}")

    def actualizar_calculo_dolar(self, event=None):
        try:
            monto = float(self.ent_pre.get())
            moneda = self.tipo_moneda.get()
            if "VES" in moneda: res = monto / TASA_BS
            elif "COP" in moneda: res = monto / TASA_COP
            else: res = monto
            self.lbl_info_dolar.configure(text=f"Monto equivalente: $ {res:.2f}")
            return res
        except ValueError:
            self.lbl_info_dolar.configure(text="Esperando monto válido...")
            return 0.0

    def enviar_datos(self):
        nom = self.ent_nom.get()
        mar = self.cb_mar.get()
        sto = self.ent_sto.get()
        precio_final_usd = self.actualizar_calculo_dolar()

        if not nom or precio_final_usd <= 0:
            messagebox.showwarning("Atención", "Por favor completa el nombre y un precio válido.")
            return
            
        # OBLIGAMOS A PONER IMAGEN
        if not self.ruta_imagen:
            messagebox.showwarning("Falta Fotografía", "Debe seleccionar una imagen para que aparezca en el catálogo web.")
            return

        # Pasamos 5 parámetros al callback (añadimos la imagen)
        exito = self.callback_guardar(nom, mar, precio_final_usd, sto, self.ruta_imagen)
        if exito:
            self.destroy()