import sqlite3
from datetime import datetime

class Database:
    def __init__(self, nombre_db="punto_venta.db"):
        # check_same_thread=False evita bloqueos visuales cuando CustomTkinter abre subventanas
        self.conexion = sqlite3.connect(nombre_db, check_same_thread=False)
        self.cursor = self.conexion.cursor()
        self.crear_tablas()

    def crear_tablas(self):
        """Crea la estructura necesaria para el sistema de Alaia Boutique"""
        query_productos = """
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            marca TEXT,
            precio_compra REAL,
            precio_venta REAL,
            stock INTEGER DEFAULT 0
        )
        """
        query_ventas = """
        CREATE TABLE IF NOT EXISTS ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT,
            productos TEXT,
            total REAL
            tasa_aplicada REAL
        )
        """
        self.cursor.execute(query_productos)
        self.cursor.execute(query_ventas)
        
        try:
            self.cursor.execute("ALTER TABLE ventas ADD COLUMN tasa_aplicada REAL DEFAULT 0.0")
            self.conexion.commit()
        except sqlite3.OperationalError:
            pass
        
        self.conexion.commit()

    # --- GESTIÓN DE PRODUCTOS (CRUD) ---

    def insertar_producto(self, nombre, marca, p_compra, p_venta, stock):
        query = "INSERT INTO productos (nombre, marca, precio_compra, precio_venta, stock) VALUES (?, ?, ?, ?, ?)"
        self.cursor.execute(query, (str(nombre).strip(), str(marca).strip(), float(p_compra), float(p_venta), int(stock)))
        self.conexion.commit()

    def obtener_productos(self):
        self.cursor.execute("SELECT id, nombre, marca, precio_compra, precio_venta, stock FROM productos ORDER BY id DESC")
        return self.cursor.fetchall()

    def eliminar_producto(self, id_p):
        query = "DELETE FROM productos WHERE id = ?"
        self.cursor.execute(query, (id_p,))
        self.conexion.commit()

    def actualizar_producto(self, id_p, nombre, marca, p_compra, p_venta, stock):
        query = """
        UPDATE productos 
        SET nombre = ?, marca = ?, precio_compra = ?, precio_venta = ?, stock = ? 
        WHERE id = ?
        """
        self.cursor.execute(query, (str(nombre).strip(), str(marca).strip(), float(p_compra), float(p_venta), int(stock), id_p))
        self.conexion.commit()

    def verificar_y_descontar_stock(self, producto_id, cantidad_a_vender):
        """Comprueba disponibilidad y descuenta en una sola operación atómica. 
        Evita existencias negativas."""
        # Consultamos el stock actual
        self.cursor.execute("SELECT stock, nombre FROM productos WHERE id = ?", (producto_id,))
        res = self.cursor.fetchone()
        
        if not res:
            raise Exception(f"El producto con ID {producto_id} no existe.")
            
        stock_actual, nombre_prod = res
        if stock_actual < cantidad_a_vender:
            raise Exception(f"Stock insuficiente para '{nombre_prod}'. Disponible: {stock_actual}, Solicitado: {cantidad_a_vender}")
        
        # Descontamos de forma segura
        query_update = "UPDATE productos SET stock = stock - ? WHERE id = ?"
        self.cursor.execute(query_update, (cantidad_a_vender, producto_id))

    def obtener_stock_critico(self, limite=5):
        """Retorna productos con stock bajo para las alertas del Dashboard"""
        query = "SELECT nombre, stock FROM productos WHERE stock <= ? ORDER BY stock ASC"
        self.cursor.execute(query, (limite,))
        return self.cursor.fetchall()

    # --- GESTIÓN DE VENTAS E HISTORIAL ---

    def registrar_venta(self, lista_productos, total, tasa_aplicada): # <--- 1. Agregas el parámetro
        """Guarda la transacción incluyendo la tasa de cambio vigente al momento"""
        try:
            fecha_completa = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            detalles = []
            for p in lista_productos:
                detalles.append(f"{p['cantidad']}x {p['nombre']}")
            nombres_prod = ", ".join(detalles)
            
            for item in lista_productos:
                self.verificar_y_descontar_stock(item['id'], int(item['cantidad']))
            
            # 2. Actualizas el query para incluir la nueva columna
            query_venta = "INSERT INTO ventas (fecha, productos, total, tasa_aplicada) VALUES (?, ?, ?, ?)"
            self.cursor.execute(query_venta, (fecha_completa, nombres_prod, float(total), float(tasa_aplicada))) # <--- 3. Pasas el valor
            
            self.conexion.commit()
            return True
            
        except Exception as e:
            self.conexion.rollback()
            raise e
        
    def obtener_total_ventas_hoy(self):
        """Suma el dinero total vendido hoy de forma segura"""
        hoy = datetime.now().strftime("%Y-%m-%d")
        query = "SELECT SUM(total) FROM ventas WHERE fecha LIKE ?"
        self.cursor.execute(query, (f"{hoy}%",))
        resultado = self.cursor.fetchone()[0]
        return float(resultado) if resultado is not None else 0.0

    def obtener_historial_ventas_hoy(self):
        """Retorna las ventas registradas el día de hoy"""
        hoy = datetime.now().strftime("%Y-%m-%d")
        return self.obtener_ventas_por_fecha(hoy)

    def obtener_ventas_por_fecha(self, fecha):
        """Retorna las ventas de cualquier fecha específica (Filtro del Historial)"""
        query = "SELECT id, fecha, productos, total FROM ventas WHERE fecha LIKE ? ORDER BY fecha DESC"
        self.cursor.execute(query, (f"{fecha}%",))
        return self.cursor.fetchall()

    def obtener_historial_ventas(self):
        """Retorna todo el historial para los reportes o auditorías generales"""
        query = "SELECT id, fecha, productos, total FROM ventas ORDER BY fecha DESC"
        self.cursor.execute(query)
        return self.cursor.fetchall()

    def obtener_ventas_filtradas(self, filtro):
        """
        Retorna las ventas según el periodo seleccionado.
        SQLite maneja 'date' perfectamente si el formato es YYYY-MM-DD.
        """
        cursor = self.conexion.cursor()
        query = "SELECT id, fecha, productos, total FROM ventas"
        
        # Lógica de filtrado
        if filtro == "Ventas de Hoy":
            hoy = datetime.now().strftime("%Y-%m-%d")
            query += " WHERE fecha LIKE ?"
            cursor.execute(query, (f"{hoy}%",))
        
        elif filtro == "Esta Semana":
            # Filtra los últimos 7 días
            query += " WHERE fecha >= date('now', 'localtime', '-7 days')"
            cursor.execute(query)
            
        elif filtro == "Este Mes":
            # Filtra desde el primer día del mes actual
            query += " WHERE fecha >= date('now', 'start of month')"
            cursor.execute(query)
        
        else:
            # Por defecto, trae todo el historial
            query += " ORDER BY fecha DESC"
            cursor.execute(query)
            
        return cursor.fetchall()

    def cerrar_conexion(self):
        if self.conexion:
            self.conexion.close()