import sqlite3
from datetime import datetime

class Database:
    def __init__(self, nombre_db="punto_venta.db"):
        self.conexion = sqlite3.connect(nombre_db)
        self.cursor = self.conexion.cursor()
        self.crear_tablas()

    def crear_tablas(self):
        query_productos = """
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            marca TEXT,
            precio_compra REAL,
            precio_venta REAL,
            stock INTEGER,
            imagen TEXT
        )
        """
        query_ventas = """
        CREATE TABLE IF NOT EXISTS ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT,
            productos TEXT,
            total REAL
        )
        """
        self.cursor.execute(query_productos)
        self.cursor.execute(query_ventas)
        
        try:
            self.cursor.execute("ALTER TABLE productos ADD COLUMN imagen TEXT DEFAULT ''")
        except sqlite3.OperationalError:
            pass 
            
        self.conexion.commit()

    def insertar_producto(self, nombre, marca, p_compra, p_venta, stock, imagen=""):
        query = "INSERT INTO productos (nombre, marca, precio_compra, precio_venta, stock, imagen) VALUES (?, ?, ?, ?, ?, ?)"
        self.cursor.execute(query, (nombre, marca, float(p_compra), float(p_venta), stock, imagen))
        self.conexion.commit()

    def actualizar_producto(self, id_p, nombre, marca, p_compra, p_venta, stock, imagen=""):
        query = """
        UPDATE productos 
        SET nombre = ?, marca = ?, precio_compra = ?, precio_venta = ?, stock = ?, imagen = ? 
        WHERE id = ?
        """
        self.cursor.execute(query, (nombre, marca, float(p_compra), float(p_venta), stock, imagen, id_p))
        self.conexion.commit()

    def obtener_productos(self):
        self.cursor.execute("SELECT * FROM productos")
        return self.cursor.fetchall()

    def eliminar_producto(self, id_p):
        query = "DELETE FROM productos WHERE id = ?"
        self.cursor.execute(query, (id_p,))
        self.conexion.commit()

    def actualizar_stock(self, producto_id, cantidad_vendida):
        query = "UPDATE productos SET stock = stock - ? WHERE id = ?"
        self.cursor.execute(query, (cantidad_vendida, producto_id))

    def obtener_stock_critico(self, limite=5):
        query = "SELECT nombre, stock FROM productos WHERE stock <= ?"
        self.cursor.execute(query, (limite,))
        return self.cursor.fetchall()

    def registrar_venta(self, lista_productos, total):
        try:
            fecha_completa = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            nombres_prod = ", ".join([p['nombre'] for p in lista_productos])
            
            query_venta = "INSERT INTO ventas (fecha, productos, total) VALUES (?, ?, ?)"
            self.cursor.execute(query_venta, (fecha_completa, nombres_prod, float(total)))
            
            for item in lista_productos:
                self.actualizar_stock(item['id'], item['cantidad'])
            
            self.conexion.commit()
            return True
        except Exception as e:
            print(f"Error al procesar la venta: {e}")
            self.conexion.rollback()
            return False

    def obtener_total_ventas_hoy(self):
        hoy = datetime.now().strftime("%Y-%m-%d")
        query = "SELECT SUM(total) FROM ventas WHERE fecha LIKE ?"
        self.cursor.execute(query, (f"{hoy}%",))
        resultado = self.cursor.fetchone()[0]
        return resultado if resultado else 0.0

    def obtener_ventas_por_fecha(self, fecha):
        query = "SELECT id, fecha, productos, total FROM ventas WHERE fecha LIKE ? ORDER BY fecha DESC"
        self.cursor.execute(query, (f"{fecha}%",))
        return self.cursor.fetchall()

    def obtener_historial_ventas(self):
        query = "SELECT id, fecha, productos, total FROM ventas ORDER BY fecha DESC"
        self.cursor.execute(query)
        return self.cursor.fetchall()

    def obtener_historial_ventas_hoy(self):
        hoy = datetime.now().strftime("%Y-%m-%d")
        return self.obtener_ventas_por_fecha(hoy)

    def cerrar_conexion(self):
        self.conexion.close()