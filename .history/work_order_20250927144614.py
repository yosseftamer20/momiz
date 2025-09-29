from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class WorkOrder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(50), unique=True, nullable=False)
    client_name = db.Column(db.String(100), nullable=False)
    salesperson_name = db.Column(db.String(100), nullable=True)
    sheets_per_container = db.Column(db.Float, nullable=True, default=0)
    total_sheets = db.Column(db.Integer, nullable=False)
    pieces_count = db.Column(db.Integer, nullable=True, default=0)
    materials_json = db.Column(db.Text, nullable=True)  # JSON string of selected materials
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<WorkOrder {self.order_number}>'

    def to_dict(self):
        materials = []
        if self.materials_json:
            try:
                materials = json.loads(self.materials_json)
            except:
                materials = []
        
        return {
            'id': self.id,
            'order_number': self.order_number,
            'client_name': self.client_name,
            'salesperson_name': self.salesperson_name,
            'sheets_per_container': self.sheets_per_container,
            'total_sheets': self.total_sheets,
            'pieces_count': self.pieces_count,
            'materials': materials,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def set_materials(self, materials_list):
        """Set the materials as JSON string"""
        self.materials_json = json.dumps(materials_list)

    def get_materials(self):
        """Get the materials as a list"""
        if self.materials_json:
            try:
                return json.loads(self.materials_json)
            except:
                return []
        return []


class MaterialPrice(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)  # 'paper', 'cardboard', 'printing', 'other'
    multiplier_type = db.Column(db.String(20), nullable=False)  # 'container', 'total', 'fixed', 'formula'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<MaterialPrice {self.name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'price': self.price,
            'category': self.category,
            'multiplier_type': self.multiplier_type,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        

