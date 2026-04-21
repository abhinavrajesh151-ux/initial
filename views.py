from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
import plotly
import plotly.graph_objs as go
import plotly.io as pio
import pandas as pd
import numpy as np
import json

from sklearn.linear_model import LinearRegression

from . import db
from .models import Product, Sale, Inventory, Bill
from datetime import date
from .script import role_required

pio.templates.default = "xgridoff"

views = Blueprint("views", __name__)



@views.route("/restock", methods=["GET", "POST"])
@login_required
@role_required("Manager")
def restock():

    if request.method == "POST":
        product_id = request.form.get("product_id")
        quantity = int(request.form.get("quantity"))
        mode = request.form.get("mode")  # "add" or "set"

        product = Product.query.get(product_id)

        if not product:
            flash("Product not found!", "danger")
            return redirect(url_for("views.restock"))

        today = date.today()

        # -------------------------------
        # CALCULATE NEW STOCK
        # -------------------------------
        if mode == "add":
            new_stock = product.current_stock + quantity
        else:  # "set"
            new_stock = quantity

        # -------------------------------
        # UPDATE PRODUCT STOCK
        # -------------------------------
        product.current_stock = new_stock

        # -------------------------------
        # UPDATE INVENTORY
        # -------------------------------
        inv = Inventory.query.filter_by(
            product_id=product.product_id,
            date=today
        ).first()

        if inv:
            inv.stock_left = new_stock
            inv.opening_stock = new_stock
        else:
            inv = Inventory(
                product_id=product.product_id,
                date=today,
                opening_stock=new_stock,
                stock_left=new_stock
            )
            db.session.add(inv)

        db.session.commit()

        flash("Stock updated successfully!", "success")
        return redirect(url_for("views.restock"))

    # -------------------------------
    # GET REQUEST
    # -------------------------------
    products = Product.query.order_by(Product.product_name).all()

    return render_template(
        "restock.html",
        products=products,
        r_active=True,
        role=current_user.role
    )


# -------------------------------
# DASHBOARD
# -------------------------------
@views.route("/")
@login_required
@role_required("Manager")
def dashboard():

    # LOAD DATA
    sales_df = pd.read_sql("SELECT * FROM sales", db.engine)
    products_df = pd.read_sql("SELECT * FROM products", db.engine)
    inventory_df = pd.read_sql("SELECT * FROM inventory", db.engine)

    df = sales_df.merge(products_df, on="product_id")

    if not df.empty:
        df["date"] = pd.to_datetime(
            df["date_time"], format="mixed", errors="coerce"
        ).dt.date

    # DAILY SALES
    daily_sales = (
        df.groupby("date")["stock_purchased"].sum().sort_index()
        if not df.empty
        else pd.Series()
    )

    # -------------------------------
    # LINEAR REGRESSION (Prediction)
    # -------------------------------
    if len(daily_sales) > 2:
        X = np.array([d.toordinal() for d in daily_sales.index]).reshape(-1, 1)
        y = daily_sales.values

        model = LinearRegression()
        model.fit(X, y)

        future_dates = [
            daily_sales.index[-1] + pd.Timedelta(days=i) for i in range(1, 8)
        ]
        X_future = np.array([d.toordinal() for d in future_dates]).reshape(-1, 1)
        y_pred = model.predict(X_future)
    else:
        future_dates, y_pred = [], []

    # -------------------------------
    # STOCK DATA (CORRECTED)
    # -------------------------------
    daily_stock = (
        inventory_df.groupby("date")["stock_left"].sum().sort_index()
        if not inventory_df.empty
        else pd.Series()
    )

    # -------------------------------
    # GRAPH: SALES VS STOCK
    # -------------------------------
    sales_stock_fig = go.Figure()

    sales_stock_fig.add_trace(
        go.Bar(x=daily_stock.index.astype(str), y=daily_stock.values, name="Stock Left")
    )

    if not daily_sales.empty:
        sales_stock_fig.add_trace(
            go.Scatter(
                x=daily_sales.index.astype(str),
                y=daily_sales.values,
                name="Actual Sales",
                mode="lines+markers",
            )
        )

    if len(future_dates) > 0:
        sales_stock_fig.add_trace(
            go.Scatter(
                x=[d.strftime("%Y-%m-%d") for d in future_dates],
                y=y_pred,
                name="Predicted Sales",
                mode="lines+markers",
                line=dict(color="red", dash="dash"),
            )
        )

    sales_stock_fig.update_layout(title="Sales vs Stock (with Prediction)")

    # -------------------------------
    # CATEGORY SALES
    # -------------------------------
    if not df.empty:
        cat_sales = (
            df.groupby(["date", "category"])["stock_purchased"]
            .sum()
            .unstack()
            .fillna(0)
        )
    else:
        cat_sales = pd.DataFrame()

    cat_sales_fig = go.Figure()
    for category in cat_sales.columns:
        cat_sales_fig.add_trace(
            go.Bar(x=cat_sales.index.astype(str), y=cat_sales[category], name=category)
        )

    cat_sales_fig.update_layout(barmode="stack", title="Category Sales")

    # -------------------------------
    # TOP PRODUCTS
    # -------------------------------
    top_products = (
        df.groupby("product_name")["stock_purchased"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        if not df.empty
        else pd.Series()
    )

    products_fig = go.Figure(
        data=[go.Pie(labels=top_products.index, values=top_products.values)]
    )
    products_fig.update_layout(title="Top Selling Products")

    # -------------------------------
    # TOP CATEGORIES
    # -------------------------------
    top_categories = (
        df.groupby("category")["stock_purchased"].sum() if not df.empty else pd.Series()
    )

    categories_fig = go.Figure(
        data=[go.Pie(labels=top_categories.index, values=top_categories.values)]
    )
    categories_fig.update_layout(title="Top Selling Categories")

    # -------------------------------
    # REVENUE
    # -------------------------------
    if not df.empty:
        df["revenue"] = df["stock_purchased"] * df["price"]
        revenue = df.groupby("product_name")["revenue"].sum()
    else:
        revenue = pd.Series()

    revenue_fig = go.Figure(data=[go.Bar(x=revenue.index, y=revenue.values)])
    revenue_fig.update_layout(title="Revenue by Product")

    # -------------------------------
    # PEAK HOURS
    # -------------------------------

    if not df.empty:
        df["hour"] = pd.to_datetime(
            df["date_time"], format="mixed", errors="coerce"
        ).dt.hour

        peak = df.groupby("hour")["stock_purchased"].sum()
    else:
        peak = pd.Series()

    peak_fig = go.Figure(data=[go.Bar(x=peak.index, y=peak.values)])
    peak_fig.update_layout(title="Peak Sales Hours")

    # -------------------------------
    # SLOW MOVING PRODUCTS
    # -------------------------------
    slow_products = (
        df.groupby("product_name")["stock_purchased"].sum().sort_values().head(10)
        if not df.empty
        else pd.Series()
    )

    slow_fig = go.Figure(data=[go.Bar(x=slow_products.index, y=slow_products.values)])
    slow_fig.update_layout(title="Slow Moving Products")

    # -------------------------------
    # JSON
    # -------------------------------
    sales_stock_json = json.dumps(sales_stock_fig, cls=plotly.utils.PlotlyJSONEncoder)
    cat_sales_json = json.dumps(cat_sales_fig, cls=plotly.utils.PlotlyJSONEncoder)
    products_json = json.dumps(products_fig, cls=plotly.utils.PlotlyJSONEncoder)
    categories_json = json.dumps(categories_fig, cls=plotly.utils.PlotlyJSONEncoder)
    revenue_json = json.dumps(revenue_fig, cls=plotly.utils.PlotlyJSONEncoder)
    peak_json = json.dumps(peak_fig, cls=plotly.utils.PlotlyJSONEncoder)
    slow_json = json.dumps(slow_fig, cls=plotly.utils.PlotlyJSONEncoder)

    return render_template(
        "dashboard.html",
        sales_stock_json=sales_stock_json,
        cat_sales_json=cat_sales_json,
        products_json=products_json,
        categories_json=categories_json,
        revenue_json=revenue_json,
        peak_json=peak_json,
        slow_json=slow_json,
        d_active=True,
        role=current_user.role,
    )


# -------------------------------
# PRODUCTS
# -------------------------------
@views.route("/products", methods=["GET", "POST"])
@login_required
@role_required("Manager")
def products():
    if request.method == "POST":
        name = request.form.get("name")
        category = request.form.get("category")
        price = float(request.form.get("price"))
        stock = int(request.form.get("stock"))

        # -------------------------------
        # CREATE PRODUCT
        # -------------------------------
        new_product = Product(
            product_name=name,
            category=category,
            price=price,
            current_stock=stock,
        )

        db.session.add(new_product)
        db.session.commit()  # commit first to get product_id

        # ------------------
        # CREATE INVENTORY
        # ------------------
        today = date.today()

        inventory = Inventory(
            product_id=new_product.product_id,
            date=today,
            opening_stock=stock,
            stock_left=stock,
        )

        db.session.add(inventory)
        db.session.commit()

        flash("Product added with inventory!", "success")

        return redirect(url_for("views.products"))

    # -------------------------------
    # GET REQUEST
    # -------------------------------
    search = request.args.get("search")

    if search:
        products = Product.query.filter(Product.product_name.ilike(f"%{search}%")).all()
    else:
        products = Product.query.all()

    return render_template(
        "products.html",
        products=products,
        search=search,
        p_active=True,
        role=current_user.role,
    )


@views.route("/delete-product/<int:id>")
@login_required
@role_required("Manager")
def delete_product(id):
    product = Product.query.get_or_404(id)

    db.session.delete(product)
    db.session.commit()

    flash("Product deleted!", "danger")
    return redirect(url_for("views.products"))


# -------------------------------
# BILLING
# -------------------------------
from datetime import date, datetime


@views.route("/billing", methods=["GET", "POST"])
@login_required
@role_required("Cashier")
def billing():
    if request.method == "POST":
        items = request.json.get("items")
        total_amount = 0
        bill_items = []
        today = date.today()

        try:
            for item in items:
                product = Product.query.get(item["product_id"])

                # Validate product
                if not product:
                    return jsonify({"status": "error", "msg": "Product not found"}), 404

                qty = int(item["quantity"])

                # Check stock
                if qty > product.current_stock:
                    return (
                        jsonify({"status": "error", "msg": "Insufficient stock"}),
                        400,
                    )

                # -------------------------------
                # ENSURE INVENTORY EXISTS
                # -------------------------------
                inv = Inventory.query.filter_by(
                    product_id=product.product_id, date=today
                ).first()

                if not inv:
                    inv = Inventory(
                        product_id=product.product_id,
                        date=today,
                        opening_stock=product.current_stock,
                        stock_left=product.current_stock,
                    )
                    db.session.add(inv)
                    db.session.commit()

                # -------------------------------
                # SAVE SALE (IMPORTANT FIX)
                # -------------------------------
                sale = Sale(
                    product_id=product.product_id,
                    stock_purchased=qty,
                )
                print(f"{sale.product_id=} {sale.stock_purchased=}")
                db.session.add(sale)
                db.session.commit()

                # -------------------------------
                # UPDATE STOCK
                # -------------------------------
                inv.stock_left = max(0, inv.stock_left - qty)
                product.current_stock -= qty

                # -------------------------------
                # BILL CALCULATION
                # -------------------------------
                amount = qty * float(product.price)
                total_amount += amount

                bill_items.append(
                    {
                        "name": product.product_name,
                        "qty": qty,
                        "price": float(product.price),
                        "amount": amount,
                    }
                )

            # -------------------------------
            # SAVE BILL
            # -------------------------------
            bill = Bill(bill_date=datetime.now(), total_amount=total_amount)
            db.session.add(bill)

            # ✅ SINGLE COMMIT (VERY IMPORTANT)
            db.session.commit()

            # Debug (optional)
            print("Total sales count:", Sale.query.count())

            return jsonify(
                {"status": "success", "bill_items": bill_items, "total": total_amount}
            )

        except Exception as e:
            db.session.rollback()
            print("ERROR:", str(e))
            return jsonify({"status": "error", "msg": "Something went wrong"}), 500

    # -------------------------------
    # GET REQUEST
    # -------------------------------
    products = Product.query.order_by(Product.product_name).all()

    return render_template(
        "billing.html", products=products, b_active=True, role=current_user.role
    )
