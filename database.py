"""
Database layer for POS system using SQLite
"""
import sqlite3
import json
from datetime import datetime, timedelta
from contextlib import contextmanager
from typing import List, Dict, Optional, Any
import logging

logger = logging.getLogger(__name__)


class Database:
    """Database management class."""
    
    def __init__(self, db_path="data/pos_system.db"):
        self.db_path = db_path
        self.init_database()
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            conn.close()
    
    def init_database(self):
        """Initialize database with all tables."""
        with self.get_connection() as conn:
            # Users table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    role TEXT DEFAULT 'cashier',
                    full_name TEXT,
                    email TEXT,
                    is_active BOOLEAN DEFAULT 1,
                    last_login TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Categories table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    description TEXT,
                    color TEXT DEFAULT '#007bff',
                    is_active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Products table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    description TEXT,
                    price REAL NOT NULL CHECK(price > 0),
                    cost_price REAL DEFAULT 0,
                    category_id INTEGER,
                    image_path TEXT,
                    sku TEXT UNIQUE,
                    barcode TEXT,
                    is_active BOOLEAN DEFAULT 1,
                    track_inventory BOOLEAN DEFAULT 0,
                    current_stock REAL DEFAULT 0,
                    min_stock REAL DEFAULT 0,
                    max_stock REAL DEFAULT 0,
                    unit TEXT DEFAULT 'pcs',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (category_id) REFERENCES categories(id)
                )
            """)
            
            # Customers table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS customers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    phone TEXT UNIQUE,
                    email TEXT,
                    address TEXT,
                    city TEXT,
                    country TEXT DEFAULT 'Morocco',
                    loyalty_points INTEGER DEFAULT 0,
                    total_spent REAL DEFAULT 0,
                    first_purchase TIMESTAMP,
                    last_purchase TIMESTAMP,
                    notes TEXT,
                    is_active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Transactions table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    transaction_number TEXT UNIQUE NOT NULL,
                    customer_id INTEGER,
                    user_id INTEGER NOT NULL,
                    subtotal REAL NOT NULL,
                    tax_amount REAL DEFAULT 0,
                    discount_amount REAL DEFAULT 0,
                    total_amount REAL NOT NULL,
                    amount_tendered REAL,
                    change_amount REAL,
                    payment_method TEXT DEFAULT 'cash',
                    payment_status TEXT DEFAULT 'completed',
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (customer_id) REFERENCES customers(id),
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            """)
            
            # Transaction items table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS transaction_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    transaction_id INTEGER NOT NULL,
                    product_id INTEGER NOT NULL,
                    product_name TEXT NOT NULL,
                    quantity REAL NOT NULL DEFAULT 1 CHECK(quantity > 0),
                    unit_price REAL NOT NULL,
                    total_price REAL NOT NULL,
                    discount_amount REAL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (transaction_id) REFERENCES transactions(id),
                    FOREIGN KEY (product_id) REFERENCES products(id)
                )
            """)
            
            # Inventory transactions table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS inventory_transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER NOT NULL,
                    transaction_type TEXT NOT NULL, -- 'purchase', 'sale', 'adjustment', 'return'
                    quantity REAL NOT NULL,
                    unit_cost REAL,
                    total_cost REAL,
                    reference_id INTEGER, -- transaction_id or purchase_order_id
                    notes TEXT,
                    created_by INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (product_id) REFERENCES products(id),
                    FOREIGN KEY (created_by) REFERENCES users(id)
                )
            """)
            
            # Loyalty transactions table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS loyalty_transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_id INTEGER NOT NULL,
                    transaction_id INTEGER,
                    points_earned INTEGER DEFAULT 0,
                    points_redeemed INTEGER DEFAULT 0,
                    current_balance INTEGER,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (customer_id) REFERENCES customers(id),
                    FOREIGN KEY (transaction_id) REFERENCES transactions(id)
                )
            """)
            
            # Settings table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS settings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    key TEXT UNIQUE NOT NULL,
                    value TEXT,
                    data_type TEXT DEFAULT 'string',
                    description TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Insert default settings
            default_settings = [
                ('tax_rate', '10', 'float', 'Tax rate in percentage'),
                ('currency', 'DH', 'string', 'Currency symbol'),
                ('company_name', 'Tineghir Coffee Shop', 'string', 'Company name'),
                ('company_address', '123 Main Street, Tineghir', 'string', 'Company address'),
                ('company_phone', '+212 5XX XX XX XX', 'string', 'Company phone'),
                ('receipt_header', 'Thank you for your visit!', 'string', 'Receipt header text'),
                ('receipt_footer', 'Come back soon!', 'string', 'Receipt footer text'),
                ('low_stock_threshold', '10', 'integer', 'Low stock warning threshold'),
                ('backup_interval', '24', 'integer', 'Backup interval in hours'),
                ('language', 'en', 'string', 'Default language'),
            ]
            
            for key, value, data_type, description in default_settings:
                conn.execute("""
                    INSERT OR IGNORE INTO settings (key, value, data_type, description)
                    VALUES (?, ?, ?, ?)
                """, (key, value, data_type, description))
            
            # Create indexes for performance
            conn.execute("CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(created_at)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_transactions_user ON transactions(user_id)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_transactions_customer ON transactions(customer_id)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_products_category ON products(category_id)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_products_active ON products(is_active)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_transaction_items_transaction ON transaction_items(transaction_id)")
            
            logger.info("Database initialized successfully")
    
    # User management methods
    def add_user(self, username: str, password_hash: str, full_name: str, role: str = 'cashier') -> int:
        """Add a new user."""
        with self.get_connection() as conn:
            cursor = conn.execute("""
                INSERT INTO users (username, password_hash, full_name, role)
                VALUES (?, ?, ?, ?)
                RETURNING id
            """, (username, password_hash, full_name, role))
            return cursor.fetchone()['id']
    
    def get_user(self, username: str) -> Optional[Dict]:
        """Get user by username."""
        with self.get_connection() as conn:
            cursor = conn.execute("SELECT * FROM users WHERE username = ?", (username,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """Get user by ID."""
        with self.get_connection() as conn:
            cursor = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def update_user(self, user_id: int, username: str, password_hash: str, role: str):
        """Update user information."""
        with self.get_connection() as conn:
            conn.execute("""
                UPDATE users 
                SET username = ?, password_hash = ?, role = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (username, password_hash, role, user_id))
    
    def delete_user(self, user_id: int):
        """Delete a user (soft delete)."""
        with self.get_connection() as conn:
            conn.execute("UPDATE users SET is_active = 0 WHERE id = ?", (user_id,))
    
    def get_all_users(self) -> List[Dict]:
        """Get all active users."""
        with self.get_connection() as conn:
            cursor = conn.execute("SELECT * FROM users WHERE is_active = 1 ORDER BY username")
            return [dict(row) for row in cursor.fetchall()]
    
    def update_user_login(self, user_id: int):
        """Update user's last login time."""
        with self.get_connection() as conn:
            conn.execute("""
                UPDATE users 
                SET last_login = CURRENT_TIMESTAMP 
                WHERE id = ?
            """, (user_id,))
    
    # Category management methods
    def add_category(self, name: str, description: str = "", color: str = "#007bff") -> int:
        """Add a new category."""
        with self.get_connection() as conn:
            cursor = conn.execute("""
                INSERT INTO categories (name, description, color)
                VALUES (?, ?, ?)
                RETURNING id
            """, (name, description, color))
            return cursor.fetchone()['id']
    
    def get_categories(self) -> List[Dict]:
        """Get all active categories."""
        with self.get_connection() as conn:
            cursor = conn.execute("SELECT * FROM categories WHERE is_active = 1 ORDER BY name")
            return [dict(row) for row in cursor.fetchall()]
    
    def get_category(self, category_id: int) -> Optional[Dict]:
        """Get category by ID."""
        with self.get_connection() as conn:
            cursor = conn.execute("SELECT * FROM categories WHERE id = ?", (category_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    # Product management methods
    def add_product(self, name: str, price: float, category_id: int = None,
                   description: str = "", image_path: str = "", sku: str = "",
                   cost_price: float = 0, track_inventory: bool = False,
                   current_stock: float = 0, min_stock: float = 0,
                   unit: str = "pcs") -> int:
        """Add a new product."""
        with self.get_connection() as conn:
            cursor = conn.execute("""
                INSERT INTO products 
                (name, description, price, category_id, image_path, sku, 
                 cost_price, track_inventory, current_stock, min_stock, unit)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                RETURNING id
            """, (name, description, price, category_id, image_path, sku,
                  cost_price, track_inventory, current_stock, min_stock, unit))
            return cursor.fetchone()['id']
    
    def get_products(self) -> List[Dict]:
        """Get all active products."""
        with self.get_connection() as conn:
            cursor = conn.execute("""
                SELECT p.*, c.name as category_name, c.color as category_color
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.is_active = 1
                ORDER BY p.name
            """)
            return [dict(row) for row in cursor.fetchall()]
    
    def get_products_by_category(self, category_name: str) -> List[Dict]:
        """Get products by category name."""
        with self.get_connection() as conn:
            cursor = conn.execute("""
                SELECT p.*, c.name as category_name
                FROM products p
                JOIN categories c ON p.category_id = c.id
                WHERE c.name = ? AND p.is_active = 1
                ORDER BY p.name
            """, (category_name,))
            return [dict(row) for row in cursor.fetchall()]
    
    def get_product(self, product_id: int) -> Optional[Dict]:
        """Get product by ID."""
        with self.get_connection() as conn:
            cursor = conn.execute("""
                SELECT p.*, c.name as category_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.id = ?
            """, (product_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def update_product_stock(self, product_id: int, quantity: float):
        """Update product stock quantity."""
        with self.get_connection() as conn:
            conn.execute("""
                UPDATE products 
                SET current_stock = current_stock + ?, 
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (quantity, product_id))
    
    def get_quick_sale_items(self, limit: int = 9) -> List[Dict]:
        """Get most frequently sold items for quick sale."""
        with self.get_connection() as conn:
            cursor = conn.execute("""
                SELECT p.*, COUNT(ti.id) as sale_count
                FROM products p
                JOIN transaction_items ti ON p.id = ti.product_id
                JOIN transactions t ON ti.transaction_id = t.id
                WHERE p.is_active = 1 
                AND t.created_at >= datetime('now', '-30 days')
                GROUP BY p.id
                ORDER BY sale_count DESC
                LIMIT ?
            """, (limit,))
            return [dict(row) for row in cursor.fetchall()]
    
    # Customer management methods
    def add_customer(self, name: str, phone: str = "", email: str = "",
                    address: str = "", city: str = "") -> int:
        """Add a new customer."""
        with self.get_connection() as conn:
            cursor = conn.execute("""
                INSERT INTO customers (name, phone, email, address, city)
                VALUES (?, ?, ?, ?, ?)
                RETURNING id
            """, (name, phone, email, address, city))
            return cursor.fetchone()['id']
    
    def get_customer(self, customer_id: int) -> Optional[Dict]:
        """Get customer by ID."""
        with self.get_connection() as conn:
            cursor = conn.execute("SELECT * FROM customers WHERE id = ?", (customer_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def search_customers(self, search_term: str) -> List[Dict]:
        """Search customers by name, phone, or email."""
        with self.get_connection() as conn:
            cursor = conn.execute("""
                SELECT * FROM customers 
                WHERE (name LIKE ? OR phone LIKE ? OR email LIKE ?)
                AND is_active = 1
                ORDER BY name
                LIMIT 20
            """, (f"%{search_term}%", f"%{search_term}%", f"%{search_term}%"))
            return [dict(row) for row in cursor.fetchall()]
    
    def update_customer_loyalty(self, customer_id: int, points: int, amount: float):
        """Update customer loyalty points and total spent."""
        with self.get_connection() as conn:
            conn.execute("""
                UPDATE customers 
                SET loyalty_points = loyalty_points + ?,
                    total_spent = total_spent + ?,
                    last_purchase = CURRENT_TIMESTAMP,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (points, amount, customer_id))
    
    # Transaction management methods
    def add_transaction(self, transaction_number: str, user_id: int,
                       subtotal: float, tax_amount: float, total_amount: float,
                       customer_id: int = None, payment_method: str = 'cash',
                       discount_amount: float = 0) -> int:
        """Add a new transaction."""
        with self.get_connection() as conn:
            cursor = conn.execute("""
                INSERT INTO transactions 
                (transaction_number, customer_id, user_id, subtotal, 
                 tax_amount, discount_amount, total_amount, payment_method)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                RETURNING id
            """, (transaction_number, customer_id, user_id, subtotal,
                  tax_amount, discount_amount, total_amount, payment_method))
            return cursor.fetchone()['id']
    
    def add_transaction_item(self, transaction_id: int, product_id: int,
                            product_name: str, quantity: float,
                            unit_price: float, total_price: float):
        """Add an item to a transaction."""
        with self.get_connection() as conn:
            conn.execute("""
                INSERT INTO transaction_items 
                (transaction_id, product_id, product_name, quantity, unit_price, total_price)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (transaction_id, product_id, product_name, quantity, unit_price, total_price))
    
    def get_transaction(self, transaction_id: int) -> Optional[Dict]:
        """Get transaction by ID."""
        with self.get_connection() as conn:
            cursor = conn.execute("""
                SELECT t.*, u.username as cashier_name, 
                       c.name as customer_name, c.phone as customer_phone
                FROM transactions t
                LEFT JOIN users u ON t.user_id = u.id
                LEFT JOIN customers c ON t.customer_id = c.id
                WHERE t.id = ?
            """, (transaction_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def get_transaction_items(self, transaction_id: int) -> List[Dict]:
        """Get items for a transaction."""
        with self.get_connection() as conn:
            cursor = conn.execute("""
                SELECT * FROM transaction_items 
                WHERE transaction_id = ?
                ORDER BY id
            """, (transaction_id,))
            return [dict(row) for row in cursor.fetchall()]
    
    def get_recent_transactions(self, limit: int = 50) -> List[Dict]:
        """Get recent transactions."""
        with self.get_connection() as conn:
            cursor = conn.execute("""
                SELECT t.*, u.username as cashier_name, 
                       c.name as customer_name,
                       (SELECT COUNT(*) FROM transaction_items ti 
                        WHERE ti.transaction_id = t.id) as item_count
                FROM transactions t
                LEFT JOIN users u ON t.user_id = u.id
                LEFT JOIN customers c ON t.customer_id = c.id
                ORDER BY t.created_at DESC
                LIMIT ?
            """, (limit,))
            return [dict(row) for row in cursor.fetchall()]
    
    def get_daily_sales(self, date: datetime.date = None) -> Dict:
        """Get daily sales summary."""
        if date is None:
            date = datetime.now().date()
        
        with self.get_connection() as conn:
            cursor = conn.execute("""
                SELECT 
                    COUNT(*) as transaction_count,
                    SUM(total_amount) as total,
                    SUM(tax_amount) as tax,
                    SUM(discount_amount) as discount,
                    AVG(total_amount) as average
                FROM transactions
                WHERE DATE(created_at) = ?
                AND payment_status = 'completed'
            """, (date.strftime('%Y-%m-%d'),))
            row = cursor.fetchone()
            return dict(row) if row else {
                'transaction_count': 0,
                'total': 0,
                'tax': 0,
                'discount': 0,
                'average': 0
            }
    
    def get_weekly_sales(self) -> Dict:
        """Get weekly sales summary."""
        with self.get_connection() as conn:
            cursor = conn.execute("""
                SELECT 
                    COUNT(*) as transaction_count,
                    SUM(total_amount) as total,
                    SUM(tax_amount) as tax,
                    SUM(discount_amount) as discount
                FROM transactions
                WHERE created_at >= date('now', '-7 days')
                AND payment_status = 'completed'
            """)
            row = cursor.fetchone()
            return dict(row) if row else {
                'transaction_count': 0,
                'total': 0,
                'tax': 0,
                'discount': 0
            }
    
    def get_sales_by_hour(self, days: int = 7) -> Dict:
        """Get sales distribution by hour."""
        with self.get_connection() as conn:
            cursor = conn.execute("""
                SELECT 
                    strftime('%H', created_at) as hour,
                    COUNT(*) as transaction_count,
                    SUM(total_amount) as total_amount
                FROM transactions
                WHERE created_at >= datetime('now', ?)
                AND payment_status = 'completed'
                GROUP BY strftime('%H', created_at)
                ORDER BY hour
            """, (f'-{days} days',))
            
            result = {}
            for row in cursor.fetchall():
                result[int(row['hour'])] = {
                    'transactions': row['transaction_count'],
                    'amount': row['total_amount']
                }
            return result
    
    def get_top_products(self, limit: int = 10, days: int = 30) -> List[Dict]:
        """Get top selling products."""
        with self.get_connection() as conn:
            cursor = conn.execute("""
                SELECT 
                    p.name,
                    p.category_id,
                    c.name as category_name,
                    SUM(ti.quantity) as quantity,
                    SUM(ti.total_price) as revenue
                FROM transaction_items ti
                JOIN transactions t ON ti.transaction_id = t.id
                JOIN products p ON ti.product_id = p.id
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE t.created_at >= datetime('now', ?)
                AND t.payment_status = 'completed'
                GROUP BY p.id
                ORDER BY quantity DESC
                LIMIT ?
            """, (f'-{days} days', limit))
            return [dict(row) for row in cursor.fetchall()]
    
    # Settings management methods
    def get_setting(self, key: str, default: Any = None) -> Any:
        """Get a setting value."""
        with self.get_connection() as conn:
            cursor = conn.execute("SELECT value, data_type FROM settings WHERE key = ?", (key,))
            row = cursor.fetchone()
            
            if not row:
                return default
            
            value = row['value']
            data_type = row['data_type']
            
            # Convert to appropriate type
            if data_type == 'integer':
                return int(value)
            elif data_type == 'float':
                return float(value)
            elif data_type == 'boolean':
                return value.lower() in ('true', '1', 'yes')
            elif data_type == 'json':
                return json.loads(value)
            else:
                return value
    
    def set_setting(self, key: str, value: Any, data_type: str = None):
        """Set a setting value."""
        if data_type is None:
            # Infer data type
            if isinstance(value, int):
                data_type = 'integer'
            elif isinstance(value, float):
                data_type = 'float'
            elif isinstance(value, bool):
                data_type = 'boolean'
                value = str(value).lower()
            elif isinstance(value, (dict, list)):
                data_type = 'json'
                value = json.dumps(value)
            else:
                data_type = 'string'
                value = str(value)
        
        with self.get_connection() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO settings (key, value, data_type, updated_at)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            """, (key, str(value), data_type))
    
    # Inventory management methods
    def add_inventory_transaction(self, product_id: int, transaction_type: str,
                                 quantity: float, unit_cost: float = None,
                                 reference_id: int = None, notes: str = "",
                                 created_by: int = None):
        """Add an inventory transaction."""
        total_cost = quantity * unit_cost if unit_cost else 0
        
        with self.get_connection() as conn:
            conn.execute("""
                INSERT INTO inventory_transactions
                (product_id, transaction_type, quantity, unit_cost, 
                 total_cost, reference_id, notes, created_by)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (product_id, transaction_type, quantity, unit_cost,
                  total_cost, reference_id, notes, created_by))
    
    def get_inventory_transactions(self, product_id: int = None,
                                  limit: int = 100) -> List[Dict]:
        """Get inventory transactions."""
        with self.get_connection() as conn:
            if product_id:
                cursor = conn.execute("""
                    SELECT it.*, p.name as product_name, u.username as user_name
                    FROM inventory_transactions it
                    JOIN products p ON it.product_id = p.id
                    LEFT JOIN users u ON it.created_by = u.id
                    WHERE it.product_id = ?
                    ORDER BY it.created_at DESC
                    LIMIT ?
                """, (product_id, limit))
            else:
                cursor = conn.execute("""
                    SELECT it.*, p.name as product_name, u.username as user_name
                    FROM inventory_transactions it
                    JOIN products p ON it.product_id = p.id
                    LEFT JOIN users u ON it.created_by = u.id
                    ORDER BY it.created_at DESC
                    LIMIT ?
                """, (limit,))
            return [dict(row) for row in cursor.fetchall()]
    
    # Report generation methods
    def get_sales_report(self, start_date: str, end_date: str) -> Dict:
        """Generate sales report for a date range."""
        with self.get_connection() as conn:
            # Sales summary
            cursor = conn.execute("""
                SELECT 
                    COUNT(*) as transaction_count,
                    SUM(total_amount) as total_sales,
                    SUM(tax_amount) as total_tax,
                    SUM(discount_amount) as total_discount,
                    AVG(total_amount) as average_sale
                FROM transactions
                WHERE DATE(created_at) BETWEEN ? AND ?
                AND payment_status = 'completed'
            """, (start_date, end_date))
            summary = dict(cursor.fetchone()) if cursor.fetchone() else {}
            
            # Sales by day
            cursor = conn.execute("""
                SELECT 
                    DATE(created_at) as date,
                    COUNT(*) as transaction_count,
                    SUM(total_amount) as daily_sales
                FROM transactions
                WHERE DATE(created_at) BETWEEN ? AND ?
                AND payment_status = 'completed'
                GROUP BY DATE(created_at)
                ORDER BY date
            """, (start_date, end_date))
            daily_sales = [dict(row) for row in cursor.fetchall()]
            
            # Sales by payment method
            cursor = conn.execute("""
                SELECT 
                    payment_method,
                    COUNT(*) as transaction_count,
                    SUM(total_amount) as amount
                FROM transactions
                WHERE DATE(created_at) BETWEEN ? AND ?
                AND payment_status = 'completed'
                GROUP BY payment_method
                ORDER BY amount DESC
            """, (start_date, end_date))
            payment_methods = [dict(row) for row in cursor.fetchall()]
            
            # Top products
            cursor = conn.execute("""
                SELECT 
                    p.name,
                    SUM(ti.quantity) as quantity_sold,
                    SUM(ti.total_price) as revenue
                FROM transaction_items ti
                JOIN transactions t ON ti.transaction_id = t.id
                JOIN products p ON ti.product_id = p.id
                WHERE DATE(t.created_at) BETWEEN ? AND ?
                AND t.payment_status = 'completed'
                GROUP BY p.id
                ORDER BY revenue DESC
                LIMIT 10
            """, (start_date, end_date))
            top_products = [dict(row) for row in cursor.fetchall()]
            
            return {
                'summary': summary,
                'daily_sales': daily_sales,
                'payment_methods': payment_methods,
                'top_products': top_products,
                'period': {
                    'start': start_date,
                    'end': end_date
                }
            }
    
    def export_data(self, table_name: str, format: str = 'json') -> str:
        """Export table data to JSON or CSV."""
        with self.get_connection() as conn:
            cursor = conn.execute(f"SELECT * FROM {table_name}")
            rows = [dict(row) for row in cursor.fetchall()]
            
            if format == 'json':
                return json.dumps(rows, indent=2, default=str)
            elif format == 'csv':
                import csv
                import io
                
                output = io.StringIO()
                if rows:
                    writer = csv.DictWriter(output, fieldnames=rows[0].keys())
                    writer.writeheader()
                    writer.writerows(rows)
                return output.getvalue()
            else:
                raise ValueError(f"Unsupported format: {format}")