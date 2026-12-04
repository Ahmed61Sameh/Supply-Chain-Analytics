import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
folder = r"C:\Users\LOQ\OneDrive\Desktop\new project"
products   = pd.read_csv(os.path.join(folder, "products.csv"))
suppliers  = pd.read_csv(os.path.join(folder, "suppliers.csv"))
sales      = pd.read_csv(os.path.join(folder, "sales_orders.csv"))
inventory  = pd.read_csv(os.path.join(folder, "inventory.csv"))
orders     = pd.read_csv(os.path.join(folder, "purchase_orders.csv"))
returns    = pd.read_csv(os.path.join(folder, "returns.csv"))
warehouses = pd.read_csv(os.path.join(folder, "warehouses.csv"))   # لو اسم ملفك warehouses_1.csv غيّره هنا
#  Q1: أعلى تصنيف في الإيراد 
sales["revenue"] = sales["quantity"] * sales["unit_price"] * (1 - sales["discount_pct"])
sales = sales.merge(products[["product_id", "category"]], on="product_id")
q1 = (sales[sales.order_status != "Cancelled"]
      .groupby("category")["revenue"].sum().sort_values(ascending=False) / 1e6)
#  Q2: نسبة التسليم في الميعاد لكل مخزن 
sales = sales.merge(warehouses[["warehouse_id", "warehouse_name"]], on="warehouse_id")
delivered = sales[sales.order_status == "Delivered"].copy()
delivered["order_date"]    = pd.to_datetime(delivered["order_date"])
delivered["delivery_date"] = pd.to_datetime(delivered["delivery_date"])
delivered["days"] = (delivered["delivery_date"] - delivered["order_date"]).dt.days
delivered["on_time"] = delivered["days"] <= delivered["promised_days"]
q2 = delivered.groupby("warehouse_name")["on_time"].mean().mul(100).sort_values()
#  Q3: نسبة المخزون تحت الـ reorder point لكل مخزن 
inventory = inventory.merge(warehouses[["warehouse_id", "warehouse_name"]], on="warehouse_id")
inventory["below"] = inventory["qty_on_hand"] < inventory["reorder_point"]
q3 = inventory.groupby("warehouse_name")["below"].mean().mul(100).sort_values()
#  Q4: تقييم المورد vs التوريد في الميعاد 
orders = orders.dropna(subset=["actual_delivery_date"])       
orders["expected"] = pd.to_datetime(orders["expected_delivery_date"])
orders["actual"]   = pd.to_datetime(orders["actual_delivery_date"])
orders["on_time"]  = orders["actual"] <= orders["expected"]
q4 = orders.groupby("supplier_id")["on_time"].mean().mul(100).reset_index(name="on_time_pct")
q4 = q4.merge(suppliers[["supplier_id", "supplier_rating"]], on="supplier_id")

#  Q5: أسباب المرتجعات (قيمة الاسترجاع) 
returns["reason"] = returns["reason"].fillna("Unknown").str.strip().str.title()   # defective = Defective
q5 = returns.groupby("reason")["refund_amount"].sum().sort_values() / 1e3
def chart1(ax):
    q1.plot(kind="bar", ax=ax, color="#2563EB")
    ax.set_title("Q1: Revenue by category (M)")
    ax.tick_params(axis="x", rotation=30)
    plt.setp(ax.get_xticklabels(), ha="right")
    ax.set_xlabel("")

def chart2(ax):
    q2.plot(kind="bar", ax=ax, color="#16A34A")
    ax.set_title("Q2: On-time delivery by warehouse (%)")
    ax.set_ylim(q2.min() - 5, 100)
    ax.tick_params(axis="x", rotation=30)
    plt.setp(ax.get_xticklabels(), ha="right")
    ax.set_xlabel("")

def chart3(ax):
    q3.plot(kind="bar", ax=ax, color="#7C3AED")
    ax.set_title("Q3: % stock below reorder point")
    ax.tick_params(axis="x", rotation=30)
    plt.setp(ax.get_xticklabels(), ha="right")
    ax.set_xlabel("")

def chart4(ax):
    sns.regplot(data=q4, x="supplier_rating", y="on_time_pct", ax=ax, color="#0F172A")
    ax.set_title("Q4: Supplier rating vs on-time POs (%)")

def chart5(ax):
    q5.plot(kind="barh", ax=ax, color="#DC2626")
    ax.set_title("Q5: Refund value by reason (K)")
    ax.set_ylabel("")

charts = {"Q1_revenue": chart1, "Q2_warehouses": chart2, "Q3_stock": chart3,
          "Q4_suppliers": chart4, "Q5_returns": chart5}

for name, chart in charts.items():
    fig, ax = plt.subplots(figsize=(8, 5))
    chart(ax)
    plt.tight_layout()
    plt.savefig(os.path.join(folder, name + ".png"), dpi=120)
    plt.close()

fig, axes = plt.subplots(2, 3, figsize=(18, 10))
fig.suptitle("Supply Chain Dashboard", fontsize=20, fontweight="bold")

chart1(axes[0, 0])
chart2(axes[0, 1])
chart3(axes[0, 2])
chart4(axes[1, 0])
chart5(axes[1, 1])
axes[1, 2].axis("off")

plt.tight_layout()
plt.savefig(os.path.join(folder, "dashboard.png"), dpi=120)
plt.show()

print(q1.round(1)); print(q2.round(1)); print(q3.round(1)); print(q4.corr(numeric_only=True).round(2)); print(q5.round(0))