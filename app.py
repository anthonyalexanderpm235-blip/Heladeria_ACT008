from flask import Flask, render_template, request, redirect, url_for
from flask_mysqldb import MySQL
from dotenv import load_dotenv
from PIL import Image
import os
import uuid
from PIL import Image
# Cargar las variables del archivo .env
load_dotenv()

# Crear la aplicación Flask
app = Flask(__name__)
# Configuración para guardar imágenes
UPLOAD_FOLDER = os.path.join('static', 'uploads')

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}
# Validar extensiones de imágenes
def archivo_permitido(archivo):
    if not archivo or not archivo.filename:
        return False

    extension = archivo.filename.rsplit('.', 1)[-1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        return False

    try:
        imagen = Image.open(archivo)
        imagen.verify()
        archivo.seek(0)
        return True

    except Exception:
        archivo.seek(0)
        return False

# Configurar la conexión con MySQL
app.config['MYSQL_HOST'] = os.getenv('DB_HOST')
app.config['MYSQL_USER'] = os.getenv('DB_USER')
app.config['MYSQL_PASSWORD'] = os.getenv('DB_PASSWORD')
app.config['MYSQL_DB'] = os.getenv('DB_NAME')
app.config['MYSQL_PORT'] = int(os.getenv('DB_PORT'))

# Inicializar MySQL
mysql = MySQL(app)


# Ruta principal

@app.route('/')
def inicio():
    try:
        cursor = mysql.connection.cursor()

        # Obtener estadísticas generales
        cursor.execute("""
            SELECT
                COUNT(*) AS total_productos,
                COALESCE(SUM(CASE WHEN estado = 1 THEN 1 ELSE 0 END), 0),
                COALESCE(SUM(stock), 0)
            FROM helados
        """)

        datos = cursor.fetchone()

        total_productos = datos[0]
        productos_activos = datos[1]
        total_stock = datos[2]

        # Obtener los últimos productos registrados
        cursor.execute("""
            SELECT id, nombre, sabor, presentacion, precio, stock, estado, imagen
            FROM helados
            ORDER BY id DESC
            LIMIT 5
        """)

        ultimos_productos = cursor.fetchall()
        cursor.close()

        return render_template(
            'index.html',
            total_productos=total_productos,
            productos_activos=productos_activos,
            total_stock=total_stock,
            ultimos_productos=ultimos_productos
        )

    except Exception as e:
        return f"Error al cargar el panel principal: {e}", 500

# Página de productos
@app.route('/productos')
def productos():
    try:
        cursor = mysql.connection.cursor()

        cursor.execute("""
            SELECT id, nombre, sabor, presentacion, precio, stock, estado, imagen
            FROM helados
            ORDER BY id DESC
        """)

        lista_productos = cursor.fetchall()
        cursor.close()

        return render_template(
            'productos.html',
            productos=lista_productos
        )

    except Exception as e:
        return f"Error al cargar los productos: {e}", 500
    
@app.route('/inventario')
def inventario():
    try:
        cursor = mysql.connection.cursor()
        cursor.execute("""
            SELECT id, nombre, sabor, presentacion, stock, estado
            FROM helados
            ORDER BY nombre ASC
        """)
        lista_inventario = cursor.fetchall()
        cursor.close()

        return render_template(
            'inventario.html',
            productos=lista_inventario
        )

    except Exception as e:
        return f"Error al cargar el inventario: {e}", 500

# Registrar nuevo producto
@app.route('/productos/nuevo', methods=['GET', 'POST'])
def nuevo_producto():

    if request.method == 'POST':

        nombre = request.form['nombre'].strip()
        sabor = request.form['sabor'].strip()
        presentacion = request.form['presentacion'].strip()
        precio = request.form['precio']
        stock = request.form['stock']
        estado = request.form['estado']

        archivo = request.files.get('imagen')
        nombre_imagen = None
        ruta_imagen = None
        try:
            precio = float(precio)
            stock = int(stock)
            estado = int(estado)

            if not nombre or not sabor or not presentacion:
                return "Debes completar todos los campos.", 400

            if precio <= 0 or stock < 0 or estado not in (0, 1):
                return "Los datos ingresados no son válidos.", 400

            # Procesar imagen si se seleccionó una
            if archivo and archivo.filename:

                if not archivo_permitido(archivo):
                    return "El archivo no es una imagen válida o su formato no está permitido.", 400


                extension = archivo.filename.rsplit('.', 1)[1].lower()

                nombre_imagen = f"{uuid.uuid4().hex}.{extension}"

                os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

                ruta_imagen = os.path.join(
                    app.config['UPLOAD_FOLDER'],
                    nombre_imagen
                )

                archivo.save(ruta_imagen)

            cursor = mysql.connection.cursor()

            cursor.execute("""
                INSERT INTO helados
                (nombre, sabor, presentacion, precio, stock, imagen, estado)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                nombre, sabor, presentacion,
                precio, stock, nombre_imagen, estado
            ))

            mysql.connection.commit()
            cursor.close()

            return redirect(url_for('productos'))

        except ValueError:
            return "El precio y el stock deben tener valores numéricos válidos.", 400

        except Exception as e:
            if ruta_imagen and os.path.exists(ruta_imagen):
                os.remove(ruta_imagen)

            print(f"Error al registrar el producto: {e}")
            return "Ocurrió un error al registrar el producto. Inténtalo nuevamente.", 500

    return render_template('nuevo_producto.html')
# Editar producto existente

@app.route('/productos/editar/<int:id>', methods=['GET', 'POST'])
def editar_producto(id):

    cursor = mysql.connection.cursor()

    cursor.execute("""
        SELECT id, nombre, sabor, presentacion, precio, stock, estado, imagen
        FROM helados
        WHERE id = %s
    """, (id,))

    producto = cursor.fetchone()

    if producto is None:
        cursor.close()
        return "Producto no encontrado.", 404

    if request.method == 'POST':

        nombre = request.form['nombre'].strip()
        sabor = request.form['sabor'].strip()
        presentacion = request.form['presentacion'].strip()
        precio = request.form['precio']
        stock = request.form['stock']
        estado = request.form['estado']

        archivo = request.files.get('imagen')
        imagen_anterior = producto[7]
        nombre_imagen = imagen_anterior
        ruta_imagen = None

        try:
            precio = float(precio)
            stock = int(stock)
            estado = int(estado)

            if not nombre or not sabor or not presentacion:
                cursor.close()
                return "Debes completar todos los campos.", 400

            if precio <= 0 or stock < 0 or estado not in (0, 1):
                cursor.close()
                return "Los datos ingresados no son válidos.", 400

            # Procesar nueva imagen si se seleccionó una
            if archivo and archivo.filename:

                if not archivo_permitido(archivo):
                    cursor.close()
                    return "El archivo no es una imagen válida o su formato no está permitido.", 400

                extension = archivo.filename.rsplit('.', 1)[1].lower()
                nombre_imagen = f"{uuid.uuid4().hex}.{extension}"

                os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

                ruta_imagen = os.path.join(
                    app.config['UPLOAD_FOLDER'],
                    nombre_imagen
                )

                archivo.save(ruta_imagen)

            cursor.execute("""
                UPDATE helados
                SET nombre = %s,
                    sabor = %s,
                    presentacion = %s,
                    precio = %s,
                    stock = %s,
                    estado = %s,
                    imagen = %s
                WHERE id = %s
            """, (
                nombre, sabor, presentacion,
                precio, stock, estado, nombre_imagen, id
            ))

            mysql.connection.commit()
            cursor.close()

            # Eliminar imagen anterior si fue reemplazada
            if nombre_imagen != imagen_anterior and imagen_anterior:
                ruta_anterior = os.path.join(
                    app.config['UPLOAD_FOLDER'],
                    imagen_anterior
                )

                if os.path.exists(ruta_anterior):
                    os.remove(ruta_anterior)

            return redirect(url_for('productos'))

        except ValueError:
            cursor.close()
            return "El precio y el stock deben ser numéricos válidos.", 400

        except Exception as e:
            if ruta_imagen and os.path.exists(ruta_imagen):
                os.remove(ruta_imagen)

            print(f"Error al editar el producto: {e}")
            cursor.close()
            return "Ocurrió un error al editar el producto. Inténtalo nuevamente.", 500

    cursor.close()
    return render_template('editar_producto.html', producto=producto)

# Eliminar producto

@app.route('/productos/eliminar/<int:id>', methods=['POST'])
def eliminar_producto(id):
    try:
        cursor = mysql.connection.cursor()

        cursor.execute(
            "SELECT imagen FROM helados WHERE id = %s",
            (id,)
        )
        producto = cursor.fetchone()

        if producto is None:
            cursor.close()
            return "Producto no encontrado.", 404

        nombre_imagen = producto[0]

        cursor.execute(
            "DELETE FROM helados WHERE id = %s",
            (id,)
        )

        mysql.connection.commit()
        cursor.close()

        if nombre_imagen:
            ruta_imagen = os.path.join(
                app.config['UPLOAD_FOLDER'],
                nombre_imagen
            )

            if os.path.exists(ruta_imagen):
                os.remove(ruta_imagen)

        return redirect(url_for('productos'))

    except Exception as e:
        return f"Error al eliminar el producto: {e}", 500

# Ejecutar el servidor
if __name__ == '__main__':
    app.run(debug=True)