from flask import Flask, render_template, request, redirect, url_for, session
import os
import random
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "cake_secret_key"

# ===================== UPLOAD =====================
UPLOAD_FOLDER = 'static/images'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ===================== CAKES =====================
cakes = [
    {"id": 1, "name": "Chocolate Cake", "image": "cake1.jpg", "price": 500},
    {"id": 2, "name": "Bento Cake", "image": "cake2.jpg", "price": 300},
    {"id": 3, "name": "Custom Chocolate Cake", "image": "cake3.jpg", "price": 700},
    {"id": 4, "name": "Dutch Cake", "image": "cake4.jpg", "price": 600},
    {"id": 5, "name": "Fondant Cake", "image": "cake5.jpg", "price": 1200},
    {"id": 6, "name": "Tier Cake", "image": "cake6.jpg", "price": 1500},
    {"id": 7, "name": "Truffle Cake", "image": "cake7.jpg", "price": 800},
    {"id": 8, "name": "Barbie Cake", "image": "cake8.jpg", "price": 1300},
    {"id": 9, "name": "Black Forest Cake", "image": "cake9.jpg", "price": 550},
    {"id": 10, "name": "White Forest Cake", "image": "cake10.jpg", "price": 600},
    {"id": 11, "name": "Pineapple Cake", "image": "cake11.jpg", "price": 500},
    {"id": 12, "name": "Strawberry Cake", "image": "cake12.jpg", "price": 550},
    {"id": 13, "name": "Red Velvet Cake", "image": "cake13.jpg", "price": 900},
    {"id": 14, "name": "Butterscotch Cake", "image": "cake14.jpg", "price": 650},
    {"id": 15, "name": "KitKat Cake", "image": "cake15.jpg", "price": 850},
    {"id": 16, "name": "Oreo Cake", "image": "cake16.jpg", "price": 750},
    {"id": 17, "name": "Rainbow Cake", "image": "cake17.jpg", "price": 1200},
    {"id": 18, "name": "Photo Cake", "image": "cake18.jpg", "price": 1000},
    {"id": 19, "name": "Anniversary Cake", "image": "cake19.jpg", "price": 1100},
    {"id": 20, "name": "Kids Theme Cake", "image": "cake20.jpg", "price": 1400},
]

# ===================== CART + REVIEWS + WISHLIST =====================
cart = []
wishlist = []
reviews = {c["id"]: [] for c in cakes}

# ===================== HOME =====================
@app.route('/')
def home():
    return render_template(
        'index.html',
        cakes=cakes,
        cart=cart,
        wishlist=wishlist,
        reviews=reviews
    )

# ===================== CART =====================
@app.route('/cart')
def view_cart():
    total = sum(i['price'] for i in cart)
    return render_template('cart.html', cart=cart, total=total)

@app.route('/add_to_cart/<int:id>')
def add_to_cart(id):
    cake = next((c for c in cakes if c["id"] == id), None)
    if cake:
        cart.append(cake.copy())
    return redirect(url_for('home'))

@app.route('/remove_from_cart/<int:index>')
def remove_from_cart(index):
    if 0 <= index < len(cart):
        cart.pop(index)
    return redirect(url_for('view_cart'))

@app.route('/clear_cart')
def clear_cart():
    cart.clear()
    session.clear()
    return redirect(url_for('view_cart'))

# ===================== PAYMENT (SIMPLIFIED) =====================
@app.route('/payment')
def payment():
    if not cart:
        return redirect(url_for('view_cart'))

    total = sum(i['price'] for i in cart)

    session["payment_started"] = True
    session["cart_total"] = total
    session["payment_done"] = False

    return render_template('payment.html', total=total)

@app.route('/make_payment', methods=['POST'])
def make_payment():
    if not session.get("payment_started"):
        return "<script>alert('⚠️ Go to Payment Page first');window.location='/payment';</script>"

    session["payment_done"] = True
    return redirect(url_for('confirm_payment'))

@app.route('/confirm_payment')
def confirm_payment():
    if not session.get("payment_done"):
        return "<script>alert('❌ Payment Not Done');window.location='/payment';</script>"

    if not cart:
        return redirect(url_for('view_cart'))

    total = session.get("cart_total", 0)

    cart.clear()
    session.clear()

    order_id = random.randint(10000, 99999)

    return render_template("success.html", order_id=order_id, total=total)

# ===================== WISHLIST =====================
@app.route('/wishlist')
def view_wishlist():
    return render_template('wishlist.html', wishlist=wishlist)

@app.route('/add_to_wishlist/<int:id>')
def add_to_wishlist(id):
    cake = next((c for c in cakes if c["id"] == id), None)
    if cake and cake not in wishlist:
        wishlist.append(cake.copy())
    return redirect(url_for('home'))

@app.route('/remove_from_wishlist/<int:id>')
def remove_from_wishlist(id):
    global wishlist
    wishlist = [item for item in wishlist if item["id"] != id]
    return redirect(url_for('view_wishlist'))

# ===================== REVIEWS =====================
@app.route('/review/<int:cake_id>')
def review_page(cake_id):
    return render_template('review.html', cake_id=cake_id)

@app.route('/add_review/<int:cake_id>', methods=['POST'])
def add_review(cake_id):
    if cake_id in reviews:
        reviews[cake_id].append({
            "name": request.form.get("name", "User"),
            "comment": request.form.get("comment", ""),
            "rating": int(request.form.get("rating", 5))
        })
    return redirect(url_for('home'))

# ===================== ADMIN =====================
@app.route('/admin', methods=['GET', 'POST'])
def admin():
    global cakes

    if request.method == 'POST':
        name = request.form['name']
        price = int(request.form['price'])
        image = request.files.get('image')

        filename = "default.jpg"

        if image and image.filename:
            filename = secure_filename(image.filename)
            image.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        new_id = max([c["id"] for c in cakes]) + 1

        cakes.append({
            "id": new_id,
            "name": name,
            "price": price,
            "image": filename
        })

        reviews[new_id] = []

    return render_template('admin.html', cakes=cakes)

# ===================== RUN =====================
if __name__ == '__main__':
    app.run(debug=True, port=5000)