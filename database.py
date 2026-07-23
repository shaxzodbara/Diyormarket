import sqlite3


DB_NAME = "shop.db"


# =========================
# CONNECTION
# =========================

def connect():
    return sqlite3.connect(DB_NAME)



# =========================
# DATABASE CREATE
# =========================

def init_db():

    con = connect()
    cur = con.cursor()


    cur.execute("""
    CREATE TABLE IF NOT EXISTS categories(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        name TEXT UNIQUE NOT NULL

    )
    """)



    cur.execute("""
    CREATE TABLE IF NOT EXISTS products(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        category_id INTEGER NOT NULL,

        photo_id TEXT,

        name TEXT NOT NULL,

        price INTEGER NOT NULL,

        FOREIGN KEY(category_id)
        REFERENCES categories(id)

    )
    """)


    con.commit()
    con.close()





# =========================
# DEFAULT DATA
# =========================

def seed_data():

    con = connect()
    cur = con.cursor()


    categories = [

        " МЯСНОЙ ОТДЕЛ",

        " КОНДИТЕРСКИЙ ОТДЕЛ",

        " МОЮЩИЕ СРЕДСТВА",

        " ХОЗ ТОВАРЫ",

        " ОВОЩИ И ФРУКТИ",

        "КУЛИНАРИЯ",

        "НАПИТКИ",

        "ДИЕТИЧЕСКИЕ ПРОДУКТЫ",

        "МОЛОЧНЫЕ ПРОДУКТЫ,ЯЙЦО",

        "ДЕСТКИЙ ПРОДУТЫ",

    ]


    for cat in categories:

        try:

            cur.execute(
                """
                INSERT INTO categories(name)
                VALUES(?)
                """,
                (cat,)
            )

        except sqlite3.IntegrityError:

            pass


    con.commit()
    con.close()






# =========================
# CATEGORY FUNCTIONS
# =========================


def add_category(name):

    con = connect()
    cur = con.cursor()


    try:

        cur.execute(
            """
            INSERT INTO categories(name)
            VALUES(?)
            """,
            (name,)
        )

        con.commit()

    except sqlite3.IntegrityError:

        pass


    con.close()





def get_categories():

    con = connect()
    cur = con.cursor()


    cur.execute(
        """
        SELECT id,name
        FROM categories
        ORDER BY id
        """
    )


    data = cur.fetchall()


    con.close()


    return data





def update_category(category_id, name):

    con = connect()
    cur = con.cursor()


    cur.execute(
        """
        UPDATE categories

        SET name=?

        WHERE id=?

        """,
        (
            name,
            category_id
        )
    )


    con.commit()
    con.close()





def delete_category(category_id):

    con = connect()
    cur = con.cursor()


    cur.execute(
        """
        DELETE FROM products

        WHERE category_id=?

        """,
        (category_id,)
    )


    cur.execute(
        """
        DELETE FROM categories

        WHERE id=?

        """,
        (category_id,)
    )


    con.commit()
    con.close()







# =========================
# PRODUCT FUNCTIONS
# =========================


def add_product(
        category_id,
        photo_id,
        name,
        price
):

    con = connect()
    cur = con.cursor()


    cur.execute(
        """
        INSERT INTO products(

            category_id,

            photo_id,

            name,

            price

        )

        VALUES(?,?,?,?)

        """,
        (
            category_id,

            photo_id,

            name,

            price

        )
    )


    con.commit()
    con.close()





def get_products(category_id):

    con = connect()
    cur = con.cursor()


    cur.execute(
        """
        SELECT

        id,

        photo_id,

        name,

        price


        FROM products


        WHERE category_id=?


        ORDER BY id

        """,
        (category_id,)
    )


    data = cur.fetchall()


    con.close()


    return data






def get_product(product_id):

    con = connect()
    cur = con.cursor()


    cur.execute(
        """
        SELECT

        id,

        photo_id,

        name,

        price


        FROM products


        WHERE id=?

        """,
        (product_id,)
    )


    data = cur.fetchone()


    con.close()


    return data






def get_all_products():

    con = connect()
    cur = con.cursor()


    cur.execute(
        """
        SELECT

        products.id,

        products.photo_id,

        products.name,

        products.price,

        categories.name


        FROM products


        JOIN categories

        ON products.category_id = categories.id


        ORDER BY products.id

        """
    )


    data = cur.fetchall()


    con.close()


    return data





def update_product(
        product_id,
        photo_id,
        name,
        price
):

    con = connect()
    cur = con.cursor()


    cur.execute(
        """
        UPDATE products


        SET

        photo_id=?,

        name=?,

        price=?


        WHERE id=?


        """,
        (
            photo_id,

            name,

            price,

            product_id

        )
    )


    con.commit()
    con.close()






def delete_product(product_id):

    con = connect()
    cur = con.cursor()


    cur.execute(
        """
        DELETE FROM products

        WHERE id=?

        """,
        (product_id,)
    )


    con.commit()
    con.close()