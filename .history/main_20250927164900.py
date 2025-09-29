import os
from flask import Flask, request, jsonify, send_from_directory, render_template
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), "static"))
app.config["SECRET_KEY"] = "asdf#FGSgvasgf$5$WGT"

# Database config
db_path = os.path.join(os.path.dirname(__file__), "database.db")
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
CORS(app)


# ============================
# Models
# ============================
class WorkOrder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(100), nullable=False)
    client_name = db.Column(db.String(100), nullable=False)
    salesperson_name = db.Column(db.String(100))
    sheets_per_container = db.Column(db.Float, default=0)
    total_sheets = db.Column(db.Integer, default=0)
    pieces_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Material(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(
        db.String(50), nullable=False
    )  # paper, cardboard, printing, other
    price = db.Column(db.Float, default=0.0)
    multiplier_type = db.Column(
        db.String(20), default="fixed"
    )  # container, total, formula, fixed


# ============================
# Routes - Work Orders
# ============================


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/work-orders", methods=["GET"])
def get_work_orders():
    orders = WorkOrder.query.all()
    return jsonify(
        [
            {
                "id": o.id,
                "order_number": o.order_number,
                "client_name": o.client_name,
                "salesperson_name": o.salesperson_name,
                "sheets_per_container": o.sheets_per_container,
                "total_sheets": o.total_sheets,
                "pieces_count": o.pieces_count,
                "created_at": o.created_at.isoformat(),
            }
            for o in orders
        ]
    )


@app.route("/api/work-orders", methods=["POST"])
def create_work_order():
    data = request.get_json()
    if not data or "order_number" not in data:
        return jsonify({"error": "بيانات غير صحيحة"}), 400

    order = WorkOrder(
        order_number=data["order_number"],
        client_name=data["client_name"],
        salesperson_name=data.get("salesperson_name", ""),
        sheets_per_container=data.get("sheets_per_container", 0),
        total_sheets=data.get("total_sheets", 0),
        pieces_count=data.get("pieces_count", 0),
    )
    db.session.add(order)
    db.session.commit()
    return jsonify({"message": "تم إنشاء الأمر", "id": order.id})


@app.route("/api/work-orders/<int:order_id>", methods=["DELETE"])
def delete_work_order(order_id):
    order = WorkOrder.query.get(order_id)
    if not order:
        return jsonify({"error": "الأمر غير موجود"}), 404
    db.session.delete(order)
    db.session.commit()
    return jsonify({"message": "تم حذف الأمر"})


# ============================
# Routes - Materials
# ============================
@app.route("/api/materials", methods=["GET"])
def get_materials():
    mats = Material.query.all()
    return jsonify(
        [
            {
                "id": m.id,
                "name": m.name,
                "category": m.category,
                "price": m.price,
                "multiplier_type": m.multiplier_type,
            }
            for m in mats
        ]
    )


@app.route("/api/materials/<int:mat_id>", methods=["PUT"])
def update_material(mat_id):
    mat = Material.query.get(mat_id)
    if not mat:
        return jsonify({"error": "الخامة غير موجودة"}), 404

    data = request.get_json()
    if "price" in data:
        mat.price = float(data["price"])
    db.session.commit()
    return jsonify({"message": "تم التحديث"})


# @app.route("/api/materials/initialize", methods=["POST"])
# def initialize_materials():
#     default_materials = [
#         # Paper materials (multiplied by sheets per container)
#         {
#             "name": "ورق 350 جم 70*100 (100م)",
#             "price": 85,
#             "category": "paper",
#             "multiplier_type": "container",
#         },
#         {
#             "name": "ورق 350 جم 64*90 (100م)",
#             "price": 85,
#             "category": "paper",
#             "multiplier_type": "container",
#         },
#         {
#             "name": "ورق 300 جم 70*100 (100م)",
#             "price": 75,
#             "category": "paper",
#             "multiplier_type": "container",
#         },
#         {
#             "name": "ورق 300 جم 64*90 (100م)",
#             "price": 75,
#             "category": "paper",
#             "multiplier_type": "container",
#         },
#         {
#             "name": "ورق 250 جم 70*100 (100م)",
#             "price": 72,
#             "category": "paper",
#             "multiplier_type": "container",
#         },
#         {
#             "name": "ورق 250 جم 64*90 (100م)",
#             "price": 72,
#             "category": "paper",
#             "multiplier_type": "container",
#         },
#         {
#             "name": "ورق 150 كوشي 70*100 (250م)",
#             "price": 115,
#             "category": "paper",
#             "multiplier_type": "container",
#         },
#         {
#             "name": "ورق 80 جم",
#             "price": 140,
#             "category": "paper",
#             "multiplier_type": "container",
#         },
#         {
#             "name": "ورق زيبده",
#             "price": 120,
#             "category": "paper",
#             "multiplier_type": "container",
#         },
#         {
#             "name": "استيكر",
#             "price": 106.95,
#             "category": "paper",
#             "multiplier_type": "container",
#         },
#         # Cardboard materials
#         {
#             "name": "كرتون بنى * بنى",
#             "price": 1.15,
#             "category": "cardboard",
#             "multiplier_type": "total",
#         },
#         {
#             "name": "كرتون بنى * ابيض",
#             "price": 1.15,
#             "category": "cardboard",
#             "multiplier_type": "total",
#         },
#         {
#             "name": "كرتون 1000 جرام 30 بالكيلو",
#             "price": 2.3,
#             "category": "cardboard",
#             "multiplier_type": "total",
#         },
#         {
#             "name": "كرتون 1200 جرام 25 بالكيلو",
#             "price": 2.8,
#             "category": "cardboard",
#             "multiplier_type": "total",
#         },
#         {
#             "name": "كرتون 1500 جرام 20 بالكيلو",
#             "price": 3.5,
#             "category": "cardboard",
#             "multiplier_type": "total",
#         },
#         {
#             "name": "كرتون 1800 جرام 18 بالكيلو",
#             "price": 3.88,
#             "category": "cardboard",
#             "multiplier_type": "total",
#         },
#         {
#             "name": "كرتون 2000 جرام 15 بالكيلو",
#             "price": 4.66,
#             "category": "cardboard",
#             "multiplier_type": "total",
#         },
#         # Printing materials
#         {
#             "name": "طباعه 1 لون",
#             "price": 400,
#             "category": "printing",
#             "multiplier_type": "formula",
#         },
#         {
#             "name": "طباعه 2 لون",
#             "price": 400,
#             "category": "printing",
#             "multiplier_type": "formula",
#         },
#         {
#             "name": "طباعه 3 لون",
#             "price": 600,
#             "category": "printing",
#             "multiplier_type": "formula",
#         },
#         {
#             "name": "طباعه 4 لون",
#             "price": 400,
#             "category": "printing",
#             "multiplier_type": "formula",
#         },
#         # Other materials
#         {
#             "name": "سلوفان",
#             "price": 400,
#             "category": "other",
#             "multiplier_type": "fixed",
#         },
#         {"name": "بصمه", "price": 300, "category": "other", "multiplier_type": "fixed"},
#         {
#             "name": "كفراج",
#             "price": 100,
#             "category": "other",
#             "multiplier_type": "fixed",
#         },
#         {
#             "name": "تكسير دباب",
#             "price": 150,
#             "category": "other",
#             "multiplier_type": "fixed",
#         },
#         {
#             "name": "تكسير سلندر",
#             "price": 50,
#             "category": "other",
#             "multiplier_type": "fixed",
#         },
#         {"name": "غراء", "price": 200, "category": "other", "multiplier_type": "fixed"},
#         {
#             "name": "تنظيف",
#             "price": 0.005,
#             "category": "other",
#             "multiplier_type": "fixed",
#         },
#         {
#             "name": "تغليف",
#             "price": 0.005,
#             "category": "other",
#             "multiplier_type": "fixed",
#         },
#         {"name": "بليت", "price": 100, "category": "other", "multiplier_type": "fixed"},
#         {"name": "دمج", "price": 200, "category": "other", "multiplier_type": "fixed"},
#         {"name": "قالب", "price": 300, "category": "other", "multiplier_type": "fixed"},
#         {"name": "حبل", "price": 275, "category": "other", "multiplier_type": "fixed"},
#         {
#             "name": "special",
#             "price": 500,
#             "category": "other",
#             "multiplier_type": "fixed",
#         },
#     ]

#     for d in default_materials:
#         mat = Material(**d)
#         db.session.add(mat)


#     db.session.commit()

#     return jsonify({"message": "تمت إضافة الخامات الافتراضية بنجاح"})


# ============================
# Routes - Calculation
# ============================
@app.route("/api/calculate", methods=["POST"])
def calculate_orders():
    data = request.get_json()
    order_ids = data.get("order_ids", [])
    orders = WorkOrder.query.filter(WorkOrder.id.in_(order_ids)).all()
    mats = Material.query.all()

    results = {"order_details": [], "total_cost": 0}
    total_cost = 0

    for o in orders:
        materials_breakdown = []
        order_cost = 0
        for m in mats:
            if m.multiplier_type == "container":
                cost = m.price * o.sheets_per_container
            elif m.multiplier_type == "total":
                cost = m.price * o.total_sheets
            elif m.multiplier_type == "formula":
                cost = (o.total_sheets / 100.0) * m.price
            else:  # fixed
                cost = m.price

            materials_breakdown.append({"name": m.name, "cost": cost})
            order_cost += cost

        results["order_details"].append(
            {
                "order_number": o.order_number,
                "client_name": o.client_name,
                "materials": materials_breakdown,
                "total_cost": order_cost,
            }
        )
        total_cost += order_cost

    results["total_cost"] = total_cost
    return jsonify(results)


# ============================
# Serve Frontend
# ============================
@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve(path):
    static_folder_path = app.static_folder
    if path != "" and os.path.exists(os.path.join(static_folder_path, path)):
        return send_from_directory(static_folder_path, path)
    else:
        return send_from_directory(static_folder_path, "index.html")


# ============================
# Main
# ============================
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=5000, debug=True)
