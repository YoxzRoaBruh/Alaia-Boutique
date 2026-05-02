import customtkinter as ctk
from tkinter import messagebox, ttk
from formularios import VentanaNuevoProducto

TASA_BS = 36.50  
TASA_COP = 3900.00

class VistaGestionProductos(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent, fg_color="#F8FAFC", corner_radius=0)
        self.db = db
        self.setup_ui()
        self.refrescar_tabla()

    def setup_ui(self):
        self.header = ctk.CTkFrame(self, fg_color="white", corner_radius=20, height=110)
        self.header.pack(fill="x", padx=25, pady=(25, 15))
        self.header.pack_propagate(False)

        self.info_cont = ctk.CTkFrame(self.header, fg_color="transparent")
        self.info_cont.pack(side="left", padx=30, pady=20)
        
        ctk.CTkLabel(self.info_cont, text="Gestión de Inventario", font=("Segoe UI", 26, "bold"), text_color="#1E293B").pack(anchor="w")
        ctk.CTkLabel(self.info_cont, text="Control de stock y divisas ($, Bs, COP)", font=("Segoe UI", 12), text_color="#94A3B8").pack(anchor="w")

        self.btn_cont = ctk.CTkFrame(self.header, fg_color="transparent")
        self.btn_cont.pack(side="right", padx=30)

        self.btn_eliminar = ctk.CTkButton(self.btn_cont, text="🗑️", width=45, height=45, fg_color="#FFF1F2", text_color="#E11D48", hover_color="#FFE4E6", corner_radius=12, command=self.eliminar)
        self.btn_eliminar.pack(side="left", padx=5)

        self.btn_editar = ctk.CTkButton(self.btn_cont, text="✏️ Editar", height=45, fg_color="#F1F5F9", text_color="#1E293B", hover_color="#E2E8F0", corner_radius=12, font=("Segoe UI", 12, "bold"), command=self.abrir_editar)
        self.btn_editar.pack(side="left", padx=5)

        self.btn_nuevo = ctk.CTkButton(self.btn_cont, text="+ Nueva Entrada", height=45, fg_color="#00BCD4", hover_color="#0097A7", font=("Segoe UI", 12, "bold"), corner_radius=12, command=self.abrir_nuevo)
        self.btn_nuevo.pack(side="left", padx=5)

        self.search_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.search_frame.pack(fill="x", padx=25, pady=10)

        self.entry_search = ctk.CTkEntry(self.search_frame, placeholder_text="🔍 Buscar por nombre o marca...", height=48, fg_color="white", border_color="#E2E8F0", text_color="#1E293B", corner_radius=15, border_width=2)
        self.entry_search.pack(fill="x", expand=True)
        self.entry_search.bind("<KeyRelease>", lambda e: self.filtrar_tabla())

        self.table_bg = ctk.CTkFrame(self, fg_color="white", corner_radius=20)
        self.table_bg.pack(fill="both", expand=True, padx=25, pady=(10, 25))

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="white", foreground="#1E293B", fieldbackground="white", borderwidth=0, font=("Segoe UI", 11), rowheight=45)
        style.configure("Treeview.Heading", background="white", foreground="#64748B", font=("Segoe UI", 10, "bold"), borderwidth=0)
        style.map("Treeview", background=[('selected', '#F1F5F9')], foreground=[('selected', '#00BCD4')])

        self.tabla = ttk.Treeview(self.table_bg, columns=("ID", "Nombre", "Marca", "Precio", "Stock"), show="headings")
        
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
        self.tabla.tag_configure('bajo_stock', foreground="#E11D48")

        for p in productos:
            p_usd = float(p[4]) if p[4] else 0.0
            stock = int(p[5])
            bs = p_usd * TASA_BS
            cop = p_usd * TASA_COP
            
            txt_precio = f"$ {p_usd:,.2f} | {bs:,.0f} Bs | {cop:,.0f} COP"
            tag = ('bajo_stock',) if stock <= 3 else ()
            
            self.tabla.insert("", "end", values=(
                f"#{p[0]}", 
                p[1].title(),
                p[2], 
                txt_precio, 
                f"{stock} uds"
            ), tags=tag)

    def filtrar_tabla(self):
        termino = self.entry_search.get().lower()
        todos = self.db.obtener_productos()
        filtrados = [p for p in todos if termino in p[1].lower() or termino in p[2].lower()]
        self.refrescar_tabla(filtrados)

    def abrir_nuevo(self):
        self.focus_set() 
        VentanaNuevoProducto(self, self.confirmar_insercion)

    def confirmar_insercion(self, nom, mar, pre, sto, img):
        try:
            self.db.insertar_producto(nom, mar, 0.0, float(pre), int(sto), img)
            self.refrescar_tabla()
            messagebox.showinfo("Alaia Boutique", "Producto registrado correctamente.")
            return True
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar: {e}")
            return False

    def abrir_editar(self):
        sel = self.tabla.selection()
        if not sel:
            messagebox.showwarning("Atención", "Seleccione un producto de la lista.")
            return
        
        val = self.tabla.item(sel)['values']
        id_p = str(val[0]).replace("#", "")
        precio_limpio = str(val[3]).split("|")[0].replace("$", "").strip().replace(",", "")
        
        ventana = VentanaNuevoProducto(self, lambda n, m, p, s, i: self.confirmar_edicion(id_p, n, m, p, s, i))
        
        ventana.ent_nom.insert(0, val[1])
        ventana.cb_mar.set(val[2])
        ventana.ent_pre.insert(0, precio_limpio)
        ventana.ent_sto.insert(0, str(val[4]).split(" ")[0])

    def confirmar_edicion(self, id_p, nom, mar, pre, sto, img):
        try:
            self.db.actualizar_producto(id_p, nom, mar, 0.0, float(pre), int(sto), img)
            self.refrescar_tabla()
            messagebox.showinfo("Éxito", "Cambios guardados.")
            return True
        except Exception as e:
            messagebox.showerror("Error", f"Error: {e}")
            return False

    def eliminar(self):
        sel = self.tabla.selection()
        if not sel: return
        if messagebox.askyesno("Confirmar", "¿Eliminar este registro permanentemente?"):
            id_p = str(self.tabla.item(sel)['values'][0]).replace("#", "")
            self.db.eliminar_producto(id_p)
            self.refrescar_tabla()