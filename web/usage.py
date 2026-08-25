from flask import Blueprint

bp_usage = Blueprint("usage", __name__)

@bp_usage.route("/usage/create")
def create():
    return "USAGE OK"

@bp_usage.route("/history")
def usage_history():
    return "usage history (仮)"
print("★★ usage.py LOADED ★★")

