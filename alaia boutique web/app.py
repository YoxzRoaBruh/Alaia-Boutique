from flask import Flask, jsonify, request
from flask_cors import CORS
from database import Database
import time

app = Flask(__name__)
CORS(app) 

reservas = {}
TIEMPO_EXPIRACION = 10 * 60 

def limpiar_reservas_vencidas():
    ahora = time.time()
    sesiones_a_borrar = []
    for session_id, carrito in reservas.items():
        prods_a_borrar = []
        for prod_id, info in carrito.items():
            if ahora - info['tiempo'] > TIEMPO_EXPIRACION:
                prods_a_borrar.append(prod_id)
        for p in prods_a_borrar:
            del carrito[p]
        if not carrito:
            sesiones_a_borrar.append(session_id)
    for s in sesiones_a_borrar:
        del reservas[s]

def obtener_stock_reservado(prod_id):
    limpiar_reservas_vencidas()
    reservado = 0
    for session_id, carrito in reservas.items():
        if str(prod_id) in carrito:
            reservado += carrito[str(prod_id)]['cantidad']
    return reservado

@app.route('/api/productos', methods=['GET'])
def obtener_productos_api():
    db = Database("punto_venta.db")
    try:
        productos = db.obtener_productos()
        lista_json = []
        for p in productos:
            imagen_bd = p[6] if len(p) > 6 and p[6] else "static/imagenes/default.jpg"
            imagen_bd = imagen_bd.replace("\\", "/") 
            
            stock_real_db = int(p[5])
            stock_bloqueado = obtener_stock_reservado(p[0])
            stock_disponible = max(0, stock_real_db - stock_bloqueado)

            lista_json.append({
                "id": p[0],
                "nombre": p[1],
                "marca": p[2],
                "precio": float(p[4]),
                "stock": stock_disponible,
                "imagen": f"http://127.0.0.1:5000/{imagen_bd}"
            })
        
        db.cerrar_conexion()
        return jsonify(lista_json), 200
    except Exception as e:
        db.cerrar_conexion()
        return jsonify({"error": str(e)}), 500

@app.route('/api/reservar', methods=['POST'])
def reservar_stock():
    datos = request.json
    session_id = datos.get('session_id')
    prod_id = str(datos.get('id'))
    
    if not session_id or not prod_id:
        return jsonify({"error": "Faltan datos"}), 400
        
    if session_id not in reservas:
        reservas[session_id] = {}
        
    if prod_id not in reservas[session_id]:
        reservas[session_id][prod_id] = {'cantidad': 0, 'tiempo': time.time()}
        
    reservas[session_id][prod_id]['cantidad'] += 1
    reservas[session_id][prod_id]['tiempo'] = time.time()
    return jsonify({"mensaje": "Reservado"}), 200

@app.route('/api/liberar', methods=['POST'])
def liberar_stock():
    datos = request.json
    session_id = datos.get('session_id')
    prod_id = str(datos.get('id'))
    
    if session_id in reservas and prod_id in reservas[session_id]:
        del reservas[session_id][prod_id] 
    return jsonify({"mensaje": "Liberado"}), 200

@app.route('/api/comprar', methods=['POST'])
def procesar_compra_web():
    db = Database("punto_venta.db")
    try:
        datos = request.json
        carrito_web = datos.get('carrito', [])
        session_id = datos.get('session_id')
        
        if not carrito_web:
            db.cerrar_conexion()
            return jsonify({"error": "Carrito vacio"}), 400

        total_venta = 0.0
        lista_para_db = []
        for item in carrito_web:
            subtotal = float(item['precio']) * int(item['cantidad'])
            total_venta += subtotal
            lista_para_db.append({
                "id": item['id'],
                "nombre": f"{item['nombre']} (Venta Web)",
                "cantidad": item['cantidad']
            })

        exito = db.registrar_venta(lista_para_db, total_venta)
        db.cerrar_conexion()
        
        if exito:
            if session_id in reservas:
                del reservas[session_id]
            return jsonify({"mensaje": "Compra procesada con exito"}), 200
        else:
            return jsonify({"error": "No se pudo procesar la venta"}), 500

    except Exception as e:
        db.cerrar_conexion()
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)