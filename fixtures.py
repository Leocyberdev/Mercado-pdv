from werkzeug.security import generate_password_hash
from models import User, Category, Product
from app import db
import logging

def load_fixtures():
    """Load initial data for testing"""
    
    # Check if data already exists
    if User.query.first():
        logging.info("Fixtures already loaded, skipping...")
        return
    
    try:
        # Create users
        admin = User(
            username='admin',
            email='admin@pdv.com',
            role='manager'
        )
        admin.set_password('admin123')
        
        cashier = User(
            username='caixa',
            email='caixa@pdv.com',
            role='cashier'
        )
        cashier.set_password('caixa123')
        
        db.session.add(admin)
        db.session.add(cashier)
        
        # Create categories
        categories_data = [
            {'name': 'Alimentos', 'description': 'Produtos alimentícios em geral'},
            {'name': 'Bebidas', 'description': 'Bebidas alcóolicas e não alcóolicas'},
            {'name': 'Limpeza', 'description': 'Produtos de limpeza e higiene'},
            {'name': 'Higiene', 'description': 'Produtos de higiene pessoal'},
            {'name': 'Padaria', 'description': 'Pães, bolos e produtos de padaria'},
        ]
        
        categories = []
        for cat_data in categories_data:
            category = Category(**cat_data)
            categories.append(category)
            db.session.add(category)
        
        db.session.flush()  # Get category IDs
        
        # Create products
        products_data = [
            # Alimentos
            {'internal_code': '001', 'name': 'Arroz Branco 5kg', 'price': 25.90, 'stock_quantity': 50, 'category_id': categories[0].id},
            {'internal_code': '002', 'name': 'Feijão Preto 1kg', 'price': 8.50, 'stock_quantity': 30, 'category_id': categories[0].id},
            {'internal_code': '003', 'name': 'Açúcar Cristal 1kg', 'price': 4.20, 'stock_quantity': 40, 'category_id': categories[0].id},
            {'internal_code': '004', 'name': 'Óleo de Soja 900ml', 'price': 6.80, 'stock_quantity': 25, 'category_id': categories[0].id},
            {'internal_code': '005', 'name': 'Sal Refinado 1kg', 'price': 2.10, 'stock_quantity': 60, 'category_id': categories[0].id},
            {'internal_code': '006', 'name': 'Macarrão Espaguete 500g', 'price': 3.75, 'stock_quantity': 35, 'category_id': categories[0].id},
            {'internal_code': '007', 'name': 'Leite Integral 1L', 'price': 4.90, 'stock_quantity': 20, 'category_id': categories[0].id},
            
            # Bebidas
            {'internal_code': '101', 'name': 'Coca-Cola 2L', 'price': 7.50, 'stock_quantity': 24, 'category_id': categories[1].id},
            {'internal_code': '102', 'name': 'Guaraná Antarctica 2L', 'price': 6.90, 'stock_quantity': 18, 'category_id': categories[1].id},
            {'internal_code': '103', 'name': 'Água Mineral 500ml', 'price': 1.50, 'stock_quantity': 100, 'category_id': categories[1].id},
            {'internal_code': '104', 'name': 'Suco de Laranja 1L', 'price': 5.20, 'stock_quantity': 15, 'category_id': categories[1].id},
            {'internal_code': '105', 'name': 'Cerveja Lata 350ml', 'price': 3.80, 'stock_quantity': 48, 'category_id': categories[1].id},
            
            # Limpeza
            {'internal_code': '201', 'name': 'Detergente Neutro 500ml', 'price': 2.90, 'stock_quantity': 30, 'category_id': categories[2].id},
            {'internal_code': '202', 'name': 'Água Sanitária 1L', 'price': 3.50, 'stock_quantity': 25, 'category_id': categories[2].id},
            {'internal_code': '203', 'name': 'Sabão em Pó 1kg', 'price': 12.80, 'stock_quantity': 20, 'category_id': categories[2].id},
            {'internal_code': '204', 'name': 'Amaciante 2L', 'price': 8.90, 'stock_quantity': 15, 'category_id': categories[2].id},
            
            # Higiene
            {'internal_code': '301', 'name': 'Sabonete 90g', 'price': 1.80, 'stock_quantity': 40, 'category_id': categories[3].id},
            {'internal_code': '302', 'name': 'Shampoo 400ml', 'price': 8.50, 'stock_quantity': 12, 'category_id': categories[3].id},
            {'internal_code': '303', 'name': 'Pasta de Dente 90g', 'price': 4.20, 'stock_quantity': 25, 'category_id': categories[3].id},
            {'internal_code': '304', 'name': 'Papel Higiênico 4 rolos', 'price': 6.90, 'stock_quantity': 3, 'category_id': categories[3].id},  # Low stock
            
            # Padaria
            {'internal_code': '401', 'name': 'Pão Francês (kg)', 'price': 8.90, 'stock_quantity': 10, 'category_id': categories[4].id},
            {'internal_code': '402', 'name': 'Pão de Açúcar (kg)', 'price': 12.50, 'stock_quantity': 8, 'category_id': categories[4].id},
            {'internal_code': '403', 'name': 'Bolo de Chocolate (fatia)', 'price': 4.50, 'stock_quantity': 2, 'category_id': categories[4].id},  # Low stock
        ]
        
        for prod_data in products_data:
            product = Product(**prod_data)
            db.session.add(product)
        
        db.session.commit()
        logging.info("Fixtures loaded successfully!")
        
    except Exception as e:
        db.session.rollback()
        logging.error(f"Error loading fixtures: {e}")
        raise
