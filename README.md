# Sistema Administrativo de Heladería

## 1. Descripción del proyecto

Este proyecto consiste en el desarrollo de un módulo administrativo para una heladería. Su finalidad es facilitar la administración de los productos y mantener un control organizado del inventario mediante una aplicación web.

El sistema permite registrar, consultar, modificar y eliminar productos, además de visualizar información general del negocio.

## 2. Tecnologías utilizadas

- **Python:** lenguaje de programación utilizado para desarrollar el sistema.
- **Flask:** framework utilizado para crear la aplicación web.
- **HTML:** estructura de las páginas.
- **CSS:** diseño y presentación de las interfaces.
- **MySQL:** sistema de gestión de base de datos.
- **XAMPP:** entorno utilizado para ejecutar MySQL.
- **Git:** control de versiones.
- **GitHub:** almacenamiento y seguimiento del proyecto.

## 3. Funcionalidades principales

### Panel principal
- Visualización del total de productos registrados.
- Consulta de productos activos.
- Visualización del stock total.
- Muestra de los últimos cinco productos registrados.

### Gestión de productos
- Registrar nuevos helados.
- Agregar imágenes a los productos.
- Consultar los productos registrados.
- Editar información de los productos.
- Eliminar productos.

### Control de inventario
- Consultar las existencias de cada producto.
- Identificar productos agotados.
- Identificar productos con stock bajo.
- Consultar el estado de los productos.

## 4. Requisitos para ejecutar el sistema

- Python instalado.
- Visual Studio Code.
- XAMPP.
- MySQL.
- Git.

## 5. Instalación y ejecución

1. Descargar o clonar el repositorio.
2. Abrir la carpeta del proyecto en Visual Studio Code.
3. Crear y activar un entorno virtual.
4. Instalar las dependencias necesarias.
5. Iniciar MySQL desde XAMPP.
6. Crear una base de datos llamada `heladeria_db` en MySQL.
7. Importar el archivo `database/helados.sql` desde phpMyAdmin para crear la tabla `helados`.
8. Configurar las credenciales de conexión en el archivo `.env`.
9. Ejecutar el archivo `app.py`.
10. Abrir el navegador e ingresar a `http://127.0.0.1:5000/`.

## 6. Configuración de la base de datos

El sistema utiliza una base de datos MySQL llamada `heladeria_db` y una tabla denominada `helados`.

La tabla almacena la siguiente información:

- ID del producto.
- Nombre.
- Sabor.
- Presentación.
- Precio.
- Stock.
- Estado.
- Imagen.

## 7. Estructura del proyecto

```text
Heladeria_ACT008/
├── database/
│   └── helados.sql
│
├── templates/
│   ├── index.html
│   ├── productos.html
│   ├── nuevo_producto.html
│   ├── editar_producto.html
│   └── inventario.html
│
├── static/
│   ├── css/
│   │   └── estilos.css
│   ├── js/
│   └── uploads/
│
├── app.py
├── .env
├── .gitignore
└── README.md
```

## 8. Control de versiones

El proyecto utiliza Git para registrar los cambios realizados durante el desarrollo y GitHub como repositorio remoto.

Esto permite mantener un historial de modificaciones y conservar una copia del código fuente.

## 9. Conclusión

El desarrollo de este módulo administrativo permite gestionar de manera más organizada los productos de una heladería, facilitando el registro de información y el control de existencias mediante una aplicación web conectada a una base de datos MySQL.