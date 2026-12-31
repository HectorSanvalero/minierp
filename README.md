# MiniERP con Django

AA de la 1ª evaluación de Sistemas de Gestión Empresarial (2º DAM, San Valero).

Base de un ERP de ventas: guarda clientes, productos y pedidos, y se gestiona desde el panel de administración de Django. La base de datos es PostgreSQL.

## 1. Justificación del modelo

### Datos maestros y transaccionales

Los **datos maestros** son los catálogos de la empresa: cambian poco y se usan una y otra vez.
Los **datos transaccionales** son las operaciones: nacen cada vez que pasa algo (una venta), llevan fecha y no paran de crecer.

| Entidad | Tipo | Por qué |
|---|---|---|
| Cliente | Maestro | Se da de alta una vez y se usa en muchos pedidos. |
| Producto | Maestro | Es el catálogo: se consulta en cada venta. |
| Estado | Maestro | Lista fija de valores (borrador, confirmado, facturado, cobrado) que usan todos los pedidos. |
| Pedido | Transaccional | Cada venta crea un pedido nuevo con su fecha. |
| LíneaPedido | Transaccional | Es el detalle de cada pedido: nace y muere con él. |

Por eso hay dos apps: `core` guarda los maestros y `ventas` los transaccionales.

### Relaciones y cardinalidades

1. **Un cliente tiene N pedidos**, y cada pedido es de un solo cliente (1:N).
2. **Un pedido tiene N líneas**, y cada línea pertenece a un solo pedido (1:N).
3. **Un producto está en N líneas**, y cada línea tiene un solo producto (1:N).
4. **Un estado se aplica a N pedidos**, y cada pedido tiene un solo estado en cada momento (1:N).

Entre Pedido y Producto hay en realidad una relación **N:M**: un pedido tiene muchos productos y un producto está en muchos pedidos. LíneaPedido es la tabla intermedia que la resuelve, y además guarda la cantidad y el precio de esa venta.

La clave ajena (FK) siempre va en el lado N: `pedido.cliente`, `pedido.estado`, `linea.pedido` y `linea.producto`.

### Claves y restricciones

1. **Claves primarias surrogadas**: todas las tablas usan el `id` automático de Django. No cambia nunca y no depende de datos del negocio.
2. **UNIQUE en las claves naturales**: `nif` en Cliente, `sku` en Producto y `codigo` en Estado. No puede haber dos clientes con el mismo NIF.
3. **Choices en el estado**: `codigo` solo admite BORRADOR, CONFIRMADO, FACTURADO y COBRADO. Como `choices` solo lo comprueba Django, se añade también un CHECK para que lo compruebe PostgreSQL.
4. **CHECK con `Meta.constraints`**: la cantidad de una línea es mayor que 0, y el precio y el IVA de un producto no pueden ser negativos.
5. **Un producto solo aparece una vez por pedido** (UniqueConstraint): si quieres más unidades, se sube la cantidad.

### Qué pasa al borrar (on_delete)

| Relación | Política | Por qué |
|---|---|---|
| Pedido → Cliente | RESTRICT | No se puede borrar un cliente con pedidos: se perdería el histórico de ventas. Si un cliente se va, se desmarca `activo` (borrado lógico). |
| Pedido → Estado | RESTRICT | No se puede borrar un estado que usan pedidos. |
| LíneaPedido → Pedido | CASCADE | Si se borra un pedido, sus líneas no tienen sentido solas y se borran con él. |
| LíneaPedido → Producto | RESTRICT | No se puede borrar un producto ya vendido. Se desmarca `activo`. |

### Decisiones de diseño

1. **Precio e IVA "congelados" en la línea**: la línea guarda el precio y el IVA del momento de la venta. Si mañana sube el producto, los pedidos antiguos no cambian. Si se dejan vacíos, se copian del producto al guardar.
2. **El total del pedido no se guarda**: se calcula sumando las líneas, para que no haya un dato repetido que pueda quedar mal.
3. **Índice en (cliente, fecha)** del pedido, para la consulta típica "pedidos de un cliente ordenados por fecha". Las FK y los campos UNIQUE ya llevan índice automático.


## 2. Diagrama entidad-relación

Hecho con [dbdiagram.io](https://dbdiagram.io/). El código del diagrama está en [`docs/minierp.dbml`](docs/minierp.dbml).

![Diagrama entidad-relación](docs/dbdiagram.png)


## 3. Estructura del proyecto

```
mi_minierp/
├── manage.py          # herramienta de Django para ejecutar órdenes
├── minierp/           # configuración del proyecto (settings, urls...)
├── core/              # app de datos maestros
│   ├── admin.py
│   ├── models.py
│   └── migrations/
├── ventas/            # app de datos transaccionales
│   ├── admin.py
│   ├── models.py
│   └── migrations/
├── docs/              # diagrama de dbdiagram.io
├── .env.example       # plantilla de configuración (el .env real no se sube)
├── pyproject.toml     # dependencias del proyecto (uv)
└── README.md
```

## 4. Panel de administración

Todos los modelos están registrados en el `admin.py` de su app:

1. Listados con columnas útiles, buscador (por NIF, nombre o SKU) y filtros.
2. Las líneas se editan dentro del propio pedido (inline), y la lista de pedidos muestra el total calculado.
3. El cliente y el producto se eligen con un buscador (autocompletado).

## 5. Cómo ponerlo en marcha (Windows)

Hace falta tener instalados [uv](https://docs.astral.sh/uv/) y PostgreSQL.

1. Crear en PostgreSQL un usuario y una base de datos para el proyecto (por ejemplo, los dos llamados `minierp`).
2. Copiar `.env.example` como `.env` y poner los datos propios: una `SECRET_KEY` nueva y la contraseña del usuario de la base de datos.
3. Instalar dependencias y crear las tablas:

```
uv sync
uv run python manage.py migrate
```

4. Crear el usuario administrador y arrancar el servidor:

```
uv run python manage.py createsuperuser
uv run python manage.py runserver
```

5. Entrar en http://127.0.0.1:8000/admin/ y crear los cuatro estados: Borrador (orden 1), Confirmado (2), Facturado (3) y Cobrado (4).

**Nota:** el proyecto usa `psycopg` sin binarios, así que necesita la `libpq.dll` de PostgreSQL en el PATH (por ejemplo, `C:\Program Files\PostgreSQL\18\bin`). En un equipo sin restricciones también vale `uv add "psycopg[binary]"`.