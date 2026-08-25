from flask import Blueprint, render_template, request, redirect
import configparser
from pathlib import Path

bp_config = Blueprint("config_admin", __name__, url_prefix="/admin")

BASE_DIR = Path(__file__).resolve().parent.parent
INI_PATH = BASE_DIR / "config.ini"


def load_config():

    cfg = configparser.ConfigParser()

    if INI_PATH.exists():
        cfg.read(INI_PATH, encoding="utf-8")

    if "ui" not in cfg:
        cfg["ui"] = {}

    font = cfg["ui"].get("font_family", "Meiryo")

    return font


def save_config(font):

    cfg = configparser.ConfigParser()

    if INI_PATH.exists():
        cfg.read(INI_PATH, encoding="utf-8")

    if "ui" not in cfg:
        cfg["ui"] = {}

    cfg["ui"]["font_family"] = font

    with open(INI_PATH, "w", encoding="utf-8") as f:
        cfg.write(f)


@bp_config.route("/config", methods=["GET", "POST"])
def config():

    if request.method == "POST":

        font = request.form.get("font_family")

        save_config(font)

        return redirect("/admin/config")

    font = load_config()

    return render_template(
        "admin/config.html",
        font=font
    )
