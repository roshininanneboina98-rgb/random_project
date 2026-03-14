# app.py
from flask import Flask, render_template, jsonify, request, session
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, UserMixin, login_user, current_user
import stripe
import os
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://username:password@localhost/seed_shop'
app.config['STRIPE_PUBLIC_KEY'] = 'your-stripe-public-key'
app.config['STRIPE_SECRET_KEY'] = 'your-stripe-secret-key'

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
stripe.api_key = app.config['STRIPE_SECRET_KEY']

# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Float, nullable=False)
    germination_rate = db.Column(db.String(50))
    planting_season = db.Column(db.String(100))
    care_instructions = db.Column(db.Text)
    image_url = db.Column(db.String(200))
    stock_quantity = db.Column(db.Integer, default=0)
    rating = db.Column(db.Float, default=0.0)

class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(50), default='pending')
    payment_method = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)

# Routes
@app.route('/')
def home():
    featured_products = Product.query.limit(4).all()
    return render_template('home.html', products=featured_products)

@app.route('/products')
def products():
    category = request.args.get('category')
    season = request.args.get('season')
    min_price = request.args.get('min_price', 0)
    max_price = request.args.get('max_price', 100)
    
    query = Product.query
    
    if category:
        query = query.filter_by(category=category)
    
    products = query.filter(Product.price.between(min_price, max_price)).all()
    return render_template('products.html', products=products)

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    reviews = Review.query.filter_by(product_id=product_id).all()
    return render_template('product_detail.html', product=product, reviews=reviews)

@app.route('/add-to-cart', methods=['POST'])
def add_to_cart():
    product_id = request.json.get('product_id')
    quantity = request.json.get('quantity', 1)
    
    if 'cart' not in session:
        session['cart'] = {}
    
    cart = session['cart']
    if product_id in cart:
        cart[product_id] += quantity
    else:
        cart[product_id] = quantity
    
    session['cart'] = cart
    return jsonify({'success': True, 'cart_count': len(cart)})

@app.route('/checkout', methods=['POST'])
def checkout():
    try:
        # Create Stripe payment intent
        amount = calculate_order_amount(session['cart'])
        intent = stripe.PaymentIntent.create(
            amount=int(amount * 100),  # Convert to cents
            currency='usd',
            metadata={'integration_check': 'accept_a_payment'}
        )
        
        # Create order in database
        order = Order(
            user_id=current_user.id if current_user.is_authenticated else None,
            total_amount=amount,
            status='processing'
        )
        db.session.add(order)
        db.session.commit()
        
        return jsonify({
            'clientSecret': intent.client_secret,
            'order_id': order.id
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 403

@app.route('/api/reviews/<int:product_id>', methods=['POST'])
def add_review(product_id):
    if not current_user.is_authenticated:
        return jsonify({'error': 'Please login to review'}), 401
    
    data = request.json
    review = Review(
        user_id=current_user.id,
        product_id=product_id,
        rating=data['rating'],
        comment=data['comment']
    )
    db.session.add(review)
    
    # Update product rating
    product = Product.query.get(product_id)
    reviews = Review.query.filter_by(product_id=product_id).all()
    avg_rating = sum(r.rating for r in reviews) / len(reviews)
    product.rating = avg_rating
    
    db.session.commit()
    return jsonify({'success': True})

@app.route('/subscribe-newsletter', methods=['POST'])
def subscribe_newsletter():
    email = request.json.get('email')
    # Add to newsletter subscribers list
    # You can integrate with Mailchimp or similar service
    return jsonify({'success': True})

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)