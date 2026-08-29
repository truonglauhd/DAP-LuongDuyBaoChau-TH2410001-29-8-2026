from flask import Flask, render_template, request, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)
DB_NAME = "products.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            size TEXT NOT NULL,
            status INTEGER NOT NULL, -- 1 for True (New), 0 for False (Old)
            date_import TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def validate_product_data(data):
    errors = []
    
    # Name Validation: Length must be > 1 and < 33
    name = data.get('name', '').strip()
    if not (1 < len(name) < 33):
        errors.append("Name length must be greater than 1 and less than 33 characters.")

    # Quantity Validation: Must be > 10
    try:
        quantity = int(data.get('quantity', 0))
        if quantity <= 10:
            errors.append("Quantity must be greater than 10.")
    except (ValueError, TypeError):
        errors.append("Quantity must be a valid integer.")

    # Price Validation: Must be > 0 and < 1000
    try:
        price = float(data.get('price', 0))
        if not (0 < price < 1000):
            errors.append("Price must be greater than $0 and less than $1000.")
    except (ValueError, TypeError):
        errors.append("Price must be a valid number.")

    # Size Validation: Must be one of 'T', 'S', 'M', 'L', 'B', 'H', 'M'
    allowed_sizes = ['T', 'S', 'M', 'L', 'B', 'H']
    size = data.get('size', '').upper()
    if size not in allowed_sizes:
        errors.append(f"Size must be one of: {', '.join(allowed_sizes)}.")

    # Status Validation: Boolean
    status = data.get('status')
    if status not in [True, False, 1, 0, 'true', 'false']:
        errors.append("Status must be a boolean value (New/Old).")

    # Date Import Validation: Must be YYYY-MM-DD
    date_import = data.get('date_import', '')
    try:
        datetime.strptime(date_import, '%Y-%m-%d')
    except ValueError:
        errors.append("Date Import must follow the YYYY-MM-DD format.")

    return errors

@app.route('/')
def index():
    return render_template('index.html')

# 2. VIEW: Read all records
@app.route('/api/products', methods=['GET'])
def get_products():
    conn = get_db_connection()
    products = conn.execute('SELECT * FROM products').fetchall()
    conn.close()
    
    product_list = []
    for p in products:
        product_list.append({
            'id': p['id'],
            'name': p['name'],
            'quantity': p['quantity'],
            'price': p['price'],
            'size': p['size'],
            'status': bool(p['status']),
            'date_import': p['date_import']
        })
    return jsonify(product_list)

# 1. ADD: Create new record
@app.route('/api/products', methods=['POST'])
def add_product():
    data = request.json
    errors = validate_product_data(data)
    if errors:
        return jsonify({'success': False, 'errors': errors}), 400

    conn = get_db_connection()
    conn.execute('''
        INSERT INTO products (name, quantity, price, size, status, date_import)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        data['name'].strip(),
        int(data['quantity']),
        float(data['price']),
        data['size'].upper(),
        1 if data['status'] in [True, 'true', 1] else 0,
        data['date_import']
    ))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': 'Product added successfully!'})

# 3. EDIT: Update existing record
@app.route('/api/products/<int:id>', methods=['PUT'])
def update_product(id):
    data = request.json
    errors = validate_product_data(data)
    if errors:
        return jsonify({'success': False, 'errors': errors}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id FROM products WHERE id = ?', (id,))
    if not cursor.fetchone():
        conn.close()
        return jsonify({'success': False, 'errors': ['Product not found.']}), 404

    cursor.execute('''
        UPDATE products 
        SET name = ?, quantity = ?, price = ?, size = ?, status = ?, date_import = ?
        WHERE id = ?
    ''', (
        data['name'].strip(),
        int(data['quantity']),
        float(data['price']),
        data['size'].upper(),
        1 if data['status'] in [True, 'true', 1] else 0,
        data['date_import'],
        id
    ))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': 'Product updated successfully!'})

# 4. DELETE: Destroy record upon confirmation
@app.route('/api/products/<int:id>', methods=['DELETE'])
def delete_product(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id FROM products WHERE id = ?', (id,))
    if not cursor.fetchone():
        conn.close()
        return jsonify({'success': False, 'errors': ['Product not found.']}), 404

    cursor.execute('DELETE FROM products WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': 'Product deleted successfully!'})

if __name__ == '__main__':
    init_db()
    app.run(debug=True)