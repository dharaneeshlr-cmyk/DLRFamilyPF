import os
from flask import Flask, jsonify, request, render_template, abort
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__)
CORS(app)

# ── Database config ────────────────────────────────────────────────────
DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://localhost/portfolio")
# Render provides postgres:// but SQLAlchemy needs postgresql://
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URL
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# ── Models ─────────────────────────────────────────────────────────────
class Holding(db.Model):
    __tablename__ = "holdings"

    id         = db.Column(db.Integer, primary_key=True)
    account    = db.Column(db.String(100), nullable=False)
    asset      = db.Column(db.String(50),  nullable=False)
    amount     = db.Column(db.Numeric(15, 2), nullable=False, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            "id":         self.id,
            "account":    self.account,
            "asset":      self.asset,
            "amount":     float(self.amount),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


# ── Seed data ──────────────────────────────────────────────────────────
SEED_DATA = [
    {"account": "Dharaneesh",  "asset": "EPF",       "amount": 1861583},
    {"account": "Amma & Appa", "asset": "FD",         "amount": 1590000},
    {"account": "Dharaneesh",  "asset": "Equity",     "amount": 93500},
    {"account": "Dharaneesh",  "asset": "US Equity",  "amount": 120000},
    {"account": "Dharaneesh",  "asset": "Crypto",     "amount": 170000},
    {"account": "Dharaneesh",  "asset": "Equity",     "amount": 1380000},
    {"account": "Nirmala",     "asset": "Equity",     "amount": 374000},
    {"account": "Radhika",     "asset": "Equity",     "amount": 74000},
]


def seed_if_empty():
    if Holding.query.count() == 0:
        for row in SEED_DATA:
            db.session.add(Holding(**row))
        db.session.commit()
        print("✓ Database seeded with initial data.")


# ── Routes: UI ─────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")


# ── Routes: API ────────────────────────────────────────────────────────
@app.route("/api/holdings", methods=["GET"])
def get_holdings():
    holdings = Holding.query.order_by(Holding.id).all()
    return jsonify([h.to_dict() for h in holdings])


@app.route("/api/holdings", methods=["POST"])
def create_holding():
    data = request.get_json()
    if not data:
        abort(400, "No JSON body provided")

    account = (data.get("account") or "").strip()
    asset   = (data.get("asset")   or "").strip()
    amount  = data.get("amount", 0)

    if not account or not asset:
        abort(400, "account and asset are required")

    try:
        amount = float(amount)
    except (ValueError, TypeError):
        abort(400, "amount must be a number")

    holding = Holding(account=account, asset=asset, amount=amount)
    db.session.add(holding)
    db.session.commit()
    return jsonify(holding.to_dict()), 201


@app.route("/api/holdings/<int:holding_id>", methods=["PUT"])
def update_holding(holding_id):
    holding = Holding.query.get_or_404(holding_id)
    data    = request.get_json()
    if not data:
        abort(400, "No JSON body provided")

    if "account" in data:
        holding.account = (data["account"] or "").strip() or holding.account
    if "asset" in data:
        holding.asset = (data["asset"] or "").strip() or holding.asset
    if "amount" in data:
        try:
            holding.amount = float(data["amount"])
        except (ValueError, TypeError):
            abort(400, "amount must be a number")

    holding.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify(holding.to_dict())


@app.route("/api/holdings/<int:holding_id>", methods=["DELETE"])
def delete_holding(holding_id):
    holding = Holding.query.get_or_404(holding_id)
    db.session.delete(holding)
    db.session.commit()
    return jsonify({"deleted": holding_id})


@app.route("/api/holdings/bulk", methods=["PUT"])
def bulk_update():
    """Update multiple holdings in one request (used by frontend on cell-edit)."""
    data = request.get_json()
    if not isinstance(data, list):
        abort(400, "Expected a JSON array")

    updated = []
    for item in data:
        hid = item.get("id")
        if not hid:
            continue
        holding = Holding.query.get(hid)
        if not holding:
            continue
        if "account" in item:
            holding.account = item["account"]
        if "asset" in item:
            holding.asset   = item["asset"]
        if "amount" in item:
            try:
                holding.amount = float(item["amount"])
            except (ValueError, TypeError):
                pass
        holding.updated_at = datetime.utcnow()
        updated.append(holding)

    db.session.commit()
    return jsonify([h.to_dict() for h in updated])


# ── Init DB & run ──────────────────────────────────────────────────────
with app.app_context():
    db.create_all()
    seed_if_empty()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
