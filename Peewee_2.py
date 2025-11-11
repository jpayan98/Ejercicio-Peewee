from peewee import *
from datetime import datetime
from pprint import pprint  # Para imprimir resultados legibles
db=SqliteDatabase("comidas.db")

class BaseModel(Model):
    class Meta:
        database = db 

class Cliente(BaseModel):
    nombre=CharField(max_length=50)
    telefono=DecimalField(max_digits=10,unique=True)


class Producto(BaseModel):
    nombre=CharField(max_length=30)
    precio=DecimalField(max_digits=4,decimal_places=2,constraints=[Check('precio>0')])
    categoria=CharField(max_length=30,constraints=[Check("categoria in('hamburguesa','bebida','postre')")])

class Pedido(BaseModel):
    cliente=ForeignKeyField(Cliente,backref='pedidos')
    producto=ForeignKeyField(Producto,backref='pedidos')
    fecha=DateTimeField(default=datetime.now)


db.connect()
db.create_tables([Cliente,Producto,Pedido])

with db.atomic():
    clientes= [ {"nombre":"Francisco Burgos","telefono":"601303180"},
               {"nombre":"Isabel Negro","telefono":"666555444"}
               ]
    Cliente.insert_many(clientes).execute()

    Producto.create(nombre="Cheeseburguer",precio=12.99,categoria="hamburguesa")
    Producto.create(nombre="CocaCola",precio=2.99,categoria="bebida")
    Producto.create(nombre="Helado",precio=5.99,categoria="postre")

    Pedido.create(cliente=1,producto=1)
    Pedido.create(cliente=1,producto=2)
    Pedido.create(cliente=2,producto=3)

    print("Pedidos realizados:")

    for pedido in Pedido.select():
        print(f"{pedido.cliente.nombre} pidio {pedido.producto.nombre} el {pedido.fecha}")




