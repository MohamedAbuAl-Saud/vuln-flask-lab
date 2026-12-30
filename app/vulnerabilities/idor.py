from flask import Blueprint, abort, render_template, session

from app.auth import login_required
from app.db import get_db

bp = Blueprint("idor", __name__, url_prefix="/idor")


@bp.route("/")
@login_required
def invoice_list():
    db = get_db()
    invoices = db.execute(
        "SELECT id, customer, amount FROM invoices WHERE owner_id = ? ORDER BY id",
        (session["user_id"],),
    ).fetchall()
    return render_template("idor.html", invoices=invoices, invoice=None)


@bp.route("/invoice/<int:invoice_id>")
@login_required
def invoice(invoice_id):
    db = get_db()
    row = db.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,)).fetchone()
    if row is None:
        abort(404)
    invoices = db.execute(
        "SELECT id, customer, amount FROM invoices WHERE owner_id = ? ORDER BY id",
        (session["user_id"],),
    ).fetchall()
    return render_template("idor.html", invoices=invoices, invoice=dict(row))
