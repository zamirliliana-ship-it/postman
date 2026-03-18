from flask import Flask, jsonify, request
from flask_cors import CORS
import pymysql
import bcrypt
from flasgger import Swagger

app = Flask(__name__)
CORS(app)
swagger = Swagger(app)

# Configuración de la base de datos
def conectar(vhost, vuser, vpass, vdb):
    conn = pymysql.connect(
        host=vhost, 
        user=vuser, 
        password=vpass, 
        db=vdb, 
        charset='utf8mb4'
    )
    return conn

@app.route("/", methods=["GET"])
def consulta_general():
    """
    Consulta general del baul de contraseñas
    ---
    responses:
      200:
        description: lista de registros
    """
    try:
        conn = conectar('localhost', 'root', '', 'gestor_contraseña')
        cur = conn.cursor()
        cur.execute("SELECT * FROM baul")
        datos = cur.fetchall()
        data = []
        for row in datos:
            #id_baul(0), plataforma(1), usuarios(2), clave(3)
            dato = {
                'id_baul': row[0], 
                'plataforma': row[1], 
                'usuarios': row[2], 
                'clave': row[3]
            }
            data.append(dato)
        cur.close()
        conn.close()
        return jsonify({'baul': data, 'mensaje': 'baul de contraseñas'})
    except Exception as ex:
        print(f"Error en consulta_general: {ex}")
        return jsonify({'mensaje': 'Error'})

@app.route("/consulta_individual/<codigo>", methods=["GET"])
def consulta_individual(codigo):
    """
    Consulta individual por ID
    ---
    parameters:
      - name: codigo
        in: path
        required: true
        type: integer
    responses:
      200:
        description: registro encontrado
    """
    try:
        conn = conectar('localhost', 'root', '', 'gestor_contraseña')
        cur = conn.cursor()
        cur.execute("SELECT * FROM baul WHERE id_baul = %s", (codigo,))
        dato = cur.fetchone()
        cur.close()
        conn.close()
        if dato:
            data = {
                'id_baul': dato[0], 
                'plataforma': dato[1], 
                'usuarios': dato[2], 
                'clave': dato[3]
            }
            return jsonify({'baul': data, 'mensaje': 'registro encontrado'})
        else:
            return jsonify({'mensaje': 'registro no encontrado'})
    except Exception as ex:
        print(f"Error en consulta_individual: {ex}")
        return jsonify({'mensaje': 'Error'})

@app.route("/registro", methods=["POST"])
def registro():
    """
    Registrar una nueva contraseña
    ---
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            plataforma:
              type: string
            usuarios:
              type: string
            clave:
              type: string
    responses:
      200:
        description: registro agregado
    """
    try:
        data = request.get_json()
        plataforma = data['plataforma']
        usuarios = data['usuarios']
        # Encriptamos la clave usando bcrypt
        clave = bcrypt.hashpw(data['clave'].encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        conn = conectar('localhost', 'root', '', 'gestor_contraseña')
        cur = conn.cursor()
        #plataforma, usuarios, clave
        cur.execute("INSERT INTO baul (plataforma, usuarios, clave) VALUES (%s, %s, %s)",
                     (plataforma, usuarios, clave))
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({'mensaje': 'registro agregado'})
    except Exception as ex:
        print(f"Error en registro: {ex}")
        return jsonify({'mensaje': 'Error'})
    
@app.route("/eliminar/<codigo>", methods=["DELETE"])
def eliminar(codigo):
    """
    Eliminar un registro por ID
    ---
    parameters:
      - name: codigo
        in: path
        required: true
        type: integer
    responses:
      200:
        description: registro eliminado
    """
    try:
        conn = conectar('localhost', 'root', '', 'gestor_contraseña')
        cur = conn.cursor()
        cur.execute("DELETE FROM baul WHERE id_baul = %s", (codigo,))
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({'mensaje': 'eliminado'})
    except Exception as ex:
        print(f"Error en eliminar: {ex}")
        return jsonify({'mensaje': 'Error'})
    
@app.route("/actualizar/<codigo>", methods=["PUT"])
def actualizar(codigo):
    """
    Actualizar un registro por ID
    ---
    parameters:
      - name: codigo
        in: path
        required: true
        type: integer
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            plataforma:
              type: string
            usuarios:
              type: string
            clave:
              type: string 
    responses:
      200:
        description: registro actualizado 
    """
    try:
        data = request.get_json()
        plataforma = data['plataforma']
        usuarios = data['usuarios']
        clave = bcrypt.hashpw(data['clave'].encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        conn = conectar('localhost', 'root', '', 'gestor_contraseña')
        cur = conn.cursor()
        #nombres exactos de tu tabla
        cur.execute("UPDATE baul SET plataforma = %s, usuarios = %s, clave = %s WHERE id_baul = %s", 
            (plataforma, usuarios, clave, codigo))
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({'mensaje':'registro actualizado'})
    except Exception as ex:
        print(f"Error en actualizar: {ex}")
        return jsonify({'mensaje':'error'})

if __name__ == '__main__':
    app.run(debug=True)