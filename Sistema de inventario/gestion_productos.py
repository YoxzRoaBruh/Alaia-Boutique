import customtkinter as ctk
from tkinter import messagebox, ttk
from formularios import VentanaNuevoProducto

class VistaGestionProductos(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent, fg_color="#F8FAFC", corner_radius=0)
        self.db = db
        self.bind("<Button-1>", lambda event: self.focus_set())
        
        try:
            app_principal = parent.master
            self.tasa_bs = getattr(app_principal, 'tasa_bcv', 36.50)  
            self.tasa_cop = getattr(app_principal, 'tasa_pesos', 3900.00)
        except Exception:
            self.tasa_bs = 36.50
            self.tasa_cop = 3900.00
            
        self.setup_ui()
        self.refrescar_tabla()

    def setup_ui(self):
        self.header = ctk.CTkFrame(self, fg_color="white", corner_radius=20, height=110)
        self.header.pack(fill="x", padx=25, pady=(25, 15))
        self.header.pack_propagate(False)
        self.header.bind("<Button-1>", lambda event: self.focus_set())

        self.info_cont = ctk.CTkFrame(self.header, fg_color="transparent")
        self.info_cont.pack(side="left", padx=30, pady=20)
        self.info_cont.bind("<Button-1>", lambda event: self.focus_set())
        
        ctk.CTkLabel(self.info_cont, text="Gestión de Inventario", font=("Segoe UI", 26, "bold"), text_color="#1E293B").pack(anchor="w")
        ctk.CTkLabel(self.info_cont, text="Control de stock y divisas ($, Bs, COP)", font=("Segoe UI", 12), text_color="#94A3B8").pack(anchor="w")

        self.btn_cont = ctk.CTkFrame(self.header, fg_color="transparent")
        self.btn_cont.pack(side="right", padx=30)

        self.btn_eliminar = ctk.CTkButton(
            self.btn_cont, text="Eliminar Producto", height=45, width=120,
            fg_color="#FEE2E2", text_color="#991B1B",
            hover_color="#FECACA", corner_radius=12,
            font=("Segoe UI", 12, "bold"), command=self.eliminar
        )
        self.btn_eliminar.pack(side="left", padx=5)

        self.btn_editar = ctk.CTkButton(
            self.btn_cont, text="Editar Producto", height=45, width=110,
            fg_color="#F1F5F9", text_color="#475569",
            hover_color="#E2E8F0", corner_radius=12,
            font=("Segoe UI", 12, "bold"), command=self.abrir_editar
        )
        self.btn_editar.pack(side="left", padx=5)

        self.btn_nuevo = ctk.CTkButton(
            self.btn_cont, text="Nuevo Producto", height=45, width=140,
            fg_color="#0F172A", text_color="white",
            hover_color="#334155", corner_radius=12,
            font=("Segoe UI", 12, "bold"), command=self.abrir_nuevo
        )
        self.btn_nuevo.pack(side="left", padx=5)

        self.search_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.search_frame.pack(fill="x", padx=25, pady=10)
        self.search_frame.bind("<Button-1>", lambda event: self.focus_set())

        self.entry_search = ctk.CTkEntry(self.search_frame, placeholder_text="🔍 Buscar por nombre o marca...", 
                                         height=48, fg_color="white", border_color="#E2E8F0", 
                                         text_color="#1E293B", corner_radius=15, border_width=2)
        self.entry_search.pack(fill="x", expand=True)
        self.entry_search.bind("<KeyRelease>", lambda e: self.filtrar_tabla())

        self.table_bg = ctk.CTkFrame(self, fg_color="white", corner_radius=20)
        self.table_bg.pack(fill="both", expand=True, padx=25, pady=(10, 25))
        self.table_bg.bind("<Button-1>", lambda event: self.focus_set())

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="white", foreground="#1E293B", 
                        fieldbackground="white", borderwidth=0, font=("Segoe UI", 11), rowheight=45)
        style.configure("Treeview.Heading", background="white", foreground="#64748B", 
                        font=("Segoe UI", 10, "bold"), borderwidth=0)
        style.map("Treeview", background=[('selected', '#F1F5F9')], foreground=[('selected', '#00BCD4')])

        self.tabla = ttk.Treeview(self.table_bg, columns=("ID", "Nombre", "Marca", "Precio", "Stock"), show="headings")
        self.tabla.bind("<Button-1>", lambda event: self.focus_set())
        
        self.tabla.heading("ID", text="ID")
        self.tabla.heading("Nombre", text="DESCRIPCIÓN")
        self.tabla.heading("Marca", text="CATEGORÍA / MARCA")
        self.tabla.heading("Precio", text="PRECIO UNIT. (Ref. Bs/COP)")
        self.tabla.heading("Stock", text="EXISTENCIA")
        
        self.tabla.column("ID", width=70, anchor="center")
        self.tabla.column("Nombre", width=300)
        self.tabla.column("Marca", width=120, anchor="center")
        self.tabla.column("Precio", width=280, anchor="center") 
        self.tabla.column("Stock", width=100, anchor="center")
        
        self.tabla.pack(fill="both", expand=True, padx=15, pady=15)

    def refrescar_tabla(self, datos=None):
        for i in self.tabla.get_children():
            self.tabla.delete(i)
        
        productos = datos if datos is not None else self.db.obtener_productos()
        
        try:
            ventana_raiz = self.winfo_toplevel()
            import __main__
            if hasattr(__main__, 'app'):
                self.tasa_bs = __main__.app.tasa_bcv
                self.tasa_cop = __main__.app.tasa_pesos
            elif hasattr(ventana_raiz, 'tasa_bcv'):
                self.tasa_bs = ventana_raiz.tasa_bcv
                self.tasa_cop = ventana_raiz.tasa_pesos
        except Exception:
            pass

        self.tabla.tag_configure('bajo_stock', foreground="#E11D48", font=("Segoe UI", 11, "bold"))

        for p in productos:
            try:
                if len(p) == 6:
                    id_p, nombre, marca, p_compra, p_venta, stock = p
                else:
                    id_p, nombre, marca, p_venta, stock = p[0], p[1], p[2], p[3], p[4]
                
                p_usd = float(p_venta) if p_venta else 0.0
                stock = int(stock)
            except (IndexError, ValueError):
                continue 

            bs = p_usd * self.tasa_bs
            cop = p_usd * self.tasa_cop
            
            txt_precio = f"$ {p_usd:,.2f} | {bs:,.2f} Bs | {cop:,.0f} COP"
            tag = ('bajo_stock',) if stock <= 3 else ()
            
            self.tabla.insert("", "end", values=(
                f"#{id_p}", 
                str(nombre).title(), 
                str(marca), 
                txt_precio, 
                f"{stock} uds"
            ), tags=tag)
               
    def filtrar_tabla(self):
        termino = self.entry_search.get().lower()
        todos = self.db.obtener_productos()
        filtrados = []
        for p in todos:
            nombre = str(p[1]).lower()
            marca = str(p[2]).lower()
            if termino in nombre or termino in marca:
                filtrados.append(p)
        self.refrescar_tabla(filtrados)

    def abrir_nuevo(self):
        self.focus_set() 
        VentanaNuevoProducto(self, self.confirmar_insercion)

    def confirmar_insercion(self, nom, mar, pre, sto):
        try:
            if not nom or not mar or not pre or not sto:
                messagebox.showwarning("Campos Vacíos", "Por favor rellene todos los datos.")
                return False
            self.db.insertar_producto(nom, mar, 0.0, float(pre), int(sto))
            self.refrescar_tabla()
            messagebox.showinfo("Alaia Boutique", "Producto registrado correctamente.")
            return True
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar: {e}")
            return False

    def abrir_editar(self):
        sel = self.tabla.selection()
        if not sel: return
    
        val = self.tabla.item(sel)['values']
        id_p = str(val[0]).replace("#", "")
    
        precio_limpio = str(val[3]).split("|")[0].replace("$", "").strip()
        stock_limpio = str(val[4]).split(" ")[0]
    
        ventana = VentanaNuevoProducto(self, lambda n, m, p, s: self.confirmar_edicion(id_p, n, m, p, s))
    
        ventana.ent_nom.insert(0, val[1])
        ventana.cb_mar.set(val[2])
        ventana.ent_pre.insert(0, precio_limpio)
        ventana.ent_sto.insert(0, stock_limpio)
    
        ventana.actualizar_calculo_dolar()
        
    def confirmar_edicion(self, id_p, nom, mar, pre, sto):
        try:
            if not nom or not mar or not pre or not sto:
                messagebox.showwarning("Campos Vacíos", "Por favor rellene todos los datos.")
                return False
            self.db.actualizar_producto(id_p, nom, mar, 0.0, float(pre), int(sto))
            self.refrescar_tabla()
            messagebox.showinfo("Éxito", "Cambios guardados correctamente.")
            return True
        except Exception as e:
            messagebox.showerror("Error", f"Error al editar: {e}")
            return False

    def eliminar(self):
        sel = self.tabla.selection()
        if not sel: 
            messagebox.showwarning("Atención", "Seleccione un producto para eliminar.")
            return
        if messagebox.askyesno("Confirmar", "¿Eliminar este registro permanentemente?"):
            id_p = str(self.tabla.item(sel)['values'][0]).replace("#", "")
            self.db.eliminar_producto(id_p)
            self.refrescar_tabla()
            messagebox.showinfo("Alaia Boutique", "Registro removido.")