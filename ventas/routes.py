from flask import render_template, request
from models import db, Pizza, Cliente, Pedido, DetallePedido
from . import ventas
from flask_wtf.csrf import CSRFProtect
csrf = CSRFProtect()

@ventas.route('/ventas_dia')
def ventas_dia():

    ventas = []
    total = 0

    dia = request.args.get("dia")

    if dia:

        ventas = db.session.query(
            Pedido.id_pedido,
            Cliente.nombre,
            Pedido.total,
            Pedido.fecha
        ).join(
            Cliente, Cliente.id_cliente == Pedido.id_cliente
        ).all()

        ventas = [v for v in ventas if v.fecha.strftime("%A").lower() == dia.lower()]

        total = sum(v.total for v in ventas)

    return render_template("ventas/ventas_dia.html", ventas=ventas, total=total)



@ventas.route('/ventas_mes')
def ventas_mes():

    ventas = []
    total = 0

    mes = request.args.get("mes")

    if mes:

        ventas = db.session.query(
            Pedido.id_pedido,
            Cliente.nombre,
            Pedido.total,
            Pedido.fecha
        ).join(
            Cliente, Cliente.id_cliente == Pedido.id_cliente
        ).all()

        ventas = [v for v in ventas if v.fecha.strftime("%B").lower() == mes.lower()]

        total = sum(v.total for v in ventas)

    return render_template("ventas/ventas_mes.html", ventas=ventas, total=total)



@ventas.route('/detalle/<int:id>')
def detalle(id):

    pedido = Pedido.query.get_or_404(id)

    detalles = db.session.query(
        Pizza.tamano,
        Pizza.ingredientes,
        DetallePedido.cantidad,
        DetallePedido.subtotal
    ).join(
        Pizza, Pizza.id_pizza == DetallePedido.id_pizza
    ).filter(
        DetallePedido.id_pedido == id
    ).all()

    return render_template(
        "ventas/detalle.html",
        pedido=pedido,
        detalles=detalles
    )