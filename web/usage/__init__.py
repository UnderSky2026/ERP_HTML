from flask import Blueprint

bp_usage = Blueprint("usage", __name__, url_prefix="/usage")

from .create import *
