import sqlite3 as sql
from functools import wraps
from flask import session,flash,redirect,url_for

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
connect_db = os.path.join(BASE_DIR, 'tailor.db')



# =====================
# CUSTOMER
# =====================

def list_customer():
    with sql.connect(connect_db) as db:
        qry = 'SELECT * FROM customers'
        return db.execute(qry)


def update_customer(customer_id,nama,phone,email,address,password):
    with sql.connect(connect_db) as db:
        qry = '''UPDATE customers
        SET nama=?, phone=?, email=?, password=?, address=?
        WHERE customer_id=?'''
        db.execute(qry,(nama,phone,email,address,password,customer_id))

def delete_customer(customer_id):
    with sql.connect(connect_db) as db:
        qry = 'DELETE FROM customers WHERE customer_id=?'
        db.execute(qry,(customer_id,))

def find_customer(customer_id):
    with sql.connect(connect_db) as db:
        qry = 'SELECT * FROM customers WHERE customer_id=?'
        return db.execute(qry,(customer_id,)).fetchone()

def count_customers():
    with sql.connect(connect_db) as db:
        qry = "SELECT COUNT(*) FROM customers"
        return db.execute(qry).fetchone()[0]

def count_bookings():
    with sql.connect(connect_db) as db:
        qry = "SELECT COUNT(*) FROM booking"
        return db.execute(qry).fetchone()[0]


# =====================
# LOGIN
# =====================

def check_staff_login(staff_id, password):
    with sql.connect(connect_db) as db:
        qry = '''
        SELECT * FROM staff
        WHERE staff_id=? AND password=?
        '''
        return db.execute(qry, (staff_id, password)).fetchone()


def check_customer_login(customer_id, password):
    with sql.connect(connect_db) as db:
        qry = '''
        SELECT * FROM customers
        WHERE customer_id=? AND password=?
        '''
        return db.execute(qry, (customer_id, password)).fetchone()

    
# =====================
# STAFF REGISTER
# =====================

def insert_staff(staff_id, username, password):
    with sql.connect(connect_db) as db:
        qry = '''
        INSERT INTO staff (staff_id, username, password)
        VALUES (?, ?, ?)
        '''
        db.execute(qry, (staff_id, username, password))

def insert_customer(customer_id,nama,phone,email,password,address):
    with sql.connect(connect_db) as db:
        qry = '''INSERT INTO customers
        (customer_id, nama, phone, email, password, address)
        VALUES (?,?,?,?,?,?)'''
        db.execute(qry,(customer_id,nama,phone,email,password,address))





# =====================
# BOOKING
# =====================

def list_booking():
    with sql.connect(connect_db) as db:
        qry = 'SELECT * FROM booking'
        return db.execute(qry).fetchall()
    
def list_booking_by_customer(customer_id):
    with sql.connect(connect_db) as db:
        qry = '''
        SELECT * FROM booking
        WHERE customer_id=?
        '''
        return db.execute(qry, (customer_id,)).fetchall()



def insert_booking(customer_id, dress_type, size, price, booking_date, reference_image):
    with sql.connect(connect_db) as db:
        qry = '''INSERT INTO booking
        (customer_id, dress_type, size, price, booking_date, reference_image)
        VALUES (?,?,?,?,?,?)'''
        db.execute(qry, (customer_id, dress_type, size, price, booking_date, reference_image))


def find_booking(booking_id):
    with sql.connect(connect_db) as db:
        qry = 'SELECT * FROM booking WHERE booking_id=?'
        return db.execute(qry,(booking_id,)).fetchone()

def update_booking(booking_id, customer_id, dress_type, size, price, booking_date, reference_image):
    with sql.connect(connect_db) as db:
        qry = '''UPDATE booking
        SET customer_id=?, dress_type=?, size=?, price=?, booking_date=?, reference_image=?
        WHERE booking_id=?'''
        db.execute(qry, (customer_id, dress_type, size, price, booking_date, reference_image, booking_id))

def update_booking_customer(dress_type, size, price, booking_date, reference_image):
    with sql.connect(connect_db) as db:
        qry = '''UPDATE booking
        SET customer_id=?, dress_type=?, size=?, price=?, booking_date=?, reference_image=?
        WHERE booking_id=?'''
        db.execute(qry, (dress_type, size, price, booking_date, reference_image,))

def delete_booking(booking_id):
    with sql.connect(connect_db) as db:
        qry = 'DELETE FROM booking WHERE booking_id=?'
        db.execute(qry,(booking_id,))


# =====================
# LOGIN REQUIRED
# =====================

def login_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if 'logged_in' in session:
            return f(*args, **kwargs)
        else:
            flash("Please login first")
            return redirect(url_for('home'))
    return wrap
