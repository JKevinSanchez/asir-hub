# Portada pública de ASIR Hub.
from flask import Blueprint, render_template

bp = Blueprint("principal", __name__)


@bp.route("/")
def index():
    return render_template("index.html")
