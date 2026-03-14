from flask import render_template, request, redirect, url_for, flash, session
from datetime import date
from models import db, Pizza, Cliente, Pedido, DetallePedido
from forms import PedidoForm
from datetime import datetime
from . import pizzas



@pizzas.route("/", methods=['GET'])
@pizzas.route("/index")
def index():

    form = PedidoForm()

    if 'carrito' not in session:
        session['carrito'] = []

    if 'cliente' in session:
        form.nombre.data = session['cliente']['nombre']
        form.direccion.data = session['cliente']['direccion']
        form.telefono.data = session['cliente']['telefono']

    ventas_dia = db.session.query(
        Pedido.id_pedido,
        Cliente.nombre,
        Pedido.total
    ).join(
        Pedido, Cliente.id_cliente == Pedido.id_cliente
    ).filter(
        Pedido.fecha == date.today()
    ).all()

    total_general = sum(v.total for v in ventas_dia)

    return render_template(
        "index.html",
        form=form,
        carrito=session.get('carrito', []),
        ventas=ventas_dia,
        total_general=total_general
    )


@pizzas.route('/agregar', methods=['POST'])
def agregar():
    form = PedidoForm(request.form)

    if not form.nombre.data or not form.direccion.data or not form.telefono.data:
        flash("Error: Todos los datos del cliente son obligatorios.", "danger")
        return redirect(url_for('pizzas.index'))

    
    if not form.telefono.data.isdigit():
        flash("Error: El teléfono solo debe contener números.", "danger")
        return redirect(url_for('pizzas.index'))

    
    session['cliente'] = {
    'nombre': form.nombre.data,
    'direccion': form.direccion.data,
    'telefono': form.telefono.data,
    'fecha': str(form.fecha.data)
}

    precios = {
        'chica': 40,
        'mediana': 80,
        'grande': 120
    }


    if not form.tamano.data or not form.cantidad.data:
        flash("Error: Selecciona el tamaño y la cantidad de pizzas.", "danger")
        return redirect(url_for('pizzas.index'))

    precio_base = precios.get(form.tamano.data, 0)
    ingredientes_txt = ", ".join(form.ingredientes.data)
    precio_ing = len(form.ingredientes.data) * 10

    precio_unitario = precio_base + precio_ing
    subtotal = precio_unitario * int(form.cantidad.data)

    pizza_db = Pizza.query.filter_by(
        tamano=form.tamano.data,
        ingredientes=ingredientes_txt
    ).first()

    if not pizza_db:
        pizza_db = Pizza(
            tamano=form.tamano.data,
            ingredientes=ingredientes_txt,
            precio=precio_unitario
        )
        db.session.add(pizza_db)
        db.session.commit()

    nueva = {
        'id_pizza': pizza_db.id_pizza,
        'tamano': form.tamano.data,
        'ingredientes': ingredientes_txt,
        'cantidad': int(form.cantidad.data),
        'subtotal': subtotal
    }

    carrito = session.get('carrito', [])
    carrito.append(nueva)
    session['carrito'] = carrito

    return redirect(url_for('pizzas.index'))


@pizzas.route('/quitar/<int:indice>', methods=['POST'])
def quitar(indice):

    carrito = session.get('carrito', [])

    if carrito:
        carrito.pop(indice)

    session['carrito'] = carrito

    return redirect(url_for('pizzas.index'))


@pizzas.route('/terminar', methods=['POST'])
def terminar():

    carrito = session.get('carrito', [])

    if not carrito:
        flash("No hay pizzas en el pedido")
        return redirect(url_for('pizzas.index'))

    cliente = session.get('cliente')
    
    if not cliente or not cliente.get('fecha') or cliente['fecha'] == 'None':
        flash("Debe seleccionar una fecha del pedido", "danger")
        return redirect(url_for('pizzas.index'))

    try:

        nuevo_cliente = Cliente(
            nombre=cliente['nombre'],
            direccion=cliente['direccion'],
            telefono=cliente['telefono']
        )

        db.session.add(nuevo_cliente)
        db.session.flush()

        total = sum(item['subtotal'] for item in carrito)

        fecha_pedido = datetime.strptime(cliente['fecha'], "%Y-%m-%d").date()

        pedido = Pedido(
            id_cliente=nuevo_cliente.id_cliente,
            fecha=fecha_pedido,
            total=total
            )

        db.session.add(pedido)
        db.session.flush()

        for item in carrito:

            detalle = DetallePedido(
                id_pedido=pedido.id_pedido,
                id_pizza=item['id_pizza'],
                cantidad=item['cantidad'],
                subtotal=item['subtotal']
            )

            db.session.add(detalle)

        db.session.commit()

        session.pop('carrito', None)
        session.pop('cliente', None)

        flash(f"Venta realizada correctamente. Total: ${total}")

    except Exception as e:

        db.session.rollback()
        flash(f"Error: {str(e)}")

    return redirect(url_for('pizzas.index'))

