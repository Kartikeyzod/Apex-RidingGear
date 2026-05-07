import os
from flask import Flask, jsonify, request, send_from_directory, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Product, Order, OrderItem

app = Flask(__name__)
app.config['SECRET_KEY'] = 'apex_secret_key_999'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///apex_gear.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- Routes ---

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/login-page')
def login_page():
    return send_from_directory('.', 'login.html')

@app.route('/register-page')
def register_page():
    return send_from_directory('.', 'register.html')

@app.route('/api/products')
def get_products():
    products = Product.query.all()
    return jsonify([{
        "id": p.id,
        "name": p.name,
        "price": p.price,
        "description": p.description,
        "image": p.image_url,
        "category": p.category
    } for p in products])

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    if User.query.filter_by(username=data['username']).first():
        return jsonify({"status": "error", "message": "Username already exists"}), 400
    
    hashed_pw = generate_password_hash(data['password'], method='pbkdf2:sha256')
    new_user = User(username=data['username'], email=data['email'], password=hashed_pw)
    db.session.add(new_user)
    db.session.commit()
    return jsonify({"status": "success", "message": "Registered successfully!"})

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(username=data['username']).first()
    if user and check_password_hash(user.password, data['password']):
        login_user(user)
        return jsonify({"status": "success", "user": {"username": user.username, "is_admin": user.is_admin}})
    return jsonify({"status": "error", "message": "Invalid credentials"}), 401

@app.route('/api/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/api/user-status')
def user_status():
    if current_user.is_authenticated:
        return jsonify({
            "logged_in": True, 
            "username": current_user.username,
            "is_admin": current_user.is_admin
        })
    return jsonify({"logged_in": False})

@app.route('/api/place-order', methods=['POST'])
@login_required
def place_order():
    data = request.json
    new_order = Order(
        user_id=current_user.id,
        total_amount=float(data['total']),
        has_insurance=data.get('insurance', False)
    )
    db.session.add(new_order)
    db.session.flush()
    
    for item in data['cart']:
        order_item = OrderItem(
            order_id=new_order.id,
            product_id=item['id'],
            quantity=1,
            price=item['price']
        )
        db.session.add(order_item)
    
    db.session.commit()
    return jsonify({"status": "success", "order_id": new_order.id})

@app.route('/api/my-orders')
@login_required
def my_orders():
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    output = []
    for o in orders:
        items = [{"name": Product.query.get(i.product_id).name, "price": i.price} for i in o.items]
        output.append({
            "id": o.id,
            "total": o.total_amount,
            "date": o.created_at.strftime('%Y-%m-%d %H:%M'),
            "items": items,
            "status": o.status
        })
    return jsonify(output)

@app.route('/product/<int:id>')
def product_detail(id):
    return send_from_directory('.', 'product.html')

@app.route('/checkout')
@login_required
def checkout():
    return send_from_directory('.', 'checkout.html')

@app.route('/profile')
@login_required
def profile():
    return send_from_directory('.', 'profile.html')

# --- Initialization ---

def seed_db():
    with app.app_context():
        db.create_all()
        if not Product.query.first():
            products = [
                Product(name="Apex Velocity Jacket", price=14950.0, category="Jackets", image_url="/static/images/products/apex-velocity-jacket.jpg", description="High-performance touring jacket."),
                Product(name="Apex Expedition Pants", price=9450.0, category="Pants", image_url="/static/images/products/apex-Expedition-Pants.jpg", description="All-weather adventure pants."),
                Product(name="Apex Touring Boots", price=7250.0, category="Footwear", image_url="/static/images/products/apex-apex-Touring-boots.jpg", description="Durable riding boots."),
                Product(name="Apex Aero Gloves", price=3250.0, category="Gloves", image_url="/static/images/products/apex-aero-Gloves.jpg", description="Breathable riding gloves."),
                Product(name="Apex Guardian Helmet", price=8500.0, category="Helmets", image_url="/static/images/products/apex-Guardian-Helmet.jpg", description="Full-face protection."),
                Product(name="Apex Voyager Tank Bag", price=4250.0, category="Luggage", image_url="/static/images/products/apex-Voyager-Tank-bag.jpg", description="Modular tank bag."),
                Product(name="Apex Trailmaster Backpack", price=5500.0, category="Luggage", image_url="/static/images/products/apex-Trailmaster-backpack.jpg", description="All-terrain backpack."),
                Product(name="Apex Ascent Base Layer Top", price=1800.0, category="Base Layers", image_url="/static/images/products/apex-ascent-base-Layer-Top.jpg", description="Moisture-wicking base layer."),
                Product(name="Apex Ridge Riding Jeans", price=4800.0, category="Pants", image_url="/static/images/products/apex-Ridge-Riding-Jeans.jpg", description="Protective riding jeans."),
                Product(name="Apex Summit Jacket", price=12500.0, category="Jackets", image_url="/static/images/products/apex-Summit-Jacket.jpg", description="Versatile all-season jacket."),
                Product(name="Apex Dune Adventure Pants", price=8800.0, category="Pants", image_url="/static/images/products/apex-Dune-adventure-Pants.jpg", description="Designed for the desert."),
                Product(name="Apex Raptor Racing Gloves", price=4500.0, category="Gloves", image_url="/static/images/products/apex-Raptor-Racing-Gloves.jpg", description="Racing-grade protection."),
                Product(name="Apex Sentinel Modular Helmet", price=10500.0, category="Helmets", image_url="/static/images/products/apex-Sentinel-Modular-Helmet.jpg", description="Versatile modular helmet."),
                Product(name="Apex Cargo Saddlebags", price=6200.0, category="Luggage", image_url="/static/images/products/apex-Cargo-Saddlebags.jpg", description="Expandable saddlebags."),
                Product(name="Apex Tech Commuter Jacket", price=7500.0, category="Jackets", image_url="/static/images/products/apex-Tech-Commuter-Jacket.jpg", description="Urban style, riding safety."),
                Product(name="Apex Pro Knee Guards", price=2500.0, category="Protection", image_url="/static/images/products/apex-Pro-Knee-Guards.jpg", description="Ergonomic knee protection."),
                Product(name="Apex H2O Waterproof Overtrousers", price=3500.0, category="Pants", image_url="/static/images/products/apex-H2O-Waterproof-Overtrousers.jpg", description="Rain-ready protection."),
                Product(name="Apex Urban Rider Boots", price=6500.0, category="Footwear", image_url="/static/images/products/apex-Urban-Rider-boots.jpg", description="Daily commute ready."),
                Product(name="Apex Navigator Hydration Pack", price=3800.0, category="Luggage", image_url="/static/images/products/apex-Navigator-Hydration-Pack.jpg", description="Stay hydrated on the go."),
                Product(name="Apex Enduro Cross Helmet", price=9500.0, category="Helmets", image_url="/static/images/products/apex-Enduro-Cross-Helmet.jpg", description="Off-road endurance helmet."),
                Product(name="Apex Performance Balaclava", price=900.0, category="Protection", image_url="/static/images/products/apex-Performance-balaclava.jpg", description="Comfort in all seasons."),
                Product(name="Apex All-Season Touring Gloves", price=3900.0, category="Gloves", image_url="/static/images/products/apex-all-Season-Touring-Gloves.jpg", description="The go-to touring glove."),
                Product(name="Apex City Commuter Jacket", price=6900.0, category="Jackets", image_url="/static/images/products/apex-City-Commuter-Jacket.jpg", description="Reflective and safe."),
                Product(name="Apex Explorer Adventure Helmet", price=11000.0, category="Helmets", image_url="/static/images/products/apex-Explorer-adventure-Helmet.jpg", description="Built for true explorers."),
                Product(name="Apex Marathon Riding Pants", price=7200.0, category="Pants", image_url="/static/images/products/apex-Marathon-Riding-Pants.jpg", description="High-mileage comfort.")
            ]
            db.session.bulk_save_objects(products)
            db.session.commit()
            print("Apex Gear Database seeded with 25 products!")

if __name__ == '__main__':
    seed_db()
    app.run(debug=True, port=5000)
