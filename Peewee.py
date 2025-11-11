# ============================================
#  SISTEMA DE GESTIÓN DE LIBRERÍA CON PEEWEE
# ============================================

# Importamos las clases necesarias del ORM Peewee
from peewee import *
from datetime import datetime
from pprint import pprint  # Para imprimir resultados legibles

# --------------------------------------------
# CONFIGURACIÓN DE LA BASE DE DATOS
# --------------------------------------------
# Creamos una base de datos SQLite llamada "libreria.db"
# Peewee se encargará de crearla si no existe.
db = SqliteDatabase("libreria.db")


# --------------------------------------------
# CLASE BASE
# --------------------------------------------
# Todas las tablas heredarán de esta clase BaseModel
# para compartir la misma conexión a la base de datos.
class BaseModel(Model):
    class Meta:
        database = db  # Asignamos la base de datos común


# --------------------------------------------
# TABLA AUTORES
# --------------------------------------------
class Autor(BaseModel):
    nombre = CharField(max_length=100, unique=True)
    pais = CharField(max_length=50, null=True)

    def __str__(self):
        return f"{self.nombre} ({self.pais})"


# --------------------------------------------
# TABLA LIBROS
# --------------------------------------------
class Libro(BaseModel):
    titulo = CharField(max_length=150)
    precio = DecimalField(max_digits=6, decimal_places=2, constraints=[Check('precio > 0')])
    fecha_publicacion = DateField(default=datetime.now)
    autor = ForeignKeyField(Autor, backref='libros')  # Relación 1-N (un autor puede tener varios libros)

    def __str__(self):
        return f"{self.titulo} - {self.autor.nombre}"


# --------------------------------------------
# TABLA VENTAS
# --------------------------------------------
class Venta(BaseModel):
    libro = ForeignKeyField(Libro, backref='ventas')
    cantidad = IntegerField(constraints=[Check('cantidad > 0')])
    fecha_venta = DateField(default=datetime.now)

    def total(self):
        return float(self.libro.precio) * self.cantidad


# --------------------------------------------
# CREACIÓN DE TABLAS
# --------------------------------------------
db.connect()             # Conectamos con la base de datos
db.create_tables([Autor, Libro, Venta])  # Creamos las tablas si no existen


# --------------------------------------------
# INSERCIÓN DE DATOS
# --------------------------------------------

# Insertamos autores (Bulk insert con transacción)
with db.atomic():
    autores = [
        {"nombre": "Gabriel García Márquez", "pais": "Colombia"},
        {"nombre": "Isabel Allende", "pais": "Chile"},
        {"nombre": "J.K. Rowling", "pais": "Reino Unido"},
    ]
    Autor.insert_many(autores).execute()

# Insertamos libros de forma automática con create()
Libro.create(titulo="Cien años de soledad", precio=19.99, autor=1)
Libro.create(titulo="Harry Potter y la piedra filosofal", precio=25.50, autor=3)
Libro.create(titulo="La casa de los espíritus", precio=22.75, autor=2)

# Insertamos ventas
Venta.create(libro=1, cantidad=3)
Venta.create(libro=2, cantidad=5)
Venta.create(libro=3, cantidad=2)


# --------------------------------------------
# CONSULTAS BÁSICAS
# --------------------------------------------

print("\n📘 LISTADO DE LIBROS:")
for libro in Libro.select():
    print(f"{libro.titulo} - {libro.autor.nombre} ({libro.precio}€)")

# Filtrar con WHERE (libros más caros de 20€)
print("\n💰 Libros con precio > 20€:")
for libro in Libro.select().where(Libro.precio > 20):
    print(f"{libro.titulo} - {libro.precio}€")

# Buscar un libro concreto con get()
libro_hp = Libro.get(Libro.titulo.contains("Harry Potter"))
print(f"\n🔎 Libro encontrado: {libro_hp.titulo} ({libro_hp.autor.nombre})")


# --------------------------------------------
# CONSULTAS AVANZADAS (JOIN + GROUP BY + FN)
# --------------------------------------------
print("\n📊 TOTAL DE VENTAS POR AUTOR:")

query = (
    Autor
    .select(Autor.nombre, fn.SUM(Venta.cantidad * Libro.precio).alias('total'))
    .join(Libro)
    .join(Venta)
    .group_by(Autor.nombre)
    .having(fn.SUM(Venta.cantidad) > 1)
    .order_by(fn.SUM(Venta.cantidad * Libro.precio).desc())
)

for fila in query:
    print(f"{fila.nombre}: {fila.total:.2f}€ en ventas")


# --------------------------------------------
# ACTUALIZACIÓN DE DATOS
# --------------------------------------------
print("\n✏️ Actualizando precio de 'Cien años de soledad'...")
Libro.update(precio=21.50).where(Libro.titulo == "Cien años de soledad").execute()

# Mostrar el cambio
libro_actualizado = Libro.get(Libro.titulo == "Cien años de soledad")
print(f"Nuevo precio: {libro_actualizado.precio}€")


# --------------------------------------------
# ELIMINAR UN REGISTRO
# --------------------------------------------
print("\n🗑️ Eliminando venta con id=3...")
Venta.delete().where(Venta.id == 3).execute()

print("Ventas restantes:")
for venta in Venta.select():
    print(f"{venta.libro.titulo}: {venta.cantidad} unidades")

db.close()
