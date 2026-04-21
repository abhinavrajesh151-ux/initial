from . import db
from os import getenv
from flask_login import UserMixin
from datetime import datetime


class User(UserMixin):
    role = ""
    passwd = ""

    def __init__(self, role):
        self.role = role
        if self.role == "Cashier":
            print(getenv("cPasswd"))
            self.passwd = getenv("cPasswd").strip()
        elif self.role == "Manager":
            self.passwd = getenv("mPasswd").strip()

    def get_id(self):
        # Flask-Login needs a unique ID stri
        return self.role


class Product(db.Model):
    __tablename__ = "products"

    product_id = db.Column(db.Integer, primary_key=True)
    product_name = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(100))
    price = db.Column(db.Numeric(10, 2), nullable=False)
    current_stock = db.Column(db.Integer, nullable=False)

    # Relationships with cascade delete
    sales = db.relationship(
        "Sale", backref="product", lazy=True, cascade="all, delete-orphan"
    )
    inventory_records = db.relationship(
        "Inventory", backref="product", lazy=True, cascade="all, delete-orphan"
    )


class Sale(db.Model):
    __tablename__ = "sales"

    sale_id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(
        db.Integer, db.ForeignKey("products.product_id"), nullable=False
    )
    date_time = db.Column(db.DateTime(timezone=True), default=datetime.now)
    stock_purchased = db.Column(db.Integer, nullable=False)


class Inventory(db.Model):
    __tablename__ = "inventory"

    product_id = db.Column(
        db.Integer, db.ForeignKey("products.product_id"), primary_key=True
    )
    date = db.Column(db.Date, primary_key=True)

    opening_stock = db.Column(db.Integer, nullable=False)
    stock_left = db.Column(db.Integer, nullable=False)


class Bill(db.Model):
    __table__name = "bills"
    bill_id = db.Column(db.Integer, primary_key=True)
    bill_date = db.Column(db.DateTime(timezone=True), default=datetime.now)
    total_amount = db.Column(db.Float, nullable=False)
