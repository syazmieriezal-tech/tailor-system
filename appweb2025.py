import sqlite3 as sql
from model2 import *
from flask import Flask, render_template, request, redirect, jsonify
import os
from werkzeug.utils import secure_filename



app = Flask(__name__)


# =====================
# login
# =====================

@app.route('/')
def home():
    return render_template('login_choice.html')

@app.route('/login_staff')
def login_staff():
    return render_template('login_staff.html')

@app.route('/login_customer')
def login_customer():
    return render_template('login_customer.html')

@app.route('/do_login_customer', methods=['POST'])
def do_login_customer():
    customer_id = request.form['customer_id']
    password = request.form['password']

    user = check_customer_login(customer_id, password)
    if user:
        session['role'] = 'customer'
        session['user_id'] = customer_id
        return redirect('/customer_home')
    else:
        flash('Login Customer Gagal')
        return redirect('/login_customer')



@app.route('/do_login_staff', methods=['POST'])
def do_login_staff():
    staff_id = request.form['staff_id']
    password = request.form['password']

    user = check_staff_login(staff_id, password)
    if user:
        session['role'] = 'staff'
        session['user_id'] = staff_id
        return redirect('/staff_home')
    else:
        flash('Login Staff Gagal')
        return redirect('/login_staff')
        
    

@app.route('/register_staff_save', methods=['POST'])
def register_staff_save():
    staff_id = request.form['staff_id']
    username = request.form['username']
    password = request.form['password']

    try:
        insert_staff(staff_id, username, password)
        flash('Staff berjaya didaftarkan')
        return redirect('/')
    except:
        flash('Staff ID sudah wujud')
        return redirect('/register_staff')
    
import sqlite3

@app.route('/register_customer_save', methods=['POST'])
def register_customer_save():
    customer_id = request.form['customer_id']
    nama = request.form['nama']
    phone = request.form['phone']
    email = request.form['email']
    address = request.form['address']
    password = request.form['password']

    try:
        insert_customer(customer_id, nama, phone, email, password, address)
        flash('Customer berjaya didaftarkan')
        return redirect('/login_customer')

    except sqlite3.IntegrityError:
        flash('Customer ID sudah wujud')
        return redirect('/register_customer')


    
# =====================
# register
# =====================
    
@app.route('/register_staff')
def register_staff():
    return render_template('register_staff.html')

@app.route('/register_customer')
def register_customer():
    return render_template('register_customer.html')



# =====================
# dasboard
# =====================
@app.route('/staff_home')
def staff_home():
    if session.get('role') != 'staff':
        return redirect('/')

    total_customers = count_customers()
    total_bookings = count_bookings()

    return render_template(
        'home_staff.html',
        total_customers=total_customers,
        total_bookings=total_bookings
    )

@app.route('/customer_home')
def customer_home():
    if session.get('role') != 'customer':
        return redirect('/customer_home')
    return render_template('home_customer.html')



@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# =====================
# succes
# =====================

@app.route('/success')
def success():
    page_type = request.args.get('type')

    if page_type == 'customer':
        message = "New Customer Successfully Added"
    elif page_type == 'booking':
        message = "New Booking Successfully Added"
    else:
        message = "Operation Successful"

    return render_template('success.html', message=message)


def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS



# =====================
# CUSTOMER
# =====================

@app.route('/list_customer')
def customers():
    rows = list_customer()
    return render_template('list_customer.html',rows=rows)


@app.route('/new_customer')
def new():
    row = [''] * 6
    status = '0'
    return render_template('form_customer.html',row=row,status=status)


@app.route('/update_customer', methods=['POST'])
def insert_update():
    customer_id = request.form['customer_id']
    nama = request.form['nama']
    phone = request.form['phone']
    email = request.form['email']
    password = request.form['password']
    address = request.form['address']

    if request.form['status'] == '0':
        insert_customer(customer_id, nama, phone, email, password, address)
        return redirect('/success?type=customer')
    else:
        update_customer(customer_id, nama, phone, email, password, address)
        return redirect('/list_customer')



@app.route('/edit/<customer_id>')
def edit(customer_id):
    row = find_customer(customer_id)
    status = '1'
    return render_template('form_customer.html',row=row,status=status)


@app.route('/delete/<customer_id>')
def delete(customer_id):
    delete_customer(customer_id)
    return redirect('/list_customer')

@app.route('/find_customer',methods=['GET','POST'])
def find():
    if request.method=="POST":
        customer_id=request.form['customer_id']
        row=find_customer(customer_id)
        return render_template('form2.html',row=row)
    else:   
        return render_template('form1.html')
    
@app.route('/api/find_customer/<keyword>')
def api_find_customer(keyword):
    import sqlite3

    with sqlite3.connect('tailor.db') as db:
        cursor = db.cursor()
        cursor.execute("""
            SELECT customer_id, nama, phone, email
            FROM customers
            WHERE customer_id LIKE ?
               OR nama LIKE ?
               OR phone LIKE ?
            LIMIT 1
        """, (
            f"%{keyword}%",
            f"%{keyword}%",
            f"%{keyword}%"
        ))
        row = cursor.fetchone()

    if row is None:
        return jsonify({"status": "not_found"})

    return jsonify({
        "status": "ok",
        "id": row[0],
        "name": row[1],
        "phone": row[2],
        "email": row[3]
    })



# =====================
# BOOKING
# =====================

@app.route('/list_booking')
def booking():
    if session.get('role') != 'staff':
        return redirect('/')
    rows = list_booking()
    return render_template('list_booking.html', rows=rows)

@app.route('/my_booking')
def my_booking():
    if session.get('role') != 'customer':
        return redirect('/')

    customer_id = session.get('user_id')
    rows = list_booking_by_customer(customer_id)

    return render_template('list_booking_customer.html', rows=rows)



@app.route('/new_booking')
def new_booking():
    row = [''] * 6
    status = '0'
    customers = list_customer()
    return render_template('form_booking.html',row=row,status=status,customers=customers)

@app.route('/customer_new_booking')
def customer_new_booking():
    if session.get('role') != 'customer':
        return redirect('/')

    return render_template(
        'form_booking_customer.html',
        row=None
    )


@app.route('/customer_save_booking', methods=['POST'])
def customer_save_booking():
    if session.get('role') != 'customer':
        return redirect('/mybooking')

    customer_id = session['user_id']  # 🔒 paksa ID sendiri
    dress_type = request.form['dress_type']
    size = request.form['size']
    price = request.form['price']
    booking_date = request.form['booking_date']

    file = request.files['reference_image']
    filename = None
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

    insert_booking(customer_id, dress_type, size, price, booking_date, filename)

    return redirect('/my_booking')


@app.route('/updatebooking', methods=['POST'])
def insert_update_booking():
    role = session.get('role')

    booking_id = request.form.get('booking_id')
    dress_type = request.form['dress_type']
    size = request.form['size']
    price = request.form['price']
    booking_date = request.form.get('booking_date')

    file = request.files.get('reference_image')
    filename = None
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

    if role == 'customer':
        customer_id = session['user_id']
        update_booking(
            booking_id,
            customer_id,
            dress_type,
            size,
            price,
            booking_date,
            filename
        )
        return redirect('/my_booking')

    customer_id = request.form['customer_id']
    update_booking(
        booking_id,
        customer_id,
        dress_type,
        size,
        price,
        booking_date,
        filename
    )
    return redirect('/list_booking')



@app.route('/editbooking/<booking_id>')
def edit_booking(booking_id):
    role = session.get('role')
    row = find_booking(booking_id)

    if not row:
        return redirect('/')

    if role == 'customer':
        if row[1] != session.get('user_id'):
            return redirect('/my_booking')

        return render_template(
            'form_booking_customer.html',
            row=row,
            status='1'
        )

    if role == 'staff':
        customers = list_customer()
        return render_template(
            'form_booking.html',
            row=row,
            status='1',
            customers=customers
        )

    return redirect('/')


@app.route('/deletebooking/<booking_id>')
def delete_booking_route(booking_id):
    delete_booking(booking_id)  
    return redirect('/list_booking')

@app.route('/deletebooking_customer/<booking_id>')
def delete_booking_customer(booking_id):
    if session.get('role') != 'customer':
        return redirect('/')

    delete_booking(booking_id)
    return redirect('/my_booking')


import os

app.secret_key = os.environ.get("SECRET_KEY", "dev-secret")

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=4000)

