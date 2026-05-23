import customtkinter as ctk
from interfaz import InterfazPrincipal
from dashboard import VistaDashboard
from gestion_productos import VistaGestionProductos
from ventas import VistaVentas  
from database import Database
from historial import VistaHistorial 
from inventario_general import VistaInventarioGeneral 
from reportes import VistaReportes 

class Aplicacion:
    def __init__(self):
        self.db = Database()
        self.tasa_bcv = 36.50
        self.tasa_pesos = 3900.00
        self.cargar_configuracion()
        self.root = InterfazPrincipal()
        
        self.root.btn_inicio.configure(command=self.mostrar_dashboard)
        self.root.btn_productos.configure(command=self.mostrar_gestion_productos)
        self.root.btn_ventas.configure(command=self.mostrar_ventas)
        self.root.btn_historial.configure(command=self.mostrar_historial)
        self.root.btn_inventario.configure(command=self.mostrar_inventario_general) 
        self.root.btn_reportes.configure(command=self.mostrar_sala_reportes) 
        
        self.mostrar_dashboard()
    
    def cargar_configuracion(self):
        import json
        import os
        if os.path.exists("config.json"):
            try:
                with open("config.json", "r") as f:
                    config = json.load(f)
                    self.tasa_bcv = config.get("tasa_bcv", 36.50)
                    self.tasa_pesos = config.get("tasa_pesos", 3900.00)
            except Exception as e:
                print(f"Error cargando config.json: {e}")

    def guardar_configuracion(self):
        import json
        config = {
            "tasa_bcv": self.tasa_bcv,
            "tasa_pesos": self.tasa_pesos
        }
        with open("config.json", "w") as f:
            json.dump(config, f)    
    
    def verificar_datos_iniciales(self):
        if not self.db.obtener_productos():
            productos_demo = [
                ("Camisa Slim Fit", "Zara", 12.0, 25.0, 10),
                ("Jean Azul", "Levi's", 20.0, 45.0, 3),
                ("Gorra Deportiva", "Nike", 8.0, 15.0, 20)
            ]
            for p in productos_demo:
                self.db.insertar_producto(*p)

    def mostrar_dashboard(self):
        self.root.limpiar_pantalla()
        self.root.resaltar_boton(self.root.btn_inicio)
        
        self.dash = VistaDashboard(self.root.contenedor_vistas, db=self.db)
        self.dash.pack(fill="both", expand=True)
        
        self.dash.btn_venta_rapida.configure(command=self.mostrar_ventas)
        self.dash.btn_ir_inventario.configure(command=self.mostrar_inventario_general)
        self.dash.btn_reportes.configure(command=self.mostrar_sala_reportes)
        
        if hasattr(self.dash, 'btn_tasas'):
            self.dash.btn_tasas.configure(command=self.abrir_ventana_tasas)
        
        if hasattr(self.dash, 'lbl_link'):
            self.dash.lbl_link.bind("<Button-1>", lambda e: self.mostrar_historial())

    def mostrar_gestion_productos(self):
        self.root.limpiar_pantalla()
        self.root.resaltar_boton(self.root.btn_productos)
        self.vista_prod = VistaGestionProductos(self.root.contenedor_vistas, self.db) # <--- AQUÍ
        self.vista_prod.pack(fill="both", expand=True)

    def mostrar_ventas(self):
        self.root.limpiar_pantalla()
        self.root.resaltar_boton(self.root.btn_ventas)
        self.vista_v = VistaVentas(self.root.contenedor_vistas, self.db)
        self.vista_v.pack(fill="both", expand=True)

    def mostrar_historial(self):
        self.root.limpiar_pantalla()
        self.root.resaltar_boton(self.root.btn_historial)
        self.vista_h = VistaHistorial(self.root.contenedor_vistas, self.db)
        self.vista_h.pack(fill="both", expand=True)

    def mostrar_inventario_general(self):
        self.root.limpiar_pantalla()
        self.root.resaltar_boton(self.root.btn_inventario)
        self.vista_inv = VistaInventarioGeneral(self.root.contenedor_vistas, self.db)
        self.vista_inv.pack(fill="both", expand=True)

    def mostrar_sala_reportes(self):
        self.root.limpiar_pantalla()
        self.root.resaltar_boton(self.root.btn_reportes)
        
        self.sala_rep = VistaReportes(self.root.contenedor_vistas, self.db)
        self.sala_rep.pack(fill="both", expand=True)
        
        if hasattr(self.sala_rep, 'btn_resumen_ventas'):
            self.sala_rep.btn_resumen_ventas.configure(command=self.generar_resumen_ventas)
        
        if hasattr(self.sala_rep, 'btn_exportar'):
            self.sala_rep.btn_exportar.configure(command=lambda: print("Generando reporte..."))

    def generar_resumen_ventas(self):
        try:
            if hasattr(self.db, 'obtener_historial_ventas'):
                ventas = self.db.obtener_historial_ventas()
            else:
                ventas = self.db.obtener_historial_ventas_hoy() 
            
            total_dolares = sum(v[3] for v in ventas) if ventas else 0.0
            cantidad = len(ventas)
        except Exception as e:
            print(f"Error al cargar ventas: {e}")
            return

        ventana = ctk.CTkToplevel(self.root)
        ventana.title("Balance General - Alaia Boutique")
        ventana.geometry("400x350")
        ventana.attributes("-topmost", True)
        ventana.grab_set()

        ctk.CTkLabel(ventana, text="📊 Balance de Caja", font=("Segoe UI", 22, "bold")).pack(pady=20)
        
        frame_stats = ctk.CTkFrame(ventana, fg_color="#F1F5F9", corner_radius=10)
        frame_stats.pack(pady=10, padx=30, fill="x")

        ctk.CTkLabel(frame_stats, text=f"Ventas realizadas: {cantidad}", font=("Segoe UI", 14), text_color="#475569").pack(pady=(15, 5))
        ctk.CTkLabel(frame_stats, text=f"${total_dolares:.2f}", font=("Segoe UI", 32, "bold"), text_color="#10B981").pack(pady=(5, 15))

        ctk.CTkButton(ventana, text="Entendido", command=ventana.destroy, fg_color="#2D3E50", height=40).pack(pady=30, padx=60, fill="x")

    def abrir_ventana_tasas(self):
        ventana = ctk.CTkToplevel(self.root)
        ventana.title("Configuración de Divisas")
        ventana.geometry("380x420")
        ventana.attributes("-topmost", True)
        ventana.grab_set()

        ctk.CTkLabel(ventana, text="💱 Tasas de Cambio", font=("Segoe UI", 20, "bold")).pack(pady=25)

        self.entry_bcv = self.crear_input_tasa(ventana, "Tasa BCV (Bs/$):", f"Actual: {self.tasa_bcv}")
        self.entry_pesos = self.crear_input_tasa(ventana, "Tasa Pesos (COP/$):", f"Actual: {self.tasa_pesos}")

        ctk.CTkButton(ventana, text="Guardar Cambios", fg_color="#10B981", height=45, font=("Segoe UI", 13, "bold"), command=lambda: self.guardar_tasas(ventana)).pack(pady=40, padx=40, fill="x")

    def crear_input_tasa(self, master, label, placeholder):
        ctk.CTkLabel(master, text=label, font=("Segoe UI", 12)).pack(anchor="w", padx=45)
        entry = ctk.CTkEntry(master, placeholder_text=placeholder, height=35)
        entry.pack(fill="x", padx=45, pady=(5, 15))
        return entry

    def guardar_tasas(self, ventana):
        try:
            val_bcv = self.entry_bcv.get().strip()
            val_pesos = self.entry_pesos.get().strip()
            
            if val_bcv: 
                self.tasa_bcv = float(val_bcv)
            if val_pesos: 
                self.tasa_pesos = float(val_pesos)
            
            self.guardar_configuracion() 
            
        except ValueError:
            messagebox.showerror("Error", "Por favor ingresa valores numéricos válidos.")
            return
        
        ventana.destroy()
        
        if hasattr(self, 'vista_prod') and self.vista_prod.winfo_exists() and self.vista_prod.winfo_viewable():
            self.vista_prod.refrescar_tabla()
        elif hasattr(self, 'vista_inv') and self.vista_inv.winfo_exists() and self.vista_inv.winfo_viewable():
            self.mostrar_inventario_general()
        else:
            self.mostrar_dashboard()

    def iniciar(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = Aplicacion()
    app.iniciar()