import mysql.connector
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Smart Inventory", 
    page_icon="📦", 
    layout="wide"
)

# ============================================================
# BEAUTIFUL PROFESSIONAL UI STYLING & COLOR PALETTE
# ============================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
:root{--bg:#F6F8FC;--card:#fff;--blue:#1D4ED8;--blue2:#1E40AF;--text:#172033;--muted:#64748B;--border:#E2E8F0}
html,body,[class*="css"]{font-family:Inter,sans-serif}
.stApp{background:var(--bg);color:var(--text)}
.block-container{padding-top:2rem!important;padding-bottom:2rem!important;max-width:1250px}
section[data-testid="stSidebar"]{background:#fff;border-right:1px solid var(--border)}
section[data-testid="stSidebar"] *{color:var(--text)!important}
section[data-testid="stSidebar"] .stRadio>label{display:none}
section[data-testid="stSidebar"] div[role="radiogroup"]{gap:6px}
section[data-testid="stSidebar"] div[role="radiogroup"] label{border-radius:10px;padding:9px 12px;margin:0;border:1px solid transparent;transition:.15s}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover{background:#EAF2FF;border-color:#BFDBFE}
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked){background:#E0ECFF;border-color:#93C5FD}
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p{color:#1D4ED8!important;font-weight:600!important}
section[data-testid="stSidebar"] div[role="radiogroup"] label>div:first-child{display:none!important}
h1{font-size:2.35rem!important;line-height:1.15!important;margin-bottom:.35rem!important}
h2{font-size:1.45rem!important}h3{font-size:1.15rem!important}
h1,h2,h3{color:var(--text)!important;font-weight:700!important}
p,label,.stMarkdown{color:var(--muted)!important}
div[data-testid="stMetric"]{background:#fff;border:1px solid var(--border);border-radius:14px;padding:15px;box-shadow:0 3px 12px rgba(15,23,42,.05)}
div[data-testid="stMetricLabel"]{color:var(--muted)!important;font-weight:500!important}
div[data-testid="stMetricValue"]{color:var(--blue)!important;font-weight:700!important}
.stButton>button,.stDownloadButton>button,.stFormSubmitButton>button{background:var(--blue)!important;color:#fff!important;border:0;border-radius:9px;font-weight:600;min-height:40px;transition:.15s}
.stButton>button:hover,.stDownloadButton>button:hover,.stFormSubmitButton>button:hover{background:var(--blue2)!important;color:#fff!important}
[data-baseweb="input"]>div,[data-baseweb="select"]>div{background:#fff;border:1px solid #CBD5E1;border-radius:9px}
[data-baseweb="input"] input,[data-baseweb="select"] *{color:var(--text)!important}
div[data-testid="stDataFrame"],div[data-testid="stDataEditor"]{background:#fff;border:1px solid var(--border);border-radius:12px}
.stAlert{border-radius:10px;border:1px solid var(--border)}
hr{border-color:var(--border)}
div[data-testid="stRadio"] div[role="radiogroup"]{gap:8px}
div[data-testid="stRadio"] div[role="radiogroup"] label{border:1px solid #CBD5E1;border-radius:9px;padding:7px 14px;background:#fff;transition:.15s}
div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked){background:#EFF6FF;border-color:#93C5FD}
div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) p{color:#1D4ED8!important;font-weight:600!important}
div[data-testid="stRadio"] div[role="radiogroup"] label>div:first-child{display:none!important}
@media(max-width:900px){.block-container{padding:1.2rem!important}h1{font-size:1.9rem!important}div[data-testid="stMetric"]{padding:12px}}

.stButton>button p,.stButton>button span,
.stDownloadButton>button p,.stDownloadButton>button span,
.stFormSubmitButton>button p,.stFormSubmitButton>button span{
    color:#FFFFFF!important;
}
</style>
""", unsafe_allow_html=True)

# ============================================================
# DATABASE LAYER
# ============================================================

@st.cache_resource
def get_connection():
    return mysql.connector.connect(
        host="localhost", 
        user="root", 
        password="haca123", 
        database="inventory_management"
    )

def run_query(sql, params=None, fetch=True):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(sql, params or ())
    if fetch:
        res = cur.fetchall()
        cur.close()
        return pd.DataFrame(res)
    conn.commit()
    cur.close()

# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

st.sidebar.markdown("## 📦 INVENTORY PRO")
st.sidebar.caption("Smart Inventory Management")
st.sidebar.markdown("---")
menu = st.sidebar.radio(
    "Navigation",
    ["🏠 Dashboard","📦 Products","➕ Add Product","💰 Transaction","📜 History"],
    label_visibility="collapsed"
)
menu = {"🏠 Dashboard":"Dashboard","📦 Products":"Products","➕ Add Product":"Add Product","💰 Transaction":"Transactions","📜 History":"History"}[menu]

# ============================================================
# 1. DASHBOARD
# ============================================================
if menu == "Dashboard":
    st.title("📦 Inventory Dashboard")
    st.caption("Real-time overview of your products, stock and transactions.")
    st.markdown("Welcome to your Inventory Management System")
    
    products = run_query("SELECT * FROM products")
    total_sold_df = run_query(
        "SELECT COALESCE(SUM(quantity_sold), 0) AS total FROM sales"
    )
    total_purchased_df = run_query(
        "SELECT COALESCE(SUM(quantity_purchased), 0) AS total FROM purchases"
    )

    if not products.empty:
        total_products = len(products)
        total_stock = products["stock_quantity"].sum()
        total_sold = total_sold_df["total"].iloc[0]
        total_purchased = total_purchased_df["total"].iloc[0]
        
        low_stock = products[
            products["stock_quantity"] <= products["reorder_level"]
        ]

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("📦 Products", int(total_products))
        c2.metric("📊 Stock", int(total_stock))
        c3.metric("🏷️ Sold", int(total_sold))
        c4.metric("🛒 Purchased", int(total_purchased))

        st.divider()
        st.subheader("⚠️ Low Stock Products")
        if not low_stock.empty:
            low_stock_display = low_stock[
                ["product_name", "stock_quantity", "reorder_level"]
            ].rename(columns={
                "product_name": "Product", 
                "stock_quantity": "Current Stock", 
                "reorder_level": "Reorder Level"
            })
            st.dataframe(
                low_stock_display, 
                hide_index=True, 
                use_container_width=True
            )
        else:
            st.success("All stock levels are optimal.")
            
        st.subheader("📊 Stock Distribution")
        st.bar_chart(products.set_index("product_name")["stock_quantity"])
    else:
        st.info("No products found in the database.")

# ============================================================
# 2. PRODUCTS
# ============================================================
elif menu == "Products":
    st.title("📦 Products")
    st.markdown("Search, inspect, and update your product catalog seamlessly.")
    
    df = run_query("SELECT * FROM products")
    if df.empty:
        st.info("No products available.")
    else:
        c1, c2 = st.columns([3, 1])
        with c1:
            search = st.text_input("Search Product", "")
        with c2:
            st.write("")
            st.write("")
            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "Export CSV", 
                csv, 
                "inventory.csv", 
                "text/csv"
            )

        if search:
            df = df[
                df["product_name"].str.contains(search, case=False, na=False)
            ]

        edited_df = st.data_editor(
            df, 
            hide_index=True, 
            use_container_width=True, 
            key="prod_edit"
        )

        if st.button("💾 Save Changes"):
            for _, row in edited_df.iterrows():
                update_query = (
                    "UPDATE products SET product_name=%s, category=%s, "
                    "price=%s, stock_quantity=%s, reorder_level=%s WHERE id=%s"
                )
                run_query(
                    update_query,
                    (
                        row["product_name"], 
                        row["category"], 
                        float(row["price"]), 
                        int(row["stock_quantity"]), 
                        int(row["reorder_level"]), 
                        int(row["id"])
                    ),
                    fetch=False
                )
            st.success("Changes saved successfully.")
            st.rerun()

# ============================================================
# 3. ADD PRODUCT
# ============================================================
elif menu == "Add Product":
    st.title("➕ Add Product")
    st.markdown("Register new items into your active inventory tracking system.")
    
    with st.form("add_form"):
        name = st.text_input("Product Name")
        category = st.text_input("Category")
        c1, c2, c3 = st.columns(3)
        price = c1.number_input("Price ($)", min_value=0.0, step=0.5)
        stock = c2.number_input("Initial Stock", min_value=0, step=1)
        reorder = c3.number_input("Reorder Level", min_value=0, step=1)
        
        if st.form_submit_button("➕ Add Product") and name:
            insert_query = (
                "INSERT INTO products "
                "(product_name, category, price, stock_quantity, reorder_level) "
                "VALUES (%s, %s, %s, %s, %s)"
            )
            run_query(
                insert_query,
                (name, category, price, stock, reorder), 
                fetch=False
            )
            st.success(f"Product '{name}' added successfully.")

# ============================================================
# 4. TRANSACTIONS
# ============================================================
elif menu == "Transactions":
    st.title("💰 Transactions")
    st.caption("Record product sales and update stock.")
    st.caption("Sell products or record new purchases and update stock.")
    
    if "transaction_msg" in st.session_state:
        st.success(st.session_state.pop("transaction_msg"))

    products_query = "SELECT id, product_name, stock_quantity FROM products"
    products = run_query(products_query)
    
    if products.empty:
        st.info("No products available.")
    else:
        p_dict = {
            row["product_name"]: (row["id"], row["stock_quantity"]) 
            for _, row in products.iterrows()
        }
        selected_prod = st.selectbox("Select Product", list(p_dict.keys()))
        prod_id, current_stock = p_dict[selected_prod]
        
        st.info(f"Available Stock: {current_stock} units")
        action = st.radio("Transaction Type", ["💰 Sell", "🛒 Purchase"], horizontal=True)
        qty = st.number_input("Quantity", min_value=1, step=1)
        
        if st.button("✅ Confirm Transaction"):
            if action == "💰 Sell" and qty > current_stock:
                st.error("Error: Insufficient stock available.")
            elif action == "💰 Sell":
                ins_sale = (
                    "INSERT INTO sales (product_id, quantity_sold, sale_date) "
                    "VALUES (%s, %s, NOW())"
                )
                upd_sale = (
                    "UPDATE products SET stock_quantity = stock_quantity - %s "
                    "WHERE id = %s"
                )
                run_query(ins_sale, (prod_id, qty), fetch=False)
                run_query(upd_sale, (qty, prod_id), fetch=False)
                st.session_state["transaction_msg"] = f"✅ Successfully sold {qty} units of {selected_prod}."
                st.rerun()
            else:
                ins_purch = (
                    "INSERT INTO purchases "
                    "(product_id, quantity_purchased, purchase_date) "
                    "VALUES (%s, %s, NOW())"
                )
                upd_purch = (
                    "UPDATE products SET stock_quantity = stock_quantity + %s "
                    "WHERE id = %s"
                )
                run_query(ins_purch, (prod_id, qty), fetch=False)
                run_query(upd_purch, (qty, prod_id), fetch=False)
                st.session_state["transaction_msg"] = f"✅ Successfully purchased {qty} units of {selected_prod}."
                st.rerun()

# ============================================================
# 5. HISTORY
# ============================================================
elif menu == "History":
    st.title("📜 History")
    st.markdown("Audit trails for all previous sales and purchase records.")
    
    tab1, tab2 = st.tabs(["Sales History", "Purchase History"])
    
    with tab1:
        sales_query = (
            "SELECT p.product_name AS Product, "
            "s.quantity_sold AS Quantity, "
            "s.sale_date AS Date "
            "FROM sales s JOIN products p ON s.product_id = p.id "
            "ORDER BY s.sale_date DESC"
        )
        sales = run_query(sales_query)
        if not sales.empty:
            st.dataframe(sales, hide_index=True, use_container_width=True)
        else:
            st.info("No sales records found.")
            
    with tab2:
        purchases_query = (
            "SELECT p.product_name AS Product, "
            "pu.quantity_purchased AS Quantity, "
            "pu.purchase_date AS Date "
            "FROM purchases pu JOIN products p ON pu.product_id = p.id "
            "ORDER BY pu.purchase_date DESC"
        )
        purchases = run_query(purchases_query)
        if not purchases.empty:
            st.dataframe(purchases, hide_index=True, use_container_width=True)
        else:
            st.info("No purchase records found.")