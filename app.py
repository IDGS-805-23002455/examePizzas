from flask import Flask
from config import DevelopmentConfig
from models import db
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect

from pizzas import pizzas
from ventas import ventas

app = Flask(__name__)
app.config.from_object(DevelopmentConfig)

db.init_app(app)
migrate = Migrate(app, db)
csrf = CSRFProtect(app)

app.register_blueprint(pizzas)
app.register_blueprint(ventas)

if __name__ == "__main__":
    app.run(debug=True)