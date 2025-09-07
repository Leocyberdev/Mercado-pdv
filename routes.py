from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
from decimal import Decimal
from datetime import datetime, timedelta
from sqlalchemy import func, desc
from models import Product, Category, Sale, SaleItem, User
from app import db, app
import logging

main = Blueprint('main', __name__)

@main.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.is_manager():
            return redirect(url_for('main.products'))
        else:
            return redirect(url_for('main.sales'))
    return redirect(url_for('auth.login'))

@main.route('/sales')
@login_required
def sales():
    if current_user.is_manager():
        products = Product.query.filter_by(active=True).all()
    else:
        products = Product.query.filter_by(active=True).all()
    categories = Category.query.all()
    return render_template('sales.html', products=products, categories=categories)

@main.route('/products')
@login_required
def products():
    if not current_user.is_manager():
        flash('Acesso negado. Apenas gerentes podem acessar esta área.', 'error')
        return redirect(url_for('main.sales'))
    
    search = request.args.get('search', '')
    category_id = request.args.get('category_id', '')
    
    query = Product.query.filter_by(active=True)
    
    if search:
        query = query.filter(Product.name.contains(search) | Product.internal_code.contains(search))
    
    if category_id:
        query = query.filter_by(category_id=category_id)
    
    products = query.order_by(Product.name).all()
    categories = Category.query.all()
    
    return render_template('products.html', products=products, categories=categories, 
                         search=search, category_id=category_id)

@main.route('/product/new', methods=['GET', 'POST'])
@login_required
def new_product():
    if not current_user.is_manager():
        flash('Acesso negado.', 'error')
        return redirect(url_for('main.sales'))
    
    if request.method == 'POST':
        try:
            product = Product(
                internal_code=request.form['internal_code'],
                name=request.form['name'],
                price=Decimal(request.form['price']),
                stock_quantity=int(request.form['stock_quantity']),
                min_stock=int(request.form['min_stock']),
                category_id=int(request.form['category_id'])
            )
            db.session.add(product)
            db.session.commit()
            flash('Produto cadastrado com sucesso!', 'success')
            return redirect(url_for('main.products'))
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao cadastrar produto: {str(e)}', 'error')
    
    categories = Category.query.all()
    return render_template('product_form.html', categories=categories, product=None)

@main.route('/product/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_product(id):
    if not current_user.is_manager():
        flash('Acesso negado.', 'error')
        return redirect(url_for('main.sales'))
    
    product = Product.query.get_or_404(id)
    
    if request.method == 'POST':
        try:
            product.internal_code = request.form['internal_code']
            product.name = request.form['name']
            product.price = Decimal(request.form['price'])
            product.stock_quantity = int(request.form['stock_quantity'])
            product.min_stock = int(request.form['min_stock'])
            product.category_id = int(request.form['category_id'])
            product.updated_at = datetime.utcnow()
            
            db.session.commit()
            flash('Produto atualizado com sucesso!', 'success')
            return redirect(url_for('main.products'))
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao atualizar produto: {str(e)}', 'error')
    
    categories = Category.query.all()
    return render_template('product_form.html', categories=categories, product=product)

@main.route('/api/search_product')
@login_required
def search_product():
    query = request.args.get('q', '').strip()
    if not query:
        return jsonify([])
    
    products = Product.query.filter(
        (Product.internal_code.contains(query) | Product.name.contains(query)) &
        (Product.active == True) &
        (Product.stock_quantity > 0)
    ).limit(10).all()
    
    return jsonify([{
        'id': p.id,
        'internal_code': p.internal_code,
        'name': p.name,
        'price': float(p.price),
        'stock_quantity': p.stock_quantity
    } for p in products])

@main.route('/api/complete_sale', methods=['POST'])
@login_required
def complete_sale():
    try:
        data = request.get_json()
        items = data.get('items', [])
        payment_method = data.get('payment_method')
        
        if not items:
            return jsonify({'success': False, 'message': 'Nenhum item na venda'})
        
        # Create sale
        sale = Sale(
            total_amount=Decimal(str(data['total'])),
            payment_method=payment_method,
            user_id=current_user.id
        )
        db.session.add(sale)
        db.session.flush()  # Get sale ID
        
        # Add sale items and update stock
        for item in items:
            product = Product.query.get(item['product_id'])
            if not product or product.stock_quantity < item['quantity']:
                db.session.rollback()
                return jsonify({'success': False, 'message': f'Estoque insuficiente para {product.name if product else "produto"}'})
            
            sale_item = SaleItem(
                sale_id=sale.id,
                product_id=item['product_id'],
                quantity=item['quantity'],
                unit_price=Decimal(str(item['unit_price'])),
                subtotal=Decimal(str(item['subtotal']))
            )
            db.session.add(sale_item)
            
            # Update stock
            product.stock_quantity -= item['quantity']
        
        db.session.commit()
        return jsonify({'success': True, 'sale_id': sale.id})
        
    except Exception as e:
        db.session.rollback()
        logging.error(f"Error completing sale: {e}")
        return jsonify({'success': False, 'message': 'Erro interno do servidor'})

@main.route('/sale/<int:id>/receipt')
@login_required
def sale_receipt(id):
    sale = Sale.query.get_or_404(id)
    return render_template('sale_receipt.html', sale=sale)

@main.route('/reports')
@login_required
def reports():
    if not current_user.is_manager():
        flash('Acesso negado.', 'error')
        return redirect(url_for('main.sales'))
    
    # Get date range from request
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    # Default to today if no dates provided
    if not start_date:
        start_date = datetime.now().date()
    else:
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
    
    if not end_date:
        end_date = datetime.now().date()
    else:
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    
    # Daily sales report
    daily_sales = db.session.query(
        func.date(Sale.sale_date).label('date'),
        func.count(Sale.id).label('sales_count'),
        func.sum(Sale.total_amount).label('total_revenue')
    ).filter(
        func.date(Sale.sale_date) >= start_date,
        func.date(Sale.sale_date) <= end_date
    ).group_by(func.date(Sale.sale_date)).all()
    
    # Calculate average ticket
    total_sales = sum(s.sales_count for s in daily_sales)
    total_revenue = sum(s.total_revenue or 0 for s in daily_sales)
    avg_ticket = (total_revenue / total_sales) if total_sales > 0 else 0
    
    # Products report
    products_report = db.session.query(
        Product.name,
        func.sum(SaleItem.quantity).label('quantity_sold'),
        func.sum(SaleItem.subtotal).label('total_revenue')
    ).join(SaleItem).join(Sale).filter(
        func.date(Sale.sale_date) >= start_date,
        func.date(Sale.sale_date) <= end_date
    ).group_by(Product.id, Product.name).order_by(desc('quantity_sold')).all()
    
    # Payment methods report
    payment_methods = db.session.query(
        Sale.payment_method,
        func.count(Sale.id).label('count'),
        func.sum(Sale.total_amount).label('total')
    ).filter(
        func.date(Sale.sale_date) >= start_date,
        func.date(Sale.sale_date) <= end_date
    ).group_by(Sale.payment_method).all()
    
    # Low stock products
    low_stock_products = Product.query.filter(
        Product.stock_quantity <= Product.min_stock,
        Product.active == True
    ).all()
    
    return render_template('reports.html',
                         daily_sales=daily_sales,
                         total_sales=total_sales,
                         total_revenue=total_revenue,
                         avg_ticket=avg_ticket,
                         products_report=products_report,
                         payment_methods=payment_methods,
                         low_stock_products=low_stock_products,
                         start_date=start_date,
                         end_date=end_date)

# Register the blueprint
app.register_blueprint(main)
