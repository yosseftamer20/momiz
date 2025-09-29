from flask import Blueprint, request, jsonify
from src.models.work_order import db, WorkOrder, MaterialPrice
import json

work_orders_bp = Blueprint('work_orders', __name__)

@work_orders_bp.route('/work-orders', methods=['GET'])
def get_work_orders():
    """Get all work orders"""
    try:
        work_orders = WorkOrder.query.all()
        return jsonify([order.to_dict() for order in work_orders])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@work_orders_bp.route('/work-orders', methods=['POST'])
def create_work_order():
    """Create a new work order"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('order_number'):
            return jsonify({'error': 'رقم أمر التشغيل مطلوب'}), 400
        if not data.get('client_name'):
            return jsonify({'error': 'اسم العميل مطلوب'}), 400
        if not data.get('total_sheets'):
            return jsonify({'error': 'عدد الورق الإجمالي مطلوب'}), 400

        # Check if order number already exists
        existing_order = WorkOrder.query.filter_by(order_number=data['order_number']).first()
        if existing_order:
            return jsonify({'error': 'رقم أمر التشغيل موجود بالفعل'}), 400

        # Create new work order
        work_order = WorkOrder(
            order_number=data['order_number'],
            client_name=data['client_name'],
            salesperson_name=data.get('salesperson_name', ''),
            sheets_per_container=float(data.get('sheets_per_container', 0)),
            total_sheets=int(data['total_sheets']),
            pieces_count=int(data.get('pieces_count', 0))
        )
        
        # Set materials if provided
        if data.get('materials'):
            work_order.set_materials(data['materials'])

        db.session.add(work_order)
        db.session.commit()

        return jsonify(work_order.to_dict()), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@work_orders_bp.route('/work-orders/<int:order_id>', methods=['GET'])
def get_work_order(order_id):
    """Get a specific work order"""
    try:
        work_order = WorkOrder.query.get_or_404(order_id)
        return jsonify(work_order.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@work_orders_bp.route('/work-orders/<int:order_id>', methods=['PUT'])
def update_work_order(order_id):
    """Update a work order"""
    try:
        work_order = WorkOrder.query.get_or_404(order_id)
        data = request.get_json()

        # Update fields
        if 'order_number' in data:
            work_order.order_number = data['order_number']
        if 'client_name' in data:
            work_order.client_name = data['client_name']
        if 'salesperson_name' in data:
            work_order.salesperson_name = data['salesperson_name']
        if 'sheets_per_container' in data:
            work_order.sheets_per_container = float(data['sheets_per_container'])
        if 'total_sheets' in data:
            work_order.total_sheets = int(data['total_sheets'])
        if 'pieces_count' in data:
            work_order.pieces_count = int(data['pieces_count'])
        if 'materials' in data:
            work_order.set_materials(data['materials'])

        db.session.commit()
        return jsonify(work_order.to_dict())

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@work_orders_bp.route('/work-orders/<int:order_id>', methods=['DELETE'])
def delete_work_order(order_id):
    """Delete a work order"""
    try:
        work_order = WorkOrder.query.get_or_404(order_id)
        db.session.delete(work_order)
        db.session.commit()
        return jsonify({'message': 'تم حذف أمر التشغيل بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@work_orders_bp.route('/calculate', methods=['POST'])
def calculate_total_cost():
    """Calculate total cost for selected work orders"""
    try:
        data = request.get_json()
        order_ids = data.get('order_ids', [])
        
        if not order_ids:
            return jsonify({'error': 'لم يتم اختيار أي أوامر تشغيل'}), 400

        # Get selected work orders
        work_orders = WorkOrder.query.filter(WorkOrder.id.in_(order_ids)).all()
        
        if not work_orders:
            return jsonify({'error': 'لم يتم العثور على أوامر التشغيل المحددة'}), 404

        # Get all material prices
        material_prices = {mp.name: mp for mp in MaterialPrice.query.all()}
        
        total_cost = 0
        order_details = []

        for order in work_orders:
            order_cost = 0
            order_breakdown = {
                'order_number': order.order_number,
                'client_name': order.client_name,
                'materials': []
            }

            materials = order.get_materials()
            
            for material_name in materials:
                if material_name in material_prices:
                    material_price = material_prices[material_name]
                    cost = calculate_material_cost(material_price, order)
                    
                    order_breakdown['materials'].append({
                        'name': material_name,
                        'price': material_price.price,
                        'cost': cost
                    })
                    
                    order_cost += cost

            order_breakdown['total_cost'] = order_cost
            order_details.append(order_breakdown)
            total_cost += order_cost

        return jsonify({
            'total_cost': total_cost,
            'order_details': order_details
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

def calculate_material_cost(material_price, work_order):
    """Calculate cost for a specific material based on its type"""
    base_price = material_price.price
    
    if material_price.multiplier_type == 'container':
        # Multiply by sheets per container
        return base_price * work_order.sheets_per_container
    elif material_price.multiplier_type == 'total':
        # Multiply by total sheets
        return base_price * work_order.total_sheets
    elif material_price.multiplier_type == 'formula':
        # Special formula for printing: (total_sheets - 1000) * 0.15
        if 'طباعه' in material_price.name:
            formula_result = max(0, (work_order.total_sheets - 1000) * 0.15)
            return base_price + formula_result
        else:
            return base_price
    else:
        # Fixed price
        return base_price

