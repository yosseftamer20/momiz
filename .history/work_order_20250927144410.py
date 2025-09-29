from flask import Blueprint, request, jsonify
from .models import db  # Use relative import if 'models.py' is in the same package

work_orders_bp = Blueprint("work_orders", __name__)

# جلب كل أوردرات العمل
@work_orders_bp.route("/work_orders", methods=["GET"])
def get_work_orders():
    work_orders = WorkOrder.query.all()
    return jsonify([wo.to_dict() for wo in work_orders])

# إنشاء أوردر جديد
@work_orders_bp.route("/work_orders", methods=["POST"])
def create_work_order():
    data = request.get_json()
    if not data.get("order_number") or not data.get("client_name") or not data.get("total_sheets"):
        return jsonify({"error": "البيانات الأساسية ناقصة"}), 400

    new_order = WorkOrder(
        order_number=data["order_number"],
        client_name=data["client_name"],
        salesperson_name=data.get("salesperson_name"),
        sheets_per_container=data.get("sheets_per_container", 0),
        total_sheets=data["total_sheets"],
        pieces_count=data.get("pieces_count", 0)
    )

    # لو فيه خامات مبعوتة
    if "materials" in data:
        new_order.set_materials(data["materials"])

    try:
        db.session.add(new_order)
        db.session.commit()
        return jsonify(new_order.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# تحديث أوردر
@work_orders_bp.route("/work_orders/<int:order_id>", methods=["PUT"])
def update_work_order(order_id):
    order = WorkOrder.query.get_or_404(order_id)
    data = request.get_json()

    if "client_name" in data:
        order.client_name = data["client_name"]
    if "salesperson_name" in data:
        order.salesperson_name = data["salesperson_name"]
    if "sheets_per_container" in data:
        order.sheets_per_container = data["sheets_per_container"]
    if "total_sheets" in data:
        order.total_sheets = data["total_sheets"]
    if "pieces_count" in data:
        order.pieces_count = data["pieces_count"]
    if "materials" in data:
        order.set_materials(data["materials"])

    try:
        db.session.commit()
        return jsonify(order.to_dict())
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# حذف أوردر
@work_orders_bp.route("/work_orders/<int:order_id>", methods=["DELETE"])
def delete_work_order(order_id):
    order = WorkOrder.query.get_or_404(order_id)
    try:
        db.session.delete(order)
        db.session.commit()
        return jsonify({"message": "تم حذف الأوردر"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
