"""
FreshCart - Grocery Delivery Website
Main Flask Application
"""

from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import random
import os
from io import BytesIO
import base64

app = Flask(__name__)
app.config['SECRET_KEY'] = 'freshcart-secret-key-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///freshcart.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# ==================== DATABASE MODELS ====================

class User(UserMixin, db.Model):
    """User model for authentication and user management"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    phone = db.Column(db.String(20))
    address = db.Column(db.Text)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    orders = db.relationship('Order', backref='user', lazy=True)
    wishlist = db.relationship('Wishlist', backref='user', lazy=True)
    subscriptions = db.relationship('Subscription', backref='user', lazy=True)

class Category(db.Model):
    """Category model for product categorization"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.Text)
    image_url = db.Column(db.String(500))
    
    # Relationships
    products = db.relationship('Product', backref='category', lazy=True)

class Product(db.Model):
    """Product model for grocery items"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    discount_price = db.Column(db.Float)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    stock = db.Column(db.Integer, default=0)
    image_url = db.Column(db.String(500), nullable=False)
    unit = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    order_items = db.relationship('OrderItem', backref='product', lazy=True)
    wishlist_items = db.relationship('Wishlist', backref='product', lazy=True)
    
    @property
    def final_price(self):
        """Calculate final price after discount"""
        return self.discount_price if self.discount_price else self.price
    
    @property
    def stock_status(self):
        """Get stock status text"""
        if self.stock == 0:
            return "Out of Stock"
        elif self.stock < 10:
            return "Low Stock"
        else:
            return "In Stock"

class Order(db.Model):
    """Order model for customer orders"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    gst_amount = db.Column(db.Float, default=0)
    delivery_charge = db.Column(db.Float, default=0)
    discount_amount = db.Column(db.Float, default=0)
    final_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='Pending')  # Pending, Processing, Delivered, Cancelled
    payment_method = db.Column(db.String(20))
    payment_status = db.Column(db.String(20), default='Pending')
    delivery_address = db.Column(db.Text)
    delivery_time = db.Column(db.DateTime)
    estimated_delivery = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    coupon_code = db.Column(db.String(20))
    
    # Relationships
    items = db.relationship('OrderItem', backref='order', lazy=True, cascade='all, delete-orphan')

class OrderItem(db.Model):
    """Order item model for individual products in an order"""
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)
    total = db.Column(db.Float, nullable=False)

class Coupon(db.Model):
    """Coupon model for discounts"""
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False)
    discount_type = db.Column(db.String(10))  # percentage or fixed
    discount_value = db.Column(db.Float, nullable=False)
    min_order_value = db.Column(db.Float, default=0)
    max_discount = db.Column(db.Float)
    valid_from = db.Column(db.DateTime, default=datetime.utcnow)
    valid_until = db.Column(db.DateTime)
    usage_limit = db.Column(db.Integer, default=100)
    used_count = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Wishlist(db.Model):
    """Wishlist model for saved products"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('user_id', 'product_id', name='unique_user_product'),)

class Subscription(db.Model):
    """Subscription model for recurring deliveries"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    plan_type = db.Column(db.String(20), nullable=False)  # Daily, Weekly, Monthly, Custom
    frequency = db.Column(db.String(20))  # Daily, Weekly, Monthly
    delivery_time_slot = db.Column(db.String(50))
    discount_percentage = db.Column(db.Float, default=10)
    total_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='Active')  # Active, Paused, Cancelled
    start_date = db.Column(db.DateTime, default=datetime.utcnow)
    next_delivery_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    items = db.relationship('SubscriptionItem', backref='subscription', lazy=True, cascade='all, delete-orphan')

class SubscriptionItem(db.Model):
    """Subscription item model for products in a subscription"""
    id = db.Column(db.Integer, primary_key=True)
    subscription_id = db.Column(db.Integer, db.ForeignKey('subscription.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)

# ==================== FLASK-LOGIN LOADER ====================

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ==================== CONTEXT PROCESSORS ====================

@app.context_processor
def inject_cart_count():
    """Make cart_count available in all templates"""
    return {'cart_count': get_cart_count()}

# ==================== HELPER FUNCTIONS ====================

def get_cart():
    """Get cart from session"""
    return session.get('cart', {})

def save_cart(cart):
    """Save cart to session"""
    session['cart'] = cart

def calculate_cart_total(cart):
    """Calculate cart total with GST and delivery charges"""
    subtotal = 0
    for product_id, quantity in cart.items():
        product = Product.query.get(int(product_id))
        if product:
            subtotal += product.final_price * quantity
    
    gst = subtotal * 0.05  # 5% GST
    delivery_charge = 40 if subtotal > 0 else 0  # Fixed delivery charge
    total = subtotal + gst + delivery_charge
    
    return {
        'subtotal': subtotal,
        'gst': gst,
        'delivery_charge': delivery_charge,
        'total': total
    }

def get_cart_count():
    """Get total number of items in cart"""
    cart = get_cart()
    return sum(cart.values())

def get_recommendations():
    """Get AI-based product recommendations"""
    # Simple recommendation logic based on popular items
    products = Product.query.filter(Product.stock > 0).all()
    # Randomly select 4 products as recommendations
    return random.sample(products, min(4, len(products)))

def get_delivery_time():
    """Get estimated delivery time"""
    hours = random.randint(30, 90)
    if hours < 60:
        return f"{hours} mins"
    else:
        return f"{hours // 60} hour {hours % 60} mins"

# ==================== ROUTES ====================

@app.route('/')
def index():
    """Homepage route"""
    categories = Category.query.all()
    products = Product.query.filter(Product.stock > 0).limit(12).all()
    recommendations = get_recommendations()
    
    return render_template('index.html', 
                         categories=categories, 
                         products=products,
                         recommendations=recommendations)

@app.route('/products')
def products():
    """Product listing page"""
    category_id = request.args.get('category')
    search = request.args.get('search', '')
    
    query = Product.query.filter(Product.stock > 0)
    
    if category_id:
        query = query.filter_by(category_id=int(category_id))
    
    if search:
        query = query.filter(Product.name.ilike(f'%{search}%'))
    
    products = query.all()
    categories = Category.query.all()
    
    return render_template('products.html', 
                         products=products, 
                         categories=categories,
                         selected_category=int(category_id) if category_id else None)

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    """Product detail page"""
    product = Product.query.get_or_404(product_id)
    related_products = Product.query.filter(
        Product.category_id == product.category_id,
        Product.id != product_id,
        Product.stock > 0
    ).limit(4).all()
    
    return render_template('product_detail.html', 
                         product=product,
                         related_products=related_products)

@app.route('/cart')
def cart():
    """Shopping cart page"""
    cart = get_cart()
    cart_items = []
    subtotal = 0
    
    for product_id, quantity in cart.items():
        product = Product.query.get(int(product_id))
        if product:
            item_total = product.final_price * quantity
            subtotal += item_total
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'total': item_total
            })
    
    cart_totals = calculate_cart_total(cart)
    
    return render_template('cart.html', 
                         cart_items=cart_items,
                         cart_totals=cart_totals)

@app.route('/add_to_cart/<int:product_id>')
def add_to_cart(product_id):
    """Add product to cart"""
    cart = get_cart()
    product_id_str = str(product_id)
    
    if product_id_str in cart:
        cart[product_id_str] += 1
    else:
        cart[product_id_str] = 1
    
    save_cart(cart)
    flash('Product added to cart!', 'success')
    
    return redirect(request.referrer or url_for('index'))

@app.route('/update_cart/<int:product_id>/<action>')
def update_cart(product_id, action):
    """Update cart quantity"""
    cart = get_cart()
    product_id_str = str(product_id)
    
    if product_id_str in cart:
        if action == 'increase':
            cart[product_id_str] += 1
        elif action == 'decrease':
            if cart[product_id_str] > 1:
                cart[product_id_str] -= 1
            else:
                del cart[product_id_str]
    
    save_cart(cart)
    return redirect(url_for('cart'))

@app.route('/remove_from_cart/<int:product_id>')
def remove_from_cart(product_id):
    """Remove product from cart"""
    cart = get_cart()
    product_id_str = str(product_id)
    
    if product_id_str in cart:
        del cart[product_id_str]
        save_cart(cart)
        flash('Product removed from cart!', 'success')
    
    return redirect(url_for('cart'))

@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    """Checkout page"""
    cart = get_cart()
    
    if not cart:
        flash('Your cart is empty!', 'warning')
        return redirect(url_for('products'))
    
    cart_totals = calculate_cart_total(cart)
    
    if request.method == 'POST':
        # Process order
        address = request.form.get('address')
        payment_method = request.form.get('payment_method')
        coupon_code = request.form.get('coupon_code')
        
        # Apply coupon if provided
        discount = 0
        if coupon_code:
            coupon = Coupon.query.filter_by(code=coupon_code, is_active=True).first()
            if coupon:
                if coupon.discount_type == 'percentage':
                    discount = cart_totals['subtotal'] * (coupon.discount_value / 100)
                else:
                    discount = coupon.discount_value
                discount = min(discount, coupon.max_discount) if coupon.max_discount else discount
        
        final_amount = cart_totals['total'] - discount
        
        # Create order
        order = Order(
            user_id=current_user.id,
            total_amount=cart_totals['subtotal'],
            gst_amount=cart_totals['gst'],
            delivery_charge=cart_totals['delivery_charge'],
            discount_amount=discount,
            final_amount=final_amount,
            payment_method=payment_method,
            payment_status='Paid' if payment_method == 'UPI' else 'Pending',
            delivery_address=address,
            estimated_delivery=get_delivery_time(),
            coupon_code=coupon_code
        )
        
        db.session.add(order)
        db.session.flush()
        
        # Add order items
        for product_id, quantity in cart.items():
            product = Product.query.get(int(product_id))
            if product:
                order_item = OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    quantity=quantity,
                    price=product.final_price,
                    total=product.final_price * quantity
                )
                db.session.add(order_item)
                
                # Update stock
                product.stock -= quantity
        
        # Clear cart
        session['cart'] = {}
        
        db.session.commit()
        
        flash('Order placed successfully!', 'success')
        return redirect(url_for('order_confirmation', order_id=order.id))
    
    return render_template('checkout.html', 
                         cart_totals=cart_totals,
                         user=current_user)

@app.route('/order_confirmation/<int:order_id>')
@login_required
def order_confirmation(order_id):
    """Order confirmation page"""
    order = Order.query.get_or_404(order_id)
    
    return render_template('order_confirmation.html', 
                         order=order)

@app.route('/my_orders')
@login_required
def my_orders():
    """User's order history"""
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    
    return render_template('my_orders.html', 
                         orders=orders)

@app.route('/invoice/<int:order_id>')
@login_required
def invoice(order_id):
    """Generate invoice for order"""
    order = Order.query.get_or_404(order_id)
    
    # Simple HTML invoice
    invoice_html = f"""
    <html>
    <head>
        <title>Invoice #{order.id}</title>
        <style>
            body {{ font-family: Arial, sans-serif; padding: 20px; }}
            .header {{ text-align: center; margin-bottom: 30px; }}
            .info {{ margin-bottom: 20px; }}
            table {{ width: 100%; border-collapse: collapse; margin-bottom: 20px; }}
            th, td {{ border: 1px solid #ddd; padding: 10px; text-align: left; }}
            th {{ background-color: #4CAF50; color: white; }}
            .total {{ text-align: right; font-size: 18px; font-weight: bold; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>FreshCart</h1>
            <h2>Invoice #{order.id}</h2>
            <p>Date: {order.created_at.strftime('%Y-%m-%d %H:%M')}</p>
        </div>
        
        <div class="info">
            <h3>Customer Details:</h3>
            <p>Name: {current_user.username}</p>
            <p>Email: {current_user.email}</p>
            <p>Address: {order.delivery_address}</p>
        </div>
        
        <table>
            <tr>
                <th>Product</th>
                <th>Quantity</th>
                <th>Price</th>
                <th>Total</th>
            </tr>
    """
    
    for item in order.items:
        invoice_html += f"""
            <tr>
                <td>{item.product.name}</td>
                <td>{item.quantity}</td>
                <td>₹{item.price:.2f}</td>
                <td>₹{item.total:.2f}</td>
            </tr>
        """
    
    invoice_html += f"""
        </table>
        
        <div class="total">
            <p>Subtotal: ₹{order.total_amount:.2f}</p>
            <p>GST (5%): ₹{order.gst_amount:.2f}</p>
            <p>Delivery Charge: ₹{order.delivery_charge:.2f}</p>
            <p>Discount: -₹{order.discount_amount:.2f}</p>
            <p><strong>Total: ₹{order.final_amount:.2f}</strong></p>
        </div>
        
        <p>Payment Method: {order.payment_method}</p>
        <p>Status: {order.status}</p>
    </body>
    </html>
    """
    
    return invoice_html

# ==================== AUTHENTICATION ROUTES ====================

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        phone = request.form.get('phone')
        
        # Check if user already exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists!', 'danger')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered!', 'danger')
            return redirect(url_for('register'))
        
        # Create new user
        user = User(
            username=username,
            email=email,
            password=generate_password_hash(password),
            phone=phone
        )
        
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash('Login successful!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password!', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    flash('You have been logged out!', 'success')
    return redirect(url_for('index'))

# ==================== WISHLIST ROUTES ====================

@app.route('/wishlist')
@login_required
def wishlist():
    """User's wishlist"""
    wishlist_items = Wishlist.query.filter_by(user_id=current_user.id).all()
    
    return render_template('wishlist.html', 
                         wishlist_items=wishlist_items)

@app.route('/add_to_wishlist/<int:product_id>')
@login_required
def add_to_wishlist(product_id):
    """Add product to wishlist"""
    existing = Wishlist.query.filter_by(
        user_id=current_user.id,
        product_id=product_id
    ).first()
    
    if not existing:
        wishlist_item = Wishlist(
            user_id=current_user.id,
            product_id=product_id
        )
        db.session.add(wishlist_item)
        db.session.commit()
        flash('Product added to wishlist!', 'success')
    else:
        flash('Product already in wishlist!', 'info')
    
    return redirect(request.referrer or url_for('index'))

@app.route('/remove_from_wishlist/<int:wishlist_id>')
@login_required
def remove_from_wishlist(wishlist_id):
    """Remove product from wishlist"""
    wishlist_item = Wishlist.query.get_or_404(wishlist_id)
    
    if wishlist_item.user_id == current_user.id:
        db.session.delete(wishlist_item)
        db.session.commit()
        flash('Product removed from wishlist!', 'success')
    
    return redirect(url_for('wishlist'))

# ==================== SUBSCRIPTION ROUTES ====================

@app.route('/subscriptions')
@login_required
def subscriptions():
    """Subscription plans page"""
    user_subscriptions = Subscription.query.filter_by(user_id=current_user.id).all()
    
    return render_template('subscriptions.html', 
                         user_subscriptions=user_subscriptions)

@app.route('/create_subscription', methods=['GET', 'POST'])
@login_required
def create_subscription():
    """Create new subscription"""
    cart = get_cart()
    
    if not cart:
        flash('Add products to cart first!', 'warning')
        return redirect(url_for('products'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        plan_type = request.form.get('plan_type')
        frequency = request.form.get('frequency')
        delivery_time_slot = request.form.get('delivery_time_slot')
        
        # Calculate subscription total with discount
        cart_totals = calculate_cart_total(cart)
        discount_percent = 10  # Default 10% discount
        
        if plan_type == 'Daily':
            discount_percent = 15
        elif plan_type == 'Weekly':
            discount_percent = 12
        elif plan_type == 'Monthly':
            discount_percent = 10
        
        discount_amount = cart_totals['subtotal'] * (discount_percent / 100)
        total_amount = cart_totals['total'] - discount_amount
        
        # Calculate next delivery date
        next_delivery = datetime.utcnow()
        if frequency == 'Daily':
            next_delivery += timedelta(days=1)
        elif frequency == 'Weekly':
            next_delivery += timedelta(weeks=1)
        elif frequency == 'Monthly':
            next_delivery += timedelta(days=30)
        
        # Create subscription
        subscription = Subscription(
            user_id=current_user.id,
            name=name,
            plan_type=plan_type,
            frequency=frequency,
            delivery_time_slot=delivery_time_slot,
            discount_percentage=discount_percent,
            total_amount=total_amount,
            next_delivery_date=next_delivery
        )
        
        db.session.add(subscription)
        db.session.flush()
        
        # Add subscription items
        for product_id, quantity in cart.items():
            product = Product.query.get(int(product_id))
            if product:
                sub_item = SubscriptionItem(
                    subscription_id=subscription.id,
                    product_id=product.id,
                    quantity=quantity,
                    price=product.final_price
                )
                db.session.add(sub_item)
        
        # Clear cart
        session['cart'] = {}
        
        db.session.commit()
        
        flash('Subscription created successfully!', 'success')
        return redirect(url_for('subscriptions'))
    
    cart_totals = calculate_cart_total(cart)
    
    return render_template('create_subscription.html', 
                         cart_totals=cart_totals)

@app.route('/subscription/<int:subscription_id>/<action>')
@login_required
def manage_subscription(subscription_id, action):
    """Manage subscription (pause/resume/cancel)"""
    subscription = Subscription.query.get_or_404(subscription_id)
    
    if subscription.user_id != current_user.id:
        flash('Unauthorized access!', 'danger')
        return redirect(url_for('subscriptions'))
    
    if action == 'pause':
        subscription.status = 'Paused'
        flash('Subscription paused!', 'success')
    elif action == 'resume':
        subscription.status = 'Active'
        flash('Subscription resumed!', 'success')
    elif action == 'cancel':
        subscription.status = 'Cancelled'
        flash('Subscription cancelled!', 'success')
    
    db.session.commit()
    return redirect(url_for('subscriptions'))

# ==================== ADMIN ROUTES ====================

@app.route('/admin')
@login_required
def admin_dashboard():
    """Admin dashboard"""
    if not current_user.is_admin:
        flash('Access denied!', 'danger')
        return redirect(url_for('index'))
    
    total_orders = Order.query.count()
    total_users = User.query.count()
    total_products = Product.query.count()
    total_revenue = db.session.query(db.func.sum(Order.final_amount)).scalar() or 0
    
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(10).all()
    products = Product.query.all()
    coupons = Coupon.query.all()
    
    return render_template('admin/dashboard.html',
                         total_orders=total_orders,
                         total_users=total_users,
                         total_products=total_products,
                         total_revenue=total_revenue,
                         recent_orders=recent_orders,
                         products=products,
                         coupons=coupons)

@app.route('/admin/products', methods=['GET', 'POST'])
@login_required
def admin_products():
    """Admin product management"""
    if not current_user.is_admin:
        flash('Access denied!', 'danger')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        # Add new product
        name = request.form.get('name')
        description = request.form.get('description')
        price = float(request.form.get('price'))
        category_id = int(request.form.get('category_id'))
        stock = int(request.form.get('stock'))
        image_url = request.form.get('image_url')
        unit = request.form.get('unit')
        discount_price = float(request.form.get('discount_price')) if request.form.get('discount_price') else None
        
        product = Product(
            name=name,
            description=description,
            price=price,
            discount_price=discount_price,
            category_id=category_id,
            stock=stock,
            image_url=image_url,
            unit=unit
        )
        
        db.session.add(product)
        db.session.commit()
        
        flash('Product added successfully!', 'success')
        return redirect(url_for('admin_products'))
    
    products = Product.query.all()
    categories = Category.query.all()
    
    return render_template('admin/products.html', 
                         products=products,
                         categories=categories)

@app.route('/admin/products/edit/<int:product_id>', methods=['GET', 'POST'])
@login_required
def admin_edit_product(product_id):
    """Edit product"""
    if not current_user.is_admin:
        flash('Access denied!', 'danger')
        return redirect(url_for('index'))
    
    product = Product.query.get_or_404(product_id)
    
    if request.method == 'POST':
        product.name = request.form.get('name')
        product.description = request.form.get('description')
        product.price = float(request.form.get('price'))
        product.category_id = int(request.form.get('category_id'))
        product.stock = int(request.form.get('stock'))
        product.image_url = request.form.get('image_url')
        product.unit = request.form.get('unit')
        product.discount_price = float(request.form.get('discount_price')) if request.form.get('discount_price') else None
        
        db.session.commit()
        flash('Product updated successfully!', 'success')
        return redirect(url_for('admin_products'))
    
    categories = Category.query.all()
    
    return render_template('admin/edit_product.html', 
                         product=product,
                         categories=categories)

@app.route('/admin/products/delete/<int:product_id>')
@login_required
def admin_delete_product(product_id):
    """Delete product"""
    if not current_user.is_admin:
        flash('Access denied!', 'danger')
        return redirect(url_for('index'))
    
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    
    flash('Product deleted successfully!', 'success')
    return redirect(url_for('admin_products'))

@app.route('/admin/orders')
@login_required
def admin_orders():
    """Admin order management"""
    if not current_user.is_admin:
        flash('Access denied!', 'danger')
        return redirect(url_for('index'))
    
    orders = Order.query.order_by(Order.created_at.desc()).all()
    
    return render_template('admin/orders.html', orders=orders)

@app.route('/admin/orders/update/<int:order_id>/<status>')
@login_required
def admin_update_order(order_id, status):
    """Update order status"""
    if not current_user.is_admin:
        flash('Access denied!', 'danger')
        return redirect(url_for('index'))
    
    order = Order.query.get_or_404(order_id)
    order.status = status
    
    if status == 'Delivered':
        order.payment_status = 'Paid'
    
    db.session.commit()
    flash('Order status updated!', 'success')
    return redirect(url_for('admin_orders'))

@app.route('/admin/coupons', methods=['GET', 'POST'])
@login_required
def admin_coupons():
    """Admin coupon management"""
    if not current_user.is_admin:
        flash('Access denied!', 'danger')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        code = request.form.get('code')
        discount_type = request.form.get('discount_type')
        discount_value = float(request.form.get('discount_value'))
        min_order_value = float(request.form.get('min_order_value'))
        max_discount = float(request.form.get('max_discount')) if request.form.get('max_discount') else None
        valid_until = datetime.strptime(request.form.get('valid_until'), '%Y-%m-%d')
        
        coupon = Coupon(
            code=code,
            discount_type=discount_type,
            discount_value=discount_value,
            min_order_value=min_order_value,
            max_discount=max_discount,
            valid_until=valid_until
        )
        
        db.session.add(coupon)
        db.session.commit()
        
        flash('Coupon created successfully!', 'success')
        return redirect(url_for('admin_coupons'))
    
    coupons = Coupon.query.all()
    
    return render_template('admin/coupons.html', coupons=coupons)

# ==================== API ROUTES ====================

@app.route('/api/search')
def api_search():
    """Live search API"""
    query = request.args.get('q', '')
    products = Product.query.filter(
        Product.name.ilike(f'%{query}%'),
        Product.stock > 0
    ).limit(10).all()
    
    results = []
    for product in products:
        results.append({
            'id': product.id,
            'name': product.name,
            'price': product.final_price,
            'image': product.image_url,
            'url': url_for('product_detail', product_id=product.id)
        })
    
    return jsonify(results)

@app.route('/api/apply_coupon', methods=['POST'])
def api_apply_coupon():
    """Apply coupon code"""
    code = request.json.get('code')
    subtotal = float(request.json.get('subtotal', 0))
    
    coupon = Coupon.query.filter_by(code=code, is_active=True).first()
    
    if not coupon:
        return jsonify({'valid': False, 'message': 'Invalid coupon code'})
    
    if coupon.valid_until < datetime.utcnow():
        return jsonify({'valid': False, 'message': 'Coupon has expired'})
    
    if subtotal < coupon.min_order_value:
        return jsonify({'valid': False, 'message': f'Minimum order value ₹{coupon.min_order_value} required'})
    
    if coupon.used_count >= coupon.usage_limit:
        return jsonify({'valid': False, 'message': 'Coupon usage limit reached'})
    
    # Calculate discount
    if coupon.discount_type == 'percentage':
        discount = subtotal * (coupon.discount_value / 100)
    else:
        discount = coupon.discount_value
    
    discount = min(discount, coupon.max_discount) if coupon.max_discount else discount
    
    return jsonify({
        'valid': True,
        'discount': discount,
        'message': f'Coupon applied! You saved ₹{discount:.2f}'
    })

# ==================== INITIALIZATION ====================

def init_db():
    """Initialize database with sample data"""
    with app.app_context():
        db.create_all()
        
        # Check if data already exists
        if User.query.filter_by(username='admin').first():
            print("Database already initialized!")
            return
        
        # Create admin user
        admin = User(
            username='admin',
            email='admin@freshcart.com',
            password=generate_password_hash('admin123'),
            is_admin=True
        )
        db.session.add(admin)
        
        # Create categories
        categories_data = [
            {'name': 'Fruits', 'description': 'Fresh and juicy fruits', 'image_url': 'https://images.unsplash.com/photo-1610832958506-aa56368176cf?w=400'},
            {'name': 'Vegetables', 'description': 'Fresh garden vegetables', 'image_url': 'https://images.unsplash.com/photo-1540420773420-3366772f4999?w=400'},
            {'name': 'Dairy', 'description': 'Fresh dairy products', 'image_url': 'https://images.unsplash.com/photo-1550583724-b2692b85b150?w=400'},
            {'name': 'Snacks', 'description': 'Tasty snacks and biscuits', 'image_url': 'https://images.unsplash.com/photo-1566478989037-eec170784d0b?w=400'},
            {'name': 'Beverages', 'description': 'Refreshing drinks and juices', 'image_url': 'https://images.unsplash.com/photo-1544145945-f90425340c7e?w=400'},
            {'name': 'Household', 'description': 'Essential household items', 'image_url': 'https://images.unsplash.com/photo-1581578731117-104f2a41232c?w=400'}
        ]
        
        for cat_data in categories_data:
            category = Category(**cat_data)
            db.session.add(category)
        
        db.session.flush()
        
        # Create products
        products_data = [
            # Fruits
            {'name': 'Apple', 'description': 'Fresh red apples, 1kg pack', 'price': 180, 'category_id': 1, 'stock': 50, 'image_url': 'https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?w=400', 'unit': '1 kg'},
            {'name': 'Banana', 'description': 'Ripe bananas, 1 dozen', 'price': 60, 'category_id': 1, 'stock': 100, 'image_url': 'https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?w=400', 'unit': '1 dozen'},
            {'name': 'Orange', 'description': 'Juicy oranges, 1kg', 'price': 120, 'category_id': 1, 'stock': 60, 'image_url': 'https://images.unsplash.com/photo-1547514701-42782101795e?w=400', 'unit': '1 kg'},
            {'name': 'Mango', 'description': 'Sweet Alphonso mangoes, 1kg', 'price': 250, 'category_id': 1, 'stock': 40, 'image_url': 'https://images.unsplash.com/photo-1553279768-865429fa0078?w=400', 'unit': '1 kg'},
            {'name': 'Watermelon', 'description': 'Fresh watermelon, 1 piece', 'price': 80, 'category_id': 1, 'stock': 30, 'image_url': 'https://images.unsplash.com/photo-1589954193799-8a9c9c9c8c8c?w=400', 'unit': '1 piece'},
            
            # Vegetables
            {'name': 'Tomato', 'description': 'Fresh red tomatoes, 1kg', 'price': 40, 'category_id': 2, 'stock': 80, 'image_url': 'https://images.unsplash.com/photo-1546470427-227c7369a9b9?w=400', 'unit': '1 kg'},
            {'name': 'Potato', 'description': 'Fresh potatoes, 1kg', 'price': 35, 'category_id': 2, 'stock': 100, 'image_url': 'https://images.unsplash.com/photo-1518977676601-b53f82ber69?w=400', 'unit': '1 kg'},
            {'name': 'Onion', 'description': 'Fresh onions, 1kg', 'price': 45, 'category_id': 2, 'stock': 90, 'image_url': 'https://images.unsplash.com/photo-1618512496248-a07fe83aa8cb?w=400', 'unit': '1 kg'},
            {'name': 'Carrot', 'description': 'Fresh carrots, 500g', 'price': 30, 'category_id': 2, 'stock': 70, 'image_url': 'https://images.unsplash.com/photo-1598170845058-32b9d6a5da37?w=400', 'unit': '500 g'},
            {'name': 'Spinach', 'description': 'Fresh spinach leaves, 1 bunch', 'price': 25, 'category_id': 2, 'stock': 50, 'image_url': 'https://images.unsplash.com/photo-1576045057995-568f588f82fb?w=400', 'unit': '1 bunch'},
            
            # Dairy
            {'name': 'Amul Milk', 'description': 'Fresh full cream milk, 1L', 'price': 60, 'category_id': 3, 'stock': 100, 'image_url': 'https://images.unsplash.com/photo-1563636619-e9143da7973b?w=400', 'unit': '1 L'},
            {'name': 'Butter', 'description': 'Amul butter, 500g', 'price': 280, 'category_id': 3, 'stock': 40, 'image_url': 'https://images.unsplash.com/photo-1586788680434-30d324b2d46f?w=400', 'unit': '500 g'},
            {'name': 'Cheese', 'description': 'Amul cheese cubes, 200g', 'price': 220, 'category_id': 3, 'stock': 50, 'image_url': 'https://images.unsplash.com/photo-1552767059-ce182ead6c1b?w=400', 'unit': '200 g'},
            {'name': 'Paneer', 'description': 'Fresh paneer, 250g', 'price': 120, 'category_id': 3, 'stock': 60, 'image_url': 'https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=400', 'unit': '250 g'},
            {'name': 'Curd', 'description': 'Fresh curd, 500g', 'price': 45, 'category_id': 3, 'stock': 80, 'image_url': 'https://images.unsplash.com/photo-1488477181946-6428a0291777?w=400', 'unit': '500 g'},
            
            # Snacks
            {'name': 'Lays Chips', 'description': 'Classic Salted, 50g', 'price': 20, 'category_id': 4, 'stock': 100, 'image_url': 'https://images.unsplash.com/photo-1566478989037-eec170784d0b?w=400', 'unit': '50 g'},
            {'name': 'Kurkure Masala', 'description': 'Masala Munch, 60g', 'price': 25, 'category_id': 4, 'stock': 90, 'image_url': 'https://images.unsplash.com/photo-1606312619070-d48b4c652a52?w=400', 'unit': '60 g'},
            {'name': 'Oreo Biscuits', 'description': 'Original Oreo, 120g', 'price': 50, 'category_id': 4, 'stock': 80, 'image_url': 'https://images.unsplash.com/photo-1498557850523-fd3d118b962e?w=400', 'unit': '120 g'},
            {'name': 'Good Day Biscuits', 'description': 'Cashew & Butter, 80g', 'price': 30, 'category_id': 4, 'stock': 100, 'image_url': 'https://images.unsplash.com/photo-1560624052-449f5ddf0c31?w=400', 'unit': '80 g'},
            {'name': 'Haldiram Bhujia', 'description': 'Aloo Bhujia, 200g', 'price': 85, 'category_id': 4, 'stock': 60, 'image_url': 'https://images.unsplash.com/photo-1626132647523-66f5bf380b92?w=400', 'unit': '200 g'},
            
            # Beverages
            {'name': 'Coca Cola', 'description': 'Original taste, 1L', 'price': 50, 'category_id': 5, 'stock': 100, 'image_url': 'https://images.unsplash.com/photo-1622483767028-3f66f32aef97?w=400', 'unit': '1 L'},
            {'name': 'Pepsi', 'description': 'Refreshing cola, 1L', 'price': 50, 'category_id': 5, 'stock': 100, 'image_url': 'https://images.unsplash.com/photo-1554866585-cd94860890b7?w=400', 'unit': '1 L'},
            {'name': 'Tropicana Orange', 'description': '100% orange juice, 1L', 'price': 120, 'category_id': 5, 'stock': 50, 'image_url': 'https://images.unsplash.com/photo-1621506289937-a8e4df240d0b?w=400', 'unit': '1 L'},
            {'name': 'Real Mango Juice', 'description': 'Mango juice, 1L', 'price': 110, 'category_id': 5, 'stock': 50, 'image_url': 'https://images.unsplash.com/photo-1623065422902-30a2d299bbe4?w=400', 'unit': '1 L'},
            {'name': 'Red Bull', 'description': 'Energy drink, 250ml', 'price': 120, 'category_id': 5, 'stock': 60, 'image_url': 'https://images.unsplash.com/photo-1558431382-27e303142255?w=400', 'unit': '250 ml'},
            
            # Household
            {'name': 'Surf Excel', 'description': 'Detergent powder, 1kg', 'price': 180, 'category_id': 6, 'stock': 70, 'image_url': 'https://images.unsplash.com/photo-1583947215259-38e31be8751f?w=400', 'unit': '1 kg'},
            {'name': 'Vim Dishwash', 'description': 'Dishwash liquid, 750ml', 'price': 135, 'category_id': 6, 'stock': 80, 'image_url': 'https://images.unsplash.com/photo-1584568694244-14fbdf83bd30?w=400', 'unit': '750 ml'},
            {'name': 'Colgate Toothpaste', 'description': 'Herbal, 200g', 'price': 95, 'category_id': 6, 'stock': 90, 'image_url': 'https://images.unsplash.com/photo-1559590648-286bd8bbe609?w=400', 'unit': '200 g'},
            {'name': 'Dove Soap', 'description': 'Beauty bathing bar, pack of 3', 'price': 210, 'category_id': 6, 'stock': 60, 'image_url': 'https://images.unsplash.com/photo-1608571423902-eed4a5ad8108?w=400', 'unit': '3 pcs'},
            {'name': 'Hand Sanitizer', 'description': 'Alcohol-based, 500ml', 'price': 150, 'category_id': 6, 'stock': 50, 'image_url': 'https://images.unsplash.com/photo-1584483766114-2cea6facdf57?w=400', 'unit': '500 ml'}
        ]
        
        for prod_data in products_data:
            product = Product(**prod_data)
            db.session.add(product)
        
        # Create sample coupons
        coupons_data = [
            {'code': 'FRESH10', 'discount_type': 'percentage', 'discount_value': 10, 'min_order_value': 500, 'max_discount': 100, 'valid_until': datetime.utcnow() + timedelta(days=30)},
            {'code': 'SAVE50', 'discount_type': 'fixed', 'discount_value': 50, 'min_order_value': 300, 'valid_until': datetime.utcnow() + timedelta(days=15)},
            {'code': 'WELCOME20', 'discount_type': 'percentage', 'discount_value': 20, 'min_order_value': 200, 'max_discount': 150, 'valid_until': datetime.utcnow() + timedelta(days=7)}
        ]
        
        for coupon_data in coupons_data:
            coupon = Coupon(**coupon_data)
            db.session.add(coupon)
        
        db.session.commit()
        print("Database initialized successfully!")

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5001)