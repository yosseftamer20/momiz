from flask import Blueprint, request, jsonify
from src.models.work_order import db, MaterialPrice

materials_bp = Blueprint('materials', __name__)

@materials_bp.route('/materials', methods=['GET'])
def get_materials():
    """Get all materials and their prices"""
    try:
        materials = MaterialPrice.query.all()
        return jsonify([material.to_dict() for material in materials])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@materials_bp.route('/materials', methods=['POST'])
def create_material():
    """Create a new material price"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('name'):
            return jsonify({'error': 'اسم الخامة مطلوب'}), 400
        if data.get('price') is None:
            return jsonify({'error': 'سعر الخامة مطلوب'}), 400
        if not data.get('category'):
            return jsonify({'error': 'فئة الخامة مطلوبة'}), 400
        if not data.get('multiplier_type'):
            return jsonify({'error': 'نوع المضاعف مطلوب'}), 400

        # Check if material already exists
        existing_material = MaterialPrice.query.filter_by(name=data['name']).first()
        if existing_material:
            return jsonify({'error': 'اسم الخامة موجود بالفعل'}), 400

        # Create new material
        material = MaterialPrice(
            name=data['name'],
            price=float(data['price']),
            category=data['category'],
            multiplier_type=data['multiplier_type']
        )

        db.session.add(material)
        db.session.commit()

        return jsonify(material.to_dict()), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@materials_bp.route('/materials/<int:material_id>', methods=['PUT'])
def update_material(material_id):
    """Update a material price"""
    try:
        material = MaterialPrice.query.get_or_404(material_id)
        data = request.get_json()

        # Update fields
        if 'name' in data:
            material.name = data['name']
        if 'price' in data:
            material.price = float(data['price'])
        if 'category' in data:
            material.category = data['category']
        if 'multiplier_type' in data:
            material.multiplier_type = data['multiplier_type']

        db.session.commit()
        return jsonify(material.to_dict())

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@materials_bp.route('/materials/<int:material_id>', methods=['DELETE'])
def delete_material(material_id):
    """Delete a material"""
    try:
        material = MaterialPrice.query.get_or_404(material_id)
        db.session.delete(material)
        db.session.commit()
        return jsonify({'message': 'تم حذف الخامة بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@materials_bp.route('/materials/initialize', methods=['POST'])
def initialize_default_materials():
    """Initialize default materials from the Excel data"""
    try:
        # Clear existing materials
        MaterialPrice.query.delete()
        
        # Default materials based on the Excel sheet
        default_materials = [
            # Paper materials (multiplied by sheets per container)
            {'name': 'ورق 350 جم 70*100 (100م)', 'price': 85, 'category': 'paper', 'multiplier_type': 'container'},
            {'name': 'ورق 350 جم 64*90 (100م)', 'price': 85, 'category': 'paper', 'multiplier_type': 'container'},
            {'name': 'ورق 300 جم 70*100 (100م)', 'price': 75, 'category': 'paper', 'multiplier_type': 'container'},
            {'name': 'ورق 300 جم 64*90 (100م)', 'price': 75, 'category': 'paper', 'multiplier_type': 'container'},
            {'name': 'ورق 250 جم 70*100 (100م)', 'price': 72, 'category': 'paper', 'multiplier_type': 'container'},
            {'name': 'ورق 250 جم 64*90 (100م)', 'price': 72, 'category': 'paper', 'multiplier_type': 'container'},
            {'name': 'ورق 150 كوشي 70*100 (250م)', 'price': 115, 'category': 'paper', 'multiplier_type': 'container'},
            {'name': 'ورق 80 جم', 'price': 140, 'category': 'paper', 'multiplier_type': 'container'},
            {'name': 'ورق زيبده', 'price': 120, 'category': 'paper', 'multiplier_type': 'container'},
            {'name': 'استيكر', 'price': 106.95, 'category': 'paper', 'multiplier_type': 'container'},
            
            # Cardboard materials (multiplied by total sheets)
            {'name': 'كرتون بنى * بنى', 'price': 1.15, 'category': 'cardboard', 'multiplier_type': 'total'},
            {'name': 'كرتون بنى * ابيض', 'price': 1.15, 'category': 'cardboard', 'multiplier_type': 'total'},
            {'name': 'كرتون 1000 جرام 30 بالكيلو', 'price': 2.3, 'category': 'cardboard', 'multiplier_type': 'total'},
            {'name': 'كرتون 1200 جرام 25 بالكيلو', 'price': 2.8, 'category': 'cardboard', 'multiplier_type': 'total'},
            {'name': 'كرتون 1500 جرام 20 بالكيلو', 'price': 3.5, 'category': 'cardboard', 'multiplier_type': 'total'},
            {'name': 'كرتون 1800 جرام 18 بالكيلو', 'price': 3.88, 'category': 'cardboard', 'multiplier_type': 'total'},
            {'name': 'كرتون 2000 جرام 15 بالكيلو', 'price': 4.66, 'category': 'cardboard', 'multiplier_type': 'total'},
            
            # Printing materials (with special formula)
            {'name': 'طباعه 1 لون', 'price': 400, 'category': 'printing', 'multiplier_type': 'formula'},
            {'name': 'طباعه 2 لون', 'price': 400, 'category': 'printing', 'multiplier_type': 'formula'},
            {'name': 'طباعه 3 لون', 'price': 600, 'category': 'printing', 'multiplier_type': 'formula'},
            {'name': 'طباعه 4 لون', 'price': 400, 'category': 'printing', 'multiplier_type': 'formula'},
            
            # Other materials (fixed prices)
            {'name': 'سلوفان', 'price': 400, 'category': 'other', 'multiplier_type': 'fixed'},
            {'name': 'بصمه', 'price': 300, 'category': 'other', 'multiplier_type': 'fixed'},
            {'name': 'كفراج', 'price': 100, 'category': 'other', 'multiplier_type': 'fixed'},
            {'name': 'تكسير دباب', 'price': 150, 'category': 'other', 'multiplier_type': 'fixed'},
            {'name': 'تكسير سلندر', 'price': 50, 'category': 'other', 'multiplier_type': 'fixed'},
            {'name': 'غراء', 'price': 200, 'category': 'other', 'multiplier_type': 'fixed'},
            {'name': 'تنظيف', 'price': 0.005, 'category': 'other', 'multiplier_type': 'fixed'},
            {'name': 'تغليف', 'price': 0.005, 'category': 'other', 'multiplier_type': 'fixed'},
            {'name': 'بليت', 'price': 100, 'category': 'other', 'multiplier_type': 'fixed'},
            {'name': 'دمج', 'price': 200, 'category': 'other', 'multiplier_type': 'fixed'},
            {'name': 'قالب', 'price': 300, 'category': 'other', 'multiplier_type': 'fixed'},
            {'name': 'حبل', 'price': 275, 'category': 'other', 'multiplier_type': 'fixed'},
            {'name': 'special', 'price': 500, 'category': 'other', 'multiplier_type': 'fixed'},
        ]

        # Add all default materials
        for material_data in default_materials:
            material = MaterialPrice(**material_data)
            db.session.add(material)

        db.session.commit()
        
        return jsonify({'message': 'تم تهيئة الخامات الافتراضية بنجاح'})

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

