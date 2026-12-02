import mysql.connector

connection=mysql.connector.connect(
  host='localhost',
  user='root',
  passwd='haca123',
  database='inventory_management'
)

if connection.is_connected():
  print("Connected SUccessfully")

cursor=connection.cursor()

def view_products():
   cursor.execute("SELECT * FROM products ")


   products=cursor.fetchall()
   for product in products:
     print("ID:", product[0])
     print("Product:", product[1])
     print("Category:", product[2])
     print("Price:", product[3])
     print("Stock:", product[4])
     if product[4]<=product[5]:
       print(product[1],"low stock")
     else:
       print(product[1],"stock ok")
      
     print("-----------------------------")


def sell_product():
  product_id=int(input("Enter your PRODUCT ID:"))
  cursor.execute("SELECT*FROM products WHERE id=%s",(product_id,))
  product = cursor.fetchone()
  if product is None:
      print("Product not found")
      return

  print(product)

  quantity_sold=int(input("Enter QUANTITY SOLD:"))

  if product[4]>=quantity_sold:
   new_stock=product[4]-quantity_sold
   cursor.execute("UPDATE products SET stock_quantity =%s WHERE id=%s",(new_stock,product_id))
   cursor.execute("INSERT INTO sales (product_id, quantity_sold, sale_date) VALUES(%s,%s,now())",(product_id,quantity_sold))
   connection.commit()
   cursor.execute("SELECT * FROM products WHERE id=%s", (product_id,))
   updated_product = cursor.fetchone()
   print(updated_product)
   if updated_product[4]<=updated_product[5]:
     print("Low Stock!")
   else:
     print("Stock Ok")
  else:
   print("Insufficient Stock")


def purchase_product():
  product_id=int(input("Enter your PRODUCT ID:"))
  cursor.execute("SELECT * FROM products WHERE id=%s",(product_id,))
  product = cursor.fetchone()

  if product is None:
        print("Product not found")
        return

  print(product)
  quantity_purchased=int(input("Enter Quantity Purchased:"))

  new_stock=product[4]+quantity_purchased

  cursor.execute("UPDATE products SET stock_quantity =%s WHERE id=%s",(new_stock,product_id))
  cursor.execute("INSERT INTO purchases (product_id,quantity_purchased,purchase_date) VALUES (%s,%s,now())",(product_id,quantity_purchased))
  connection.commit()
  cursor.execute("SELECT * FROM products WHERE id=%s",(product_id,))
  updated_product=cursor.fetchone()
  print(updated_product)

  if updated_product[4]<=updated_product[5]:
       print("Low Stock!")
  else:
       print("Stock Ok")



def add_product():
   product_name = input("Enter Product Name:")
   category = input("Enter Category Name:")
   price = float(input("Enter Price:"))
   stock_quantity = int(input("Enter Stock Quantity:"))
   reorder_level = int(input("Enter reorder level:"))
   cursor.execute(
      "INSERT INTO products (product_name,category, price, stock_quantity, reorder_level) VALUES(%s,%s,%s,%s,%s)",
      (product_name, category, price, stock_quantity, reorder_level))
   connection.commit()
   print("added Successfully")


def view_sales():

    cursor.execute("""
        SELECT 
            sales.sale_id,
            products.product_name,
            sales.quantity_sold,
            sales.sale_date
        FROM sales
        JOIN products
        ON sales.product_id = products.id
    """)

    sales = cursor.fetchall()

    print("\n========== SALE HISTORY ==========\n")
    print("SALE ID".ljust(12), "PRODUCT".ljust(22), "SOLD".ljust(8), "DATE/TIME")
    print("-" * 75)

    for sale in sales:
        print(
            str(sale[0]).ljust(12),
            sale[1].ljust(22),
            str(sale[2]).ljust(8),
            sale[3]
        )
      
       
  
def view_purchases():
   # cursor.execute("SELECT*FROM purchases")
   cursor.execute("SELECT products.product_name,purchases.purchase_id,purchases.quantity_purchased,purchases.purchase_date FROM purchases JOIN products ON purchases.product_id=products.id")
   purchases=cursor.fetchall()
   for purchase in purchases:
         print("PRODUCT:", purchase[0])
         print("PURCHASE_ID:", purchase[1])
         print("QUANTITY_PURCHASE:", purchase[2])
         print("DATE/TIME:", purchase[3])
         print("-----------------------------")


   
def total_report():

    cursor.execute("""
        SELECT 
            products.product_name AS PRODUCT,
            COALESCE(s.sold, 0) AS SOLD,
            COALESCE(p.purchased, 0) AS PURCHASED
        FROM products
        LEFT JOIN
        (
            SELECT product_id, SUM(quantity_sold) AS sold
            FROM sales
            GROUP BY product_id
        ) s
        ON products.id = s.product_id
        LEFT JOIN
        (
            SELECT product_id, SUM(quantity_purchased) AS purchased
            FROM purchases
            GROUP BY product_id
        ) p
        ON products.id = p.product_id
    """)

    reports = cursor.fetchall()

    print("PRODUCT".ljust(20), "SOLD".ljust(8), "PURCHASED")
    print("-" * 45)

    for report in reports:
        print(report[0].ljust(20), str(report[1]).ljust(8), report[2])




while True:
   print("===== INVENTORY MANAGEMENT =====")
   print("1.VIEW PRODUCT")     
   print("2.SELL PRODUCT")
   print("3.PURCHASE PRODUCT")
   print("4.ADD PRODUCT")
   print("5.SALE HISTORY")
   print("6.PURCHASE HISTORY")
   print("7.TOTAL REPORT")
   print("8.EXIT")
  
   choice=int(input("Enter Your Choice:"))
   if choice==1: 
      view_products()
   elif choice==2:
      sell_product()

   elif choice==3:
      purchase_product()
   elif choice==4:
      add_product()
   elif choice==5:
      view_sales()
   elif choice==6:
      view_purchases()
   elif choice==7:
      total_report()
   elif choice==8:
      print("Exiting Goodbye!")
      break
   else:
      print("INVALID CHOICE")
      
       