from flask_wtf import FlaskForm
from wtforms import StringField, RadioField, SelectMultipleField, IntegerField, SubmitField, DateField
from wtforms.validators import DataRequired
from wtforms import validators

class PedidoForm(FlaskForm):

    nombre = StringField("Nombre", validators=[DataRequired()])
    direccion = StringField("Direccion", validators=[DataRequired()])
    telefono = StringField("Telefono", validators=[DataRequired()])
    fecha = DateField("Fecha del pedido", format='%Y-%m-%d', validators=[DataRequired()])

    tamano = RadioField("Tamaño de pizza",
        choices=[
            ('chica', 'Chica $40'),
            ('mediana', 'Mediana $80'),
            ('grande', 'Grande $120')
        ],
        validators=[validators.DataRequired(message="Seleccione un tamaño")]
    )

    ingredientes = SelectMultipleField("Ingredientes",
        choices=[
            ('jamon', 'Jamón $10'),
            ('pina', 'Piña $10'),
            ('champinones', 'Champiñones $10')
        ],
        validators=[validators.DataRequired(message="Seleccione al menos un ingrediente")]
    )

    cantidad = IntegerField("Numero de pizzas", validators=[DataRequired()])

    agregar = SubmitField("Agregar")