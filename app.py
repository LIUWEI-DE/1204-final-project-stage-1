from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

import os

app = Flask(__name__)

# 設定 SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///shop.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 圖片上傳設定
app.config['UPLOAD_FOLDER'] = 'static/uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)

# 商品 Database Model
class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(255), nullable=False)
    store = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    category = db.Column(db.String(100), nullable=False)
    image = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now)


class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, nullable=False)
    location = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)

with app.app_context():
    db.create_all()



# ---------------------------------------
# 首頁：商品列表 + 搜尋
# ---------------------------------------
@app.route("/")
def index():
    keyword = request.args.get("search", "")
    if keyword:
        products = Product.query.filter(
            Product.content.contains(keyword)
        ).all()
    else:
        products = Product.query.all()

    return render_template("index.html", products=products, keyword=keyword)


# ---------------------------------------
# 上傳商品（含圖片 + 分類）
# ---------------------------------------
@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "POST":
        content = request.form['content']
        store = request.form['store']
        price = request.form['price']
        category = request.form['category']

        file = request.files["image"]
        filename = None

        if file:
            filename = file.filename
            path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(path)

        new_item = Product(
            content=content,
            store=store,
            price=price,
            category=category,
            image=filename
        )
        db.session.add(new_item)
        db.session.commit()

        return redirect(url_for("index"))

    return render_template("upload.html")


# ---------------------------------------
# 商品詳細頁
# ---------------------------------------
@app.route("/detail/<int:pid>")
def detail(pid):
    product = Product.query.get_or_404(pid)
    return render_template("detail.html", product=product)


# ---------------------------------------
# 購買介面
# ---------------------------------------
@app.route("/buy/<int:pid>", methods=["GET", "POST"])
def buy(pid):
    product = Product.query.get_or_404(pid)

    if request.method == "POST":
        location = request.form['location']
        phone = request.form['phone']
        email = request.form['email']

        order = Order(
            product_id=pid,
            location=location,
            phone=phone,
            email=email
        )
        db.session.add(order)
        db.session.commit()

        return f"已完成購買！商品 ID: {pid}"

    return render_template("buy.html", product=product)


if __name__ == "__main__":
    app.run(debug=True)
