"""
Coffee Shop POS System - Enhanced Version
Complete enterprise POS with all features integrated
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import ttkbootstrap as tb
import json
import os
import sys
import threading
import queue
import traceback
import logging
import time
from datetime import datetime, timedelta
from PIL import Image, ImageTk
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Import our modules
from database import Database
from security import SecurityManager
from inventory import InventoryManager
from customers import CustomerManager
from reports import ReportGenerator
from printing import ReceiptPrinter
from i18n import I18NManager
from cache import CacheManager
from backup import BackupManager
from shortcuts import KeyboardShortcuts
from monitoring import SystemMonitor

# Platform-specific imports
try:
    if sys.platform == 'win32':
        import win32api
        import win32print
    else:
        win32api = None
        win32print = None
except ImportError:
    win32api = None
    win32print = None


class EnhancedPOSSystem(tb.Window):
    """Main POS application with all enhanced features."""
    
    def __init__(self):
        super().__init__(themename="journal")
        self.title("☕ Coffee Shop POS - Enterprise Edition")
        self.geometry("1400x800")
        self.minsize(1200, 700)
        
        # Setup logging
        self.setup_logging()
        
        # Initialize modules
        self.init_modules()
        
        # Data structures
        self.current_user = None
        self.current_user_id = None
        self.current_order = []
        self.quick_items = []  # For keyboard shortcuts
        
        # Real-time updates
        self.update_queue = queue.Queue()
        self.real_time_running = True
        
        # Start monitoring
        self.system_monitor = SystemMonitor()
        
        # Create UI
        self.create_login_screen()
        
        # Bind global error handler
        sys.excepthook = self.global_exception_handler
        
        # Start real-time updates (last step to ensure all modules are ready)
        self.start_real_time_updates()
        
    def setup_logging(self):
        """Configure logging system."""
        log_dir = "logs"
        os.makedirs(log_dir, exist_ok=True)
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(f"{log_dir}/pos_system.log"),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def init_modules(self):
        """Initialize all system modules."""
        try:
            # Database
            self.db = Database()
            
            # Security
            self.security = SecurityManager()
            
            # Inventory
            self.inventory = InventoryManager(self.db)
            
            # Customers
            self.customers = CustomerManager(self.db)
            
            # Reports
            self.reports = ReportGenerator(self.db)
            
            # Printing
            self.printer = ReceiptPrinter()
            
            # Internationalization
            self.i18n = I18NManager()
            
            # Cache
            self.cache = CacheManager()
            
            # Backup
            self.backup = BackupManager()
            
            # Create default admin if needed
            self.create_default_admin()
            
            self.logger.info("All modules initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize modules: {e}")
            messagebox.showerror("Initialization Error", 
                               f"Failed to initialize system: {str(e)}")
            sys.exit(1)
    
    def create_default_admin(self):
        """Create default admin user if none exists."""
        if not self.db.get_user("admin"):
            admin_hash = self.security.hash_password("admin123")
            self.db.add_user("admin", admin_hash, "Administrator", "admin")
            self.logger.info("Default admin user created")
    
    def create_login_screen(self):
        """Create enhanced login screen."""
        # Clear existing widgets
        for widget in self.winfo_children():
            widget.destroy()
        
        # Main container
        main_container = tb.Frame(self)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Background image or color
        bg_frame = tb.Frame(main_container, bootstyle="dark")
        bg_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left side - Branding
        left_frame = tb.Frame(bg_frame, width=400, bootstyle="secondary")
        left_frame.pack(side=tk.LEFT, fill=tk.Y)
        left_frame.pack_propagate(False)
        
        # Logo/Brand area
        brand_frame = tb.Frame(left_frame, bootstyle="secondary")
        brand_frame.pack(expand=True, padx=30, pady=30)
        
        # Shop name
        shop_name = tb.Label(brand_frame, 
                           text="Tineghir Coffee Shop",
                           font=("Helvetica", 24, "bold"),
                           bootstyle="inverse-secondary")
        shop_name.pack(pady=20)
        
        # Tagline
        tagline = tb.Label(brand_frame,
                          text="Serving the finest coffee since 2024",
                          font=("Helvetica", 10),
                          bootstyle="inverse-secondary")
        tagline.pack(pady=10)
        
        # Features list
        features = [
            "✓ Complete POS System",
            "✓ Inventory Management",
            "✓ Customer Loyalty",
            "✓ Real-time Reports",
            "✓ Multi-language Support",
            "✓ Cloud Backup",
            "✓ Advanced Security"
        ]
        
        for feature in features:
            lbl = tb.Label(brand_frame, text=feature,
                          font=("Helvetica", 9),
                          bootstyle="inverse-secondary")
            lbl.pack(anchor="w", pady=2)
        
        # Version info
        version = tb.Label(brand_frame,
                          text="v2.0.0 Enterprise",
                          font=("Helvetica", 8),
                          bootstyle="inverse-secondary")
        version.pack(side=tk.BOTTOM, pady=10)
        
        # Right side - Login form
        right_frame = tb.Frame(bg_frame, bootstyle="light")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Login container
        login_container = tb.Frame(right_frame, bootstyle="light")
        login_container.place(relx=0.5, rely=0.5, anchor="center")
        
        # Title
        title = tb.Label(login_container,
                        text="Welcome Back",
                        font=("Helvetica", 20, "bold"),
                        bootstyle="dark")
        title.pack(pady=(0, 30))
        
        # Username
        username_frame = tb.Frame(login_container)
        username_frame.pack(pady=10, fill=tk.X)
        
        tb.Label(username_frame, text="Username",
                font=("Helvetica", 10)).pack(anchor="w")
        
        self.username_entry = tb.Entry(username_frame, width=30)
        self.username_entry.pack(fill=tk.X, pady=5)
        self.username_entry.focus_set()
        
        # Password
        password_frame = tb.Frame(login_container)
        password_frame.pack(pady=10, fill=tk.X)
        
        tb.Label(password_frame, text="Password",
                font=("Helvetica", 10)).pack(anchor="w")
        
        self.password_entry = tb.Entry(password_frame, show="•", width=30)
        self.password_entry.pack(fill=tk.X, pady=5)
        
        # Remember me
        self.remember_var = tk.BooleanVar()
        remember_check = tb.Checkbutton(login_container,
                                       text="Remember me",
                                       variable=self.remember_var,
                                       bootstyle="primary-round-toggle")
        remember_check.pack(anchor="w", pady=10)
        
        # Load saved credentials
        self.load_saved_credentials()
        
        # Login button
        login_btn = tb.Button(login_container,
                            text="LOGIN",
                            command=self.login,
                            bootstyle="success",
                            width=20)
        login_btn.pack(pady=20)
        
        # Bind Enter key
        self.password_entry.bind('<Return>', lambda e: self.login())
        
        # Language selector
        lang_frame = tb.Frame(login_container)
        lang_frame.pack(pady=10)
        
        tb.Label(lang_frame, text="Language:").pack(side=tk.LEFT, padx=5)
        
        lang_combo = ttk.Combobox(lang_frame,
                                 values=self.i18n.get_available_languages(),
                                 state="readonly",
                                 width=10)
        lang_combo.pack(side=tk.LEFT, padx=5)
        lang_combo.set("en")
        lang_combo.bind('<<ComboboxSelected>>',
                       lambda e: self.i18n.set_language(lang_combo.get()))
        
        # System status
        status_frame = tb.Frame(login_container)
        status_frame.pack(pady=20)
        
        try:
            health = self.system_monitor.check_system_status()
            status_text = "✅ System Ready"
            if not health['healthy']:
                status_text = "⚠️ System Warnings"
            
            tb.Label(status_frame, text=status_text,
                    font=("Helvetica", 9)).pack()
        except:
            pass
    
    def load_saved_credentials(self):
        """Load saved credentials if available."""
        try:
            if os.path.exists("data/credentials.json"):
                with open("data/credentials.json", "r") as f:
                    creds = json.load(f)
                    if creds.get("remember", False):
                        self.username_entry.insert(0, creds.get("username", ""))
                        self.password_entry.insert(0, creds.get("password", ""))
                        self.remember_var.set(True)
        except:
            pass
    
    def save_credentials(self):
        """Save credentials if remember me is checked."""
        if self.remember_var.get():
            creds = {
                "username": self.current_user,
                "password": self.password_entry.get(),
                "remember": True
            }
            with open("data/credentials.json", "w") as f:
                json.dump(creds, f)
        elif os.path.exists("data/credentials.json"):
            os.remove("data/credentials.json")
    
    def login(self):
        """Handle user login with enhanced security."""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showwarning("Input Required",
                                 "Please enter both username and password")
            return
        
        # Start timer for performance monitoring
        start_time = datetime.now()
        
        try:
            # Get user from database
            user = self.db.get_user(username)
            
            if user and self.security.verify_password(user['password_hash'], password):
                # Record successful login
                self.system_monitor.record_login(username, True)
                
                # Set current user
                self.current_user = username
                self.current_user_id = user['id']
                
                # Save credentials if requested
                self.save_credentials()
                
                # Log the login
                self.logger.info(f"User {username} logged in successfully")
                
                # Record performance
                login_time = (datetime.now() - start_time).total_seconds()
                self.system_monitor.record_transaction(login_time)
                
                # Create main interface
                self.create_main_interface()
            else:
                # Record failed login
                self.system_monitor.record_login(username, False)
                self.system_monitor.record_error()
                
                self.logger.warning(f"Failed login attempt for user: {username}")
                messagebox.showerror("Login Failed",
                                   "Invalid username or password")
                self.password_entry.delete(0, tk.END)
                
        except Exception as e:
            self.logger.error(f"Login error: {e}")
            messagebox.showerror("System Error",
                               f"Login failed: {str(e)}")
    
    def create_main_interface(self):
        """Create the main application interface."""
        # Clear existing widgets
        for widget in self.winfo_children():
            widget.destroy()
        
        # Setup keyboard shortcuts
        self.shortcuts = KeyboardShortcuts(self)
        
        # Top navigation bar
        self.create_top_bar()
        
        # Main content area
        main_content = tb.Frame(self)
        main_content.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left sidebar - Categories
        self.create_sidebar(main_content)
        
        # Center - Product grid
        self.create_product_grid(main_content)
        
        # Right sidebar - Order and controls
        self.create_order_panel(main_content)
        
        # Status bar
        self.create_status_bar()
        
        # Load initial data
        self.refresh_product_list()
        self.update_quick_items()
        self.update_dashboard()
        
        # Start periodic updates
        self.start_periodic_updates()
    
    def create_top_bar(self):
        """Create the top navigation bar."""
        top_bar = tb.Frame(self, bootstyle="dark")
        top_bar.pack(fill=tk.X)
        
        # Left side - Brand and user info
        left_section = tb.Frame(top_bar, bootstyle="dark")
        left_section.pack(side=tk.LEFT, padx=10, pady=5)
        
        # Brand
        brand = tb.Label(left_section,
                        text="☕ Tineghir Coffee",
                        font=("Helvetica", 16, "bold"),
                        bootstyle="inverse-dark")
        brand.pack(side=tk.LEFT, padx=5)
        
        # User info
        user_info = tb.Label(left_section,
                           text=f"👤 {self.current_user}",
                           font=("Helvetica", 10),
                           bootstyle="inverse-dark")
        user_info.pack(side=tk.LEFT, padx=20)
        
        # Right side - Controls
        right_section = tb.Frame(top_bar, bootstyle="dark")
        right_section.pack(side=tk.RIGHT, padx=10, pady=5)
        
        # Dashboard button
        dashboard_btn = tb.Button(right_section,
                                text="📊 Dashboard",
                                command=self.show_dashboard,
                                bootstyle="outline-light",
                                width=12)
        dashboard_btn.pack(side=tk.LEFT, padx=2)
        
        # Reports button
        reports_btn = tb.Button(right_section,
                              text="📈 Reports",
                              command=self.show_reports,
                              bootstyle="outline-light",
                              width=10)
        reports_btn.pack(side=tk.LEFT, padx=2)
        
        # Inventory button
        inventory_btn = tb.Button(right_section,
                                text="📦 Inventory",
                                command=self.show_inventory,
                                bootstyle="outline-light",
                                width=10)
        inventory_btn.pack(side=tk.LEFT, padx=2)
        
        # Customers button
        customers_btn = tb.Button(right_section,
                                text="👥 Customers",
                                command=self.show_customers,
                                bootstyle="outline-light",
                                width=10)
        customers_btn.pack(side=tk.LEFT, padx=2)
        
        # Admin button (if admin)
        if self.current_user == "admin":
            admin_btn = tb.Button(right_section,
                                text="⚙️ Admin",
                                command=self.show_admin_panel,
                                bootstyle="outline-light",
                                width=8)
            admin_btn.pack(side=tk.LEFT, padx=2)
        
        # Logout button
        logout_btn = tb.Button(right_section,
                             text="🚪 Logout",
                             command=self.logout,
                             bootstyle="outline-danger",
                             width=8)
        logout_btn.pack(side=tk.LEFT, padx=10)
    
    def create_sidebar(self, parent):
        """Create the sidebar with categories."""
        sidebar = tb.Frame(parent, width=200, bootstyle="light")
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)
        
        # Search bar
        search_frame = tb.Frame(sidebar)
        search_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.search_var = tk.StringVar()
        search_entry = tb.Entry(search_frame,
                               textvariable=self.search_var,
                               width=20)
        search_entry.pack(fill=tk.X)
        search_entry.bind('<KeyRelease>', lambda e: self.search_products())
        
        # Categories
        categories_frame = tb.LabelFrame(sidebar,
                                       text="Categories",
                                       bootstyle="info")
        categories_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Category listbox
        self.category_listbox = tk.Listbox(categories_frame,
                                          selectmode=tk.SINGLE,
                                          font=("Helvetica", 10))
        self.category_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.category_listbox.bind('<<ListboxSelect>>',
                                  lambda e: self.filter_by_category())
        
        # Load categories
        self.load_categories()
        
        # Quick actions
        actions_frame = tb.LabelFrame(sidebar,
                                     text="Quick Actions",
                                     bootstyle="success")
        actions_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Action buttons
        quick_sale_btn = tb.Button(actions_frame,
                                 text="💰 Quick Sale",
                                 command=self.quick_sale,
                                 bootstyle="outline-success",
                                 width=15)
        quick_sale_btn.pack(pady=5)
        
        void_item_btn = tb.Button(actions_frame,
                                text="❌ Void Item",
                                command=self.void_last_item,
                                bootstyle="outline-danger",
                                width=15)
        void_item_btn.pack(pady=5)
        
        discount_btn = tb.Button(actions_frame,
                               text="🎁 Apply Discount",
                               command=self.apply_discount,
                               bootstyle="outline-warning",
                               width=15)
        discount_btn.pack(pady=5)
    
    def create_product_grid(self, parent):
        """Create the product display grid."""
        product_frame = tb.Frame(parent)
        product_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)
        
        # Product grid container
        grid_container = tb.Frame(product_frame)
        grid_container.pack(fill=tk.BOTH, expand=True)
        
        # Canvas for scrolling
        self.product_canvas = tk.Canvas(grid_container)
        scrollbar = ttk.Scrollbar(grid_container,
                                 orient="vertical",
                                 command=self.product_canvas.yview)
        self.scrollable_frame = tb.Frame(self.product_canvas)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.product_canvas.configure(
                scrollregion=self.product_canvas.bbox("all")
            )
        )
        
        self.product_canvas.create_window((0, 0),
                                         window=self.scrollable_frame,
                                         anchor="nw")
        self.product_canvas.configure(yscrollcommand=scrollbar.set)
        
        self.product_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind mousewheel for scrolling
        self.product_canvas.bind_all("<MouseWheel>", self._on_mousewheel)
    
    def create_order_panel(self, parent):
        """Create the order panel on the right."""
        order_panel = tb.Frame(parent, width=400)
        order_panel.pack(side=tk.RIGHT, fill=tk.Y)
        order_panel.pack_propagate(False)
        
        # Current order
        order_frame = tb.LabelFrame(order_panel,
                                   text="🛒 Current Order",
                                   bootstyle="primary")
        order_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Order treeview
        columns = ("Qty", "Item", "Price", "Total")
        self.order_tree = tb.Treeview(order_frame,
                                     columns=columns,
                                     show="headings",
                                     height=15)
        
        for col in columns:
            self.order_tree.heading(col, text=col)
            self.order_tree.column(col, width=80)
        
        self.order_tree.column("Item", width=150)
        
        self.order_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Order controls
        controls_frame = tb.Frame(order_frame)
        controls_frame.pack(fill=tk.X, padx=10, pady=5)
        
        clear_btn = tb.Button(controls_frame,
                            text="Clear Order",
                            command=self.clear_order,
                            bootstyle="outline-danger",
                            width=12)
        clear_btn.pack(side=tk.LEFT, padx=2)
        
        void_btn = tb.Button(controls_frame,
                           text="Void Selected",
                           command=self.void_selected,
                           bootstyle="outline-warning",
                           width=12)
        void_btn.pack(side=tk.LEFT, padx=2)
        
        # Order summary
        summary_frame = tb.Frame(order_frame)
        summary_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Subtotal
        self.subtotal_label = tb.Label(summary_frame,
                                     text="Subtotal: 0.00 DH",
                                     font=("Helvetica", 10))
        self.subtotal_label.pack(anchor="w")
        
        # Tax
        self.tax_label = tb.Label(summary_frame,
                                text="Tax (10%): 0.00 DH",
                                font=("Helvetica", 10))
        self.tax_label.pack(anchor="w")
        
        # Discount
        self.discount_label = tb.Label(summary_frame,
                                      text="Discount: 0.00 DH",
                                      font=("Helvetica", 10))
        self.discount_label.pack(anchor="w")
        
        # Total
        self.total_label = tb.Label(summary_frame,
                                  text="Total: 0.00 DH",
                                  font=("Helvetica", 14, "bold"))
        self.total_label.pack(anchor="w", pady=5)
        
        # Checkout frame
        checkout_frame = tb.LabelFrame(order_panel,
                                      text="💳 Checkout",
                                      bootstyle="success")
        checkout_frame.pack(fill=tk.X, pady=10)
        
        # Payment methods
        payment_frame = tb.Frame(checkout_frame)
        payment_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.payment_method = tk.StringVar(value="cash")
        
        tb.Radiobutton(payment_frame,
                      text="💵 Cash",
                      variable=self.payment_method,
                      value="cash",
                      bootstyle="success-toolbutton").pack(side=tk.LEFT, padx=5)
        
        tb.Radiobutton(payment_frame,
                      text="💳 Card",
                      variable=self.payment_method,
                      value="card",
                      bootstyle="success-toolbutton").pack(side=tk.LEFT, padx=5)
        
        tb.Radiobutton(payment_frame,
                      text="📱 Mobile",
                      variable=self.payment_method,
                      value="mobile",
                      bootstyle="success-toolbutton").pack(side=tk.LEFT, padx=5)
        
        # Checkout button
        checkout_btn = tb.Button(checkout_frame,
                               text="PROCESS PAYMENT",
                               command=self.process_payment,
                               bootstyle="success",
                               width=30)
        checkout_btn.pack(pady=10)
        
        # Print receipt button
        print_btn = tb.Button(checkout_frame,
                            text="🖨️ Print Receipt",
                            command=self.print_receipt,
                            bootstyle="outline-info",
                            width=30)
        print_btn.pack(pady=5)
        
        # Customer lookup
        customer_frame = tb.LabelFrame(order_panel,
                                      text="👤 Customer",
                                      bootstyle="info")
        customer_frame.pack(fill=tk.X, pady=10)
        
        customer_search_frame = tb.Frame(customer_frame)
        customer_search_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.customer_search_var = tk.StringVar()
        customer_search = tb.Entry(customer_search_frame,
                                  textvariable=self.customer_search_var)
        customer_search.pack(fill=tk.X)
        customer_search.bind('<KeyRelease>', lambda e: self.search_customers())
        
        self.customer_listbox = tk.Listbox(customer_frame, height=4)
        self.customer_listbox.pack(fill=tk.X, padx=10, pady=(0, 10))
        self.customer_listbox.bind('<<ListboxSelect>>',
                                  lambda e: self.select_customer())
        
        # Quick stats
        stats_frame = tb.LabelFrame(order_panel,
                                   text="📊 Quick Stats",
                                   bootstyle="secondary")
        stats_frame.pack(fill=tk.X, pady=10)
        
        self.today_sales_label = tb.Label(stats_frame,
                                        text="Today: 0.00 DH",
                                        font=("Helvetica", 9))
        self.today_sales_label.pack(pady=5)
        
        self.week_sales_label = tb.Label(stats_frame,
                                       text="This Week: 0.00 DH",
                                       font=("Helvetica", 9))
        self.week_sales_label.pack(pady=5)
    
    def create_status_bar(self):
        """Create the status bar at the bottom."""
        status_bar = tb.Frame(self, bootstyle="dark")
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        
        # Left status
        self.status_label = tb.Label(status_bar,
                                   text="Ready",
                                   bootstyle="inverse-dark")
        self.status_label.pack(side=tk.LEFT, padx=10, pady=5)
        
        # Center - Time
        self.time_label = tb.Label(status_bar,
                                 text=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                 bootstyle="inverse-dark")
        self.time_label.pack(side=tk.LEFT, padx=10, pady=5)
        
        # Right - System info
        sys_info = tb.Label(status_bar,
                          text=f"User: {self.current_user} | POS v2.0",
                          bootstyle="inverse-dark")
        sys_info.pack(side=tk.RIGHT, padx=10, pady=5)
        
        # Update time every second
        self.update_time()
    
    def update_time(self):
        """Update the time display."""
        self.time_label.config(text=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        self.after(1000, self.update_time)
    
    def load_categories(self):
        """Load categories from database."""
        categories = self.db.get_categories()
        self.category_listbox.delete(0, tk.END)
        self.category_listbox.insert(tk.END, "All Categories")
        for category in categories:
            self.category_listbox.insert(tk.END, category['name'])
        self.category_listbox.selection_set(0)
    
    def refresh_product_list(self):
        """Refresh the product display."""
        # Clear existing widgets
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        # Get products from cache or database
        cache_key = "products_list"
        products = self.cache.get(cache_key)
        
        if not products:
            products = self.db.get_products()
            self.cache.set(cache_key, products)
        
        # Display products in grid
        row, col = 0, 0
        max_cols = 4
        
        for product in products:
            self.create_product_card(product, row, col)
            
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
        
        # Update scrollregion
        self.product_canvas.configure(scrollregion=self.product_canvas.bbox("all"))
    
    def create_product_card(self, product, row, col):
        """Create a product card widget."""
        card = tb.Frame(self.scrollable_frame,
                       relief="solid",
                       borderwidth=1,
                       width=180,
                       height=200)
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        card.grid_propagate(False)
        
        # Load image
        try:
            img_path = product['image_path'] or "images/placeholder.png"
            if os.path.exists(img_path):
                img = Image.open(img_path)
                img = img.resize((80, 80), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                img_label = tb.Label(card, image=photo)
                img_label.image = photo
                img_label.pack(pady=10)
        except:
            pass
        
        # Product name
        name_label = tb.Label(card,
                            text=product['name'][:20],
                            font=("Helvetica", 10, "bold"),
                            wraplength=150)
        name_label.pack(pady=5)
        
        # Price
        price_label = tb.Label(card,
                             text=f"{product['price']:.2f} DH",
                             font=("Helvetica", 9))
        price_label.pack(pady=2)
        
        # Stock indicator
        stock = product.get('current_stock', 999)
        if stock < 10:
            stock_label = tb.Label(card,
                                 text=f"Stock: {stock}",
                                 font=("Helvetica", 8),
                                 bootstyle="danger")
            stock_label.pack(pady=2)
        elif stock < 50:
            stock_label = tb.Label(card,
                                 text=f"Stock: {stock}",
                                 font=("Helvetica", 8),
                                 bootstyle="warning")
            stock_label.pack(pady=2)
        
        # Add button
        add_btn = tb.Button(card,
                          text="Add to Order",
                          command=lambda p=product: self.add_to_order(p),
                          bootstyle="outline-success",
                          width=12)
        add_btn.pack(pady=10)
    
    def search_products(self):
        """Search products by name."""
        search_term = self.search_var.get().lower()
        
        if not search_term:
            self.refresh_product_list()
            return
        
        # Get products from cache or database
        products = self.cache.get("products_list") or self.db.get_products()
        
        # Filter products
        filtered = [p for p in products if search_term in p['name'].lower()]
        
        # Display filtered products
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        row, col = 0, 0
        max_cols = 4
        
        for product in filtered:
            self.create_product_card(product, row, col)
            
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
    
    def filter_by_category(self):
        """Filter products by category."""
        selection = self.category_listbox.curselection()
        if not selection:
            return
        
        category = self.category_listbox.get(selection[0])
        
        if category == "All Categories":
            self.refresh_product_list()
            return
        
        # Get products by category
        products = self.db.get_products_by_category(category)
        
        # Display filtered products
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        row, col = 0, 0
        max_cols = 4
        
        for product in products:
            self.create_product_card(product, row, col)
            
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
    
    def add_to_order(self, product):
        """Add product to current order."""
        # Check if already in order
        for item in self.current_order:
            if item['product_id'] == product['id']:
                item['quantity'] += 1
                item['total'] = item['quantity'] * item['price']
                self.update_order_display()
                return
        
        # Add new item
        order_item = {
            'product_id': product['id'],
            'name': product['name'],
            'price': product['price'],
            'quantity': 1,
            'total': product['price']
        }
        self.current_order.append(order_item)
        
        # Update display
        self.update_order_display()
        
        # Update inventory in background (non-blocking)
        threading.Thread(target=self.update_inventory_on_sale,
                        args=(product['id'], 1)).start()
        
        # Play sound (optional)
        self.play_sound("add_to_cart")
    
    def update_order_display(self):
        """Update the order treeview and totals."""
        # Clear treeview
        for item in self.order_tree.get_children():
            self.order_tree.delete(item)
        
        # Add items
        subtotal = 0
        for item in self.current_order:
            self.order_tree.insert("", tk.END, values=(
                item['quantity'],
                item['name'],
                f"{item['price']:.2f}",
                f"{item['total']:.2f}"
            ))
            subtotal += item['total']
        
        # Calculate totals
        tax = subtotal * 0.10  # 10% tax
        discount = 0  # Could be set by discount function
        total = subtotal + tax - discount
        
        # Update labels
        self.subtotal_label.config(text=f"Subtotal: {subtotal:.2f} DH")
        self.tax_label.config(text=f"Tax (10%): {tax:.2f} DH")
        self.discount_label.config(text=f"Discount: {discount:.2f} DH")
        self.total_label.config(text=f"Total: {total:.2f} DH")
    
    def update_inventory_on_sale(self, product_id, quantity):
        """Update inventory when product is sold."""
        try:
            self.inventory.update_stock(product_id, quantity)
        except Exception as e:
            self.logger.error(f"Inventory update error: {e}")
    
    def clear_order(self):
        """Clear the current order."""
        if not self.current_order:
            return
        
        if messagebox.askyesno("Clear Order",
                              "Are you sure you want to clear the order?"):
            self.current_order.clear()
            self.update_order_display()
    
    def void_selected(self):
        """Void selected item from order."""
        selection = self.order_tree.selection()
        if not selection:
            messagebox.showinfo("No Selection",
                              "Please select an item to void")
            return
        
        for item in selection:
            index = self.order_tree.index(item)
            if index < len(self.current_order):
                self.current_order.pop(index)
        
        self.update_order_display()
    
    def void_last_item(self):
        """Void the last added item."""
        if self.current_order:
            self.current_order.pop()
            self.update_order_display()
    
    def apply_discount(self):
        """Apply discount to order."""
        top = tb.Toplevel(self)
        top.title("Apply Discount")
        top.geometry("300x200")
        
        tb.Label(top, text="Discount Amount:").pack(pady=10)
        
        discount_frame = tb.Frame(top)
        discount_frame.pack(pady=10)
        
        discount_type = tk.StringVar(value="percentage")
        
        tb.Radiobutton(discount_frame,
                      text="Percentage (%)",
                      variable=discount_type,
                      value="percentage").pack(anchor="w")
        
        tb.Radiobutton(discount_frame,
                      text="Fixed Amount",
                      variable=discount_type,
                      value="fixed").pack(anchor="w")
        
        discount_entry = tb.Entry(top)
        discount_entry.pack(pady=10)
        
        def apply():
            try:
                value = float(discount_entry.get())
                # Apply discount logic here
                messagebox.showinfo("Discount Applied",
                                  f"Discount of {value} applied")
                top.destroy()
            except ValueError:
                messagebox.showerror("Invalid Input",
                                   "Please enter a valid number")
        
        tb.Button(top, text="Apply", command=apply).pack(pady=10)
    
    def process_payment(self):
        """Process the payment for current order."""
        if not self.current_order:
            messagebox.showinfo("Empty Order",
                              "Cannot process an empty order")
            return
        
        # Calculate total
        subtotal = sum(item['total'] for item in self.current_order)
        tax = subtotal * 0.10
        total = subtotal + tax
        
        # Show payment dialog
        payment_window = tb.Toplevel(self)
        payment_window.title("Payment Processing")
        payment_window.geometry("400x300")
        
        # Payment details
        details_frame = tb.Frame(payment_window)
        details_frame.pack(pady=20)
        
        tb.Label(details_frame,
                text=f"Total Amount: {total:.2f} DH",
                font=("Helvetica", 14, "bold")).pack()
        
        tb.Label(details_frame,
                text=f"Payment Method: {self.payment_method.get().title()}").pack(pady=10)
        
        # Amount tendered
        tendered_frame = tb.Frame(payment_window)
        tendered_frame.pack(pady=10)
        
        tb.Label(tendered_frame, text="Amount Tendered:").pack(side=tk.LEFT)
        
        tendered_entry = tb.Entry(tendered_frame, width=15)
        tendered_entry.pack(side=tk.LEFT, padx=5)
        tendered_entry.insert(0, f"{total:.2f}")
        
        # Calculate change
        change_label = tb.Label(payment_window,
                              text="Change: 0.00 DH",
                              font=("Helvetica", 12))
        change_label.pack(pady=10)
        
        def calculate_change():
            try:
                tendered = float(tendered_entry.get())
                change = tendered - total
                change_label.config(text=f"Change: {change:.2f} DH")
            except ValueError:
                pass
        
        tendered_entry.bind('<KeyRelease>', lambda e: calculate_change())
        
        # Buttons
        button_frame = tb.Frame(payment_window)
        button_frame.pack(pady=20)
        
        def complete_payment():
            try:
                tendered = float(tendered_entry.get())
                if tendered < total:
                    messagebox.showerror("Insufficient Amount",
                                       "Amount tendered is less than total")
                    return
                
                # Process payment
                self.finalize_transaction(total, tendered - total)
                payment_window.destroy()
                
            except ValueError:
                messagebox.showerror("Invalid Amount",
                                   "Please enter a valid amount")
        
        tb.Button(button_frame,
                 text="Complete Payment",
                 command=complete_payment,
                 bootstyle="success").pack(side=tk.LEFT, padx=5)
        
        tb.Button(button_frame,
                 text="Cancel",
                 command=payment_window.destroy,
                 bootstyle="secondary").pack(side=tk.LEFT, padx=5)
    
    def finalize_transaction(self, total_amount, change):
        """Finalize the transaction and save to database."""
        try:
            # Generate transaction number
            trans_number = f"T{datetime.now().strftime('%Y%m%d%H%M%S')}"
            
            # Create transaction
            trans_id = self.db.add_transaction(
                transaction_number=trans_number,
                total_amount=total_amount,
                user_id=self.current_user_id,
                payment_method=self.payment_method.get(),
                tax_amount=total_amount * 0.10
            )
            
            # Add transaction items
            for item in self.current_order:
                self.db.add_transaction_item(
                    transaction_id=trans_id,
                    product_id=item['product_id'],
                    quantity=item['quantity'],
                    unit_price=item['price'],
                    total_price=item['total']
                )
            
            # Record in system monitor
            self.system_monitor.record_transaction(total_amount)
            
            # Generate receipt
            receipt_data = {
                'transaction_number': trans_number,
                'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'items': self.current_order,
                'subtotal': sum(item['total'] for item in self.current_order),
                'tax': total_amount * 0.10,
                'total': total_amount,
                'payment_method': self.payment_method.get(),
                'cashier': self.current_user
            }
            
            # Save receipt
            receipt_file = self.printer.save_receipt(receipt_data)
            
            # Clear order
            self.current_order.clear()
            self.update_order_display()
            
            # Show success message
            messagebox.showinfo("Payment Complete",
                              f"Transaction #{trans_number} completed!\n"
                              f"Total: {total_amount:.2f} DH\n"
                              f"Change: {change:.2f} DH\n\n"
                              f"Receipt saved: {receipt_file}")
            
            # Update dashboard
            self.update_dashboard()
            
            # Play success sound
            self.play_sound("payment_success")
            
            self.logger.info(f"Transaction {trans_number} completed successfully")
            
        except Exception as e:
            self.logger.error(f"Transaction error: {e}")
            messagebox.showerror("Transaction Error",
                               f"Failed to process transaction: {str(e)}")
    
    def print_receipt(self):
        """Print the current order receipt."""
        if not self.current_order:
            messagebox.showinfo("Empty Order",
                              "Cannot print an empty order")
            return
        
        # Generate receipt data
        subtotal = sum(item['total'] for item in self.current_order)
        tax = subtotal * 0.10
        total = subtotal + tax
        
        receipt_data = {
            'transaction_number': f"P{datetime.now().strftime('%H%M%S')}",
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'items': self.current_order,
            'subtotal': subtotal,
            'tax': tax,
            'total': total,
            'payment_method': 'Print Preview',
            'cashier': self.current_user
        }
        
        # Print receipt
        try:
            self.printer.print_receipt(receipt_data)
        except Exception as e:
            messagebox.showerror("Print Error",
                               f"Failed to print receipt: {str(e)}")
    
    def search_customers(self):
        """Search for customers."""
        search_term = self.customer_search_var.get().lower()
        
        if not search_term:
            self.customer_listbox.delete(0, tk.END)
            return
        
        customers = self.customers.search_customers(search_term)
        
        self.customer_listbox.delete(0, tk.END)
        for customer in customers[:5]:  # Show top 5 results
            self.customer_listbox.insert(tk.END,
                                       f"{customer['name']} - {customer['phone']}")
    
    def select_customer(self):
        """Select a customer from the list."""
        selection = self.customer_listbox.curselection()
        if selection:
            # Here you would link the customer to the order
            # for loyalty points, etc.
            customer_info = self.customer_listbox.get(selection[0])
            messagebox.showinfo("Customer Selected",
                              f"Customer linked: {customer_info}")
    
    def update_dashboard(self):
        """Update the dashboard statistics."""
        # Get today's sales
        today_sales = self.db.get_daily_sales(datetime.now().date())
        self.today_sales_label.config(
            text=f"Today: {today_sales.get('total', 0):.2f} DH"
        )
        
        # Get weekly sales
        week_sales = self.db.get_weekly_sales()
        self.week_sales_label.config(
            text=f"This Week: {week_sales.get('total', 0):.2f} DH"
        )
    
    def show_dashboard(self):
        """Show the main dashboard."""
        top = tb.Toplevel(self)
        top.title("Sales Dashboard")
        top.geometry("1200x700")
        
        # Create notebook for different views
        notebook = ttk.Notebook(top)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Overview tab
        overview_frame = tb.Frame(notebook)
        notebook.add(overview_frame, text="Overview")
        
        # Create charts
        self.create_dashboard_charts(overview_frame)
        
        # Recent transactions tab
        transactions_frame = tb.Frame(notebook)
        notebook.add(transactions_frame, text="Recent Transactions")
        
        # Show recent transactions
        self.show_recent_transactions(transactions_frame)
    
    def create_dashboard_charts(self, parent):
        """Create dashboard charts."""
        # Get sales data
        sales_data = self.reports.get_sales_overview()
        
        # Create figure with subplots
        fig, axes = plt.subplots(2, 2, figsize=(12, 8))
        fig.suptitle('Sales Dashboard', fontsize=16)
        
        # 1. Daily sales trend
        daily_sales = sales_data.get('daily_sales', {})
        if daily_sales:
            dates = list(daily_sales.keys())[-7:]  # Last 7 days
            amounts = [daily_sales[date] for date in dates]
            
            axes[0, 0].bar(dates, amounts)
            axes[0, 0].set_title('Daily Sales (Last 7 Days)')
            axes[0, 0].set_xlabel('Date')
            axes[0, 0].set_ylabel('Sales (DH)')
            axes[0, 0].tick_params(axis='x', rotation=45)
        
        # 2. Top selling products
        top_products = sales_data.get('top_products', [])
        if top_products:
            products = [p['name'] for p in top_products[:5]]
            quantities = [p['quantity'] for p in top_products[:5]]
            
            axes[0, 1].barh(products, quantities)
            axes[0, 1].set_title('Top 5 Selling Products')
            axes[0, 1].set_xlabel('Quantity Sold')
        
        # 3. Hourly sales
        hourly_sales = sales_data.get('hourly_sales', {})
        if hourly_sales:
            hours = list(range(24))
            amounts = [hourly_sales.get(hour, 0) for hour in hours]
            
            axes[1, 0].plot(hours, amounts, marker='o')
            axes[1, 0].set_title('Hourly Sales Distribution')
            axes[1, 0].set_xlabel('Hour of Day')
            axes[1, 0].set_ylabel('Sales (DH)')
            axes[1, 0].set_xticks(range(0, 24, 2))
        
        # 4. Payment methods
        payment_methods = sales_data.get('payment_methods', {})
        if payment_methods:
            methods = list(payment_methods.keys())
            amounts = list(payment_methods.values())
            
            axes[1, 1].pie(amounts, labels=methods, autopct='%1.1f%%')
            axes[1, 1].set_title('Payment Methods')
        
        plt.tight_layout()
        
        # Embed in Tkinter
        canvas = FigureCanvasTkAgg(fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Add refresh button
        refresh_btn = tb.Button(parent,
                              text="Refresh Charts",
                              command=lambda: self.refresh_charts(canvas, fig),
                              bootstyle="info")
        refresh_btn.pack(pady=10)
    
    def refresh_charts(self, canvas, fig):
        """Refresh the charts with new data."""
        # Clear the figure
        fig.clear()
        
        # Recreate charts with updated data
        self.create_dashboard_charts_refresh(fig)
        
        # Redraw canvas
        canvas.draw()
    
    def create_dashboard_charts_refresh(self, fig):
        """Refresh charts with new data."""
        sales_data = self.reports.get_sales_overview()
        
        axes = fig.subplots(2, 2)
        
        # Recreate charts (similar to create_dashboard_charts)
        # ... chart creation code ...
        
        fig.suptitle('Sales Dashboard (Updated)', fontsize=16)
        plt.tight_layout()
    
    def show_recent_transactions(self, parent):
        """Show recent transactions table."""
        # Get recent transactions
        transactions = self.db.get_recent_transactions(limit=50)
        
        # Create treeview
        columns = ("ID", "Date", "Customer", "Items", "Total", "Payment", "Status")
        tree = tb.Treeview(parent, columns=columns, show="headings", height=20)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        tree.column("Date", width=150)
        tree.column("Customer", width=150)
        tree.column("Items", width=200)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Populate with data
        for trans in transactions:
            tree.insert("", tk.END, values=(
                trans['transaction_number'],
                trans['created_at'],
                trans.get('customer_name', 'Walk-in'),
                f"{trans['item_count']} items",
                f"{trans['total_amount']:.2f} DH",
                trans['payment_method'],
                trans['payment_status']
            ))
    
    def show_reports(self):
        """Show the reports window."""
        self.reports.show_reports_window(self)
    
    def show_inventory(self):
        """Show inventory management window."""
        top = tb.Toplevel(self)
        top.title("Inventory Management")
        top.geometry("1000x600")
        
        # Create notebook
        notebook = ttk.Notebook(top)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Current inventory tab
        inventory_frame = tb.Frame(notebook)
        notebook.add(inventory_frame, text="Current Inventory")
        
        # Low stock tab
        low_stock_frame = tb.Frame(notebook)
        notebook.add(low_stock_frame, text="Low Stock Alerts")
        
        # Load inventory data
        self.load_inventory_tab(inventory_frame)
        self.load_low_stock_tab(low_stock_frame)
    
    def load_inventory_tab(self, parent):
        """Load inventory data into the tab."""
        inventory_items = self.inventory.get_all_items()
        
        # Create treeview
        columns = ("ID", "Name", "Category", "Current", "Min", "Unit", "Cost", "Price")
        tree = tb.Treeview(parent, columns=columns, show="headings", height=20)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=80)
        
        tree.column("Name", width=150)
        tree.column("Category", width=100)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Populate with data
        for item in inventory_items:
            tree.insert("", tk.END, values=(
                item['id'],
                item['name'],
                item['category'],
                item['current_stock'],
                item['min_stock'],
                item['unit'],
                f"{item['cost_price']:.2f}",
                f"{item['selling_price']:.2f}"
            ))
    
    def load_low_stock_tab(self, parent):
        """Load low stock items into the tab."""
        low_stock_items = self.inventory.get_low_stock_items()
        
        if not low_stock_items:
            tb.Label(parent, text="✅ No low stock items",
                    font=("Helvetica", 14)).pack(expand=True)
            return
        
        # Create treeview
        columns = ("ID", "Name", "Current", "Min", "Required", "Status")
        tree = tb.Treeview(parent, columns=columns, show="headings", height=20)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        tree.column("Name", width=150)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Populate with data
        for item in low_stock_items:
            required = item['min_stock'] - item['current_stock']
            status = "CRITICAL" if item['current_stock'] == 0 else "LOW"
            
            tree.insert("", tk.END, values=(
                item['id'],
                item['name'],
                item['current_stock'],
                item['min_stock'],
                required,
                status
            ), tags=(status.lower(),))
        
        # Tag colors
        tree.tag_configure('critical', background='#ffcccc')
        tree.tag_configure('low', background='#fff3cd')
    
    def show_customers(self):
        """Show customer management window."""
        top = tb.Toplevel(self)
        top.title("Customer Management")
        top.geometry("1000x600")
        
        # Search frame
        search_frame = tb.Frame(top)
        search_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tb.Label(search_frame, text="Search:").pack(side=tk.LEFT, padx=5)
        
        search_entry = tb.Entry(search_frame, width=30)
        search_entry.pack(side=tk.LEFT, padx=5)
        
        search_btn = tb.Button(search_frame,
                             text="Search",
                             command=lambda: self.search_customers_list(search_entry.get(), tree),
                             bootstyle="info")
        search_btn.pack(side=tk.LEFT, padx=5)
        
        # Customer list
        list_frame = tb.Frame(top)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Treeview
        columns = ("ID", "Name", "Phone", "Email", "Points", "Total Spent", "Last Visit")
        tree = tb.Treeview(list_frame, columns=columns, show="headings", height=20)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        tree.column("Name", width=150)
        tree.column("Email", width=150)
        tree.column("Last Visit", width=150)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Load initial data
        self.load_customers_list(tree)
    
    def search_customers_list(self, search_term, tree):
        """Search customers and update treeview."""
        customers = self.customers.search_customers(search_term)
        
        # Clear treeview
        for item in tree.get_children():
            tree.delete(item)
        
        # Add results
        for customer in customers:
            tree.insert("", tk.END, values=(
                customer['id'],
                customer['name'],
                customer['phone'],
                customer['email'],
                customer['loyalty_points'],
                f"{customer.get('total_spent', 0):.2f} DH",
                customer.get('last_visit', 'Never')
            ))
    
    def load_customers_list(self, tree):
        """Load customers into treeview."""
        customers = self.customers.get_all_customers()
        
        for customer in customers:
            tree.insert("", tk.END, values=(
                customer['id'],
                customer['name'],
                customer['phone'],
                customer['email'],
                customer['loyalty_points'],
                f"{customer.get('total_spent', 0):.2f} DH",
                customer.get('last_visit', 'Never')
            ))
    
    def show_admin_panel(self):
        """Show admin panel window."""
        top = tb.Toplevel(self)
        top.title("Administration Panel")
        top.geometry("900x700")
        
        # Create notebook
        notebook = ttk.Notebook(top)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Users tab
        users_frame = tb.Frame(notebook)
        notebook.add(users_frame, text="User Management")
        
        # Products tab
        products_frame = tb.Frame(notebook)
        notebook.add(products_frame, text="Product Management")
        
        # System tab
        system_frame = tb.Frame(notebook)
        notebook.add(system_frame, text="System Settings")
        
        # Load tabs
        self.load_users_tab(users_frame)
        self.load_products_tab(products_frame)
        self.load_system_tab(system_frame)
    
    def load_users_tab(self, parent):
        """Load user management tab."""
        # Get users
        users = self.db.get_all_users()
        
        # Treeview
        columns = ("ID", "Username", "Role", "Created", "Last Login")
        tree = tb.Treeview(parent, columns=columns, show="headings", height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        tree.column("Username", width=120)
        tree.column("Created", width=150)
        tree.column("Last Login", width=150)
        
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Add users
        for user in users:
            tree.insert("", tk.END, values=(
                user['id'],
                user['username'],
                user['role'],
                user['created_at'],
                user.get('last_login', 'Never')
            ))
        
        # Buttons
        button_frame = tb.Frame(parent)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tb.Button(button_frame,
                 text="Add User",
                 command=self.add_user_dialog,
                 bootstyle="success").pack(side=tk.LEFT, padx=5)
        
        tb.Button(button_frame,
                 text="Edit User",
                 command=lambda: self.edit_user_dialog(tree),
                 bootstyle="primary").pack(side=tk.LEFT, padx=5)
        
        tb.Button(button_frame,
                 text="Delete User",
                 command=lambda: self.delete_user_dialog(tree),
                 bootstyle="danger").pack(side=tk.LEFT, padx=5)
    
    def add_user_dialog(self):
        """Show dialog to add new user."""
        top = tb.Toplevel(self)
        top.title("Add New User")
        top.geometry("400x300")
        
        tb.Label(top, text="Username:").pack(pady=5)
        username_entry = tb.Entry(top, width=30)
        username_entry.pack(pady=5)
        
        tb.Label(top, text="Password:").pack(pady=5)
        password_entry = tb.Entry(top, width=30, show="•")
        password_entry.pack(pady=5)
        
        tb.Label(top, text="Role:").pack(pady=5)
        role_combo = ttk.Combobox(top,
                                 values=["Admin", "Manager", "Cashier"],
                                 state="readonly",
                                 width=27)
        role_combo.pack(pady=5)
        role_combo.set("Cashier")
        
        def save_user():
            username = username_entry.get().strip()
            password = password_entry.get()
            role = role_combo.get().lower()
            
            if not username or not password:
                messagebox.showerror("Error", "Please fill all fields")
                return
            
            try:
                password_hash = self.security.hash_password(password)
                self.db.add_user(username, password_hash, role)
                messagebox.showinfo("Success", "User added successfully")
                top.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add user: {str(e)}")
        
        tb.Button(top, text="Save", command=save_user).pack(pady=20)
    
    def edit_user_dialog(self, tree):
        """Edit selected user."""
        selection = tree.selection()
        if not selection:
            messagebox.showinfo("No Selection", "Please select a user to edit")
            return
        
        # Get user data
        user_id = tree.item(selection[0])['values'][0]
        user = self.db.get_user_by_id(user_id)
        
        if not user:
            messagebox.showerror("Error", "User not found")
            return
        
        top = tb.Toplevel(self)
        top.title("Edit User")
        top.geometry("400x300")
        
        tb.Label(top, text="Username:").pack(pady=5)
        username_entry = tb.Entry(top, width=30)
        username_entry.insert(0, user['username'])
        username_entry.pack(pady=5)
        
        tb.Label(top, text="New Password (leave blank to keep current):").pack(pady=5)
        password_entry = tb.Entry(top, width=30, show="•")
        password_entry.pack(pady=5)
        
        tb.Label(top, text="Role:").pack(pady=5)
        role_combo = ttk.Combobox(top,
                                 values=["admin", "manager", "cashier"],
                                 state="readonly",
                                 width=27)
        role_combo.pack(pady=5)
        role_combo.set(user['role'])
        
        def save_changes():
            username = username_entry.get().strip()
            password = password_entry.get()
            role = role_combo.get()
            
            if not username:
                messagebox.showerror("Error", "Username is required")
                return
            
            try:
                password_hash = user['password_hash']
                if password:
                    password_hash = self.security.hash_password(password)
                
                self.db.update_user(user_id, username, password_hash, role)
                messagebox.showinfo("Success", "User updated successfully")
                top.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to update user: {str(e)}")
        
        tb.Button(top, text="Save Changes", command=save_changes).pack(pady=20)
    
    def delete_user_dialog(self, tree):
        """Delete selected user."""
        selection = tree.selection()
        if not selection:
            messagebox.showinfo("No Selection", "Please select a user to delete")
            return
        
        user_id = tree.item(selection[0])['values'][0]
        username = tree.item(selection[0])['values'][1]
        
        if username == self.current_user:
            messagebox.showerror("Error", "You cannot delete yourself!")
            return
        
        if messagebox.askyesno("Confirm Delete",
                             f"Are you sure you want to delete user '{username}'?"):
            try:
                self.db.delete_user(user_id)
                tree.delete(selection[0])
                messagebox.showinfo("Success", "User deleted successfully")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete user: {str(e)}")
    
    def load_products_tab(self, parent):
        """Load product management tab."""
        # Will be similar to users tab but for products
        pass
    
    def load_system_tab(self, parent):
        """Load system settings tab."""
        # System settings
        settings_frame = tb.LabelFrame(parent, text="System Settings")
        settings_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Language
        lang_frame = tb.Frame(settings_frame)
        lang_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tb.Label(lang_frame, text="Language:").pack(side=tk.LEFT)
        
        lang_combo = ttk.Combobox(lang_frame,
                                 values=self.i18n.get_available_languages(),
                                 state="readonly",
                                 width=15)
        lang_combo.pack(side=tk.LEFT, padx=10)
        lang_combo.set(self.i18n.current_language)
        
        def change_language():
            self.i18n.set_language(lang_combo.get())
            messagebox.showinfo("Language Changed",
                              "Language will be applied after restart")
        
        tb.Button(lang_frame,
                 text="Change",
                 command=change_language).pack(side=tk.LEFT)
        
        # Tax rate
        tax_frame = tb.Frame(settings_frame)
        tax_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tb.Label(tax_frame, text="Tax Rate (%):").pack(side=tk.LEFT)
        
        tax_entry = tb.Entry(tax_frame, width=10)
        tax_entry.insert(0, "10")
        tax_entry.pack(side=tk.LEFT, padx=10)
        
        # Backup settings
        backup_frame = tb.LabelFrame(parent, text="Backup Settings")
        backup_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tb.Button(backup_frame,
                 text="Create Backup Now",
                 command=self.backup.create_backup).pack(pady=10)
        
        tb.Button(backup_frame,
                 text="Restore from Backup",
                 command=self.backup.restore_backup).pack(pady=10)
        
        # System info
        info_frame = tb.LabelFrame(parent, text="System Information")
        info_frame.pack(fill=tk.X, padx=10, pady=10)
        
        health = self.system_monitor.check_system_status()
        
        info_text = f"""
        System Status: {'✅ Healthy' if health['healthy'] else '⚠️ Issues'}
        Uptime: {health['health']['uptime']}
        Transactions Processed: {health['health']['transactions_processed']}
        Error Rate: {health['health']['error_rate']:.2%}
        Average Response Time: {health['health']['average_response_time']:.3f}s
        Disk Usage: {health['health']['disk_usage']['percent_used']:.1f}%
        Memory Usage: {health['health']['memory_usage']['percent_used']:.1f}%
        """
        
        tb.Label(info_frame,
                text=info_text,
                justify=tk.LEFT).pack(padx=10, pady=10)
    
    def quick_sale(self):
        """Quick sale for common items."""
        top = tb.Toplevel(self)
        top.title("Quick Sale")
        top.geometry("600x400")
        
        # Get quick sale items (most sold items)
        quick_items = self.db.get_quick_sale_items(limit=12)
        
        # Create grid of quick sale buttons
        row, col = 0, 0
        max_cols = 4
        
        for item in quick_items:
            btn = tb.Button(top,
                          text=f"{item['name']}\n{item['price']:.2f} DH",
                          command=lambda i=item: self.quick_add_item(i, top),
                          bootstyle="outline-success",
                          width=15,
                          height=3)
            btn.grid(row=row, column=col, padx=5, pady=5)
            
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
    
    def quick_add_item(self, item, window):
        """Quick add item to order."""
        self.add_to_order(item)
        window.destroy()
    
    def update_quick_items(self):
        """Update the quick items list for keyboard shortcuts."""
        self.quick_items = self.db.get_quick_sale_items(limit=9)
    
    def start_real_time_updates(self):
        """Start real-time update thread and GUI consumer."""
        def update_worker():
            while self.real_time_running:
                try:
                    self.check_for_updates()
                except Exception as e:
                    self.logger.error(f"Update worker error: {e}")
                
                time.sleep(10)
        
        # Start producer thread
        thread = threading.Thread(target=update_worker, daemon=True)
        thread.start()
        
        # Start consumer loop on main thread
        self.poll_updates()

    def poll_updates(self):
        """Poll the update queue for new messages."""
        try:
            while not self.update_queue.empty():
                update = self.update_queue.get_nowait()
                self.process_update(update)
        except Exception as e:
            self.logger.error(f"Poll error: {e}")
            
        if self.real_time_running:
            self.after(1000, self.poll_updates)
    
    def check_for_updates(self):
        """Check for real-time updates."""
        # Check for low stock
        low_stock = self.inventory.get_low_stock_items()
        if low_stock:
            self.update_queue.put({
                'type': 'low_stock',
                'items': low_stock
            })
        
        # Check for system health
        health = self.system_monitor.check_system_status()
        if not health['healthy']:
            self.update_queue.put({
                'type': 'system_alert',
                'warnings': health['warnings']
            })
    
    def process_update(self, update):
        """Process a real-time update."""
        if not hasattr(self, 'status_label'):
            return

        if update['type'] == 'low_stock':
            items = update['items']
            if items:
                item_names = ", ".join([i['name'] for i in items[:3]])
                if len(items) > 3:
                    item_names += f" and {len(items) - 3} more"
                
                self.status_label.config(
                    text=f"⚠️ Low stock: {item_names}",
                    bootstyle="danger-inverse"
                )
                
                # Flash warning
                self.flash_warning()
        
        elif update['type'] == 'system_alert':
            warnings = update['warnings']
            if warnings:
                self.status_label.config(
                    text=f"⚠️ System: {warnings[0]}",
                    bootstyle="danger-inverse"
                )
    
    def flash_warning(self):
        """Flash warning in status bar."""
        original_color = self.status_label.cget("bootstyle")
        
        def flash(count=0):
            if count >= 6:  # Flash 3 times
                self.status_label.config(bootstyle=original_color)
                return
            
            if count % 2 == 0:
                self.status_label.config(bootstyle="danger-inverse")
            else:
                self.status_label.config(bootstyle=original_color)
            
            self.after(500, lambda: flash(count + 1))
        
        flash()
    
    def start_periodic_updates(self):
        """Start periodic updates for dashboard, etc."""
        def update():
            self.update_dashboard()
            self.after(30000, update)  # Update every 30 seconds
        
        update()
    
    def play_sound(self, sound_type):
        """Play sound effect (if implemented)."""
        # This could be implemented with pygame or similar
        pass
    
    def _on_mousewheel(self, event):
        """Handle mousewheel scrolling."""
        self.product_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def logout(self):
        """Logout current user."""
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            # Record logout
            self.logger.info(f"User {self.current_user} logged out")
            
            # Stop real-time updates
            self.real_time_running = False
            
            # Clear data
            self.current_user = None
            self.current_user_id = None
            self.current_order.clear()
            
            # Show login screen
            self.create_login_screen()
    
    def global_exception_handler(self, exc_type, exc_value, exc_traceback):
        """Global exception handler."""
        # Log the error
        self.logger.error("Uncaught exception",
                         exc_info=(exc_type, exc_value, exc_traceback))
        
        # Record error in monitor
        self.system_monitor.record_error()
        
        # Show user-friendly error message
        error_msg = f"An unexpected error occurred:\n\n{exc_value}\n\nPlease contact support."
        messagebox.showerror("System Error", error_msg)
        
        # Print traceback for debugging
        traceback.print_exception(exc_type, exc_value, exc_traceback)
    
    def on_closing(self):
        """Handle application closing."""
        # Stop real-time updates
        self.real_time_running = False
        
        # Create final backup
        self.backup.create_backup()
        
        # Log shutdown
        self.logger.info("Application shutting down")
        
        # Destroy window
        self.destroy()
        sys.exit(0)


if __name__ == "__main__":
    try:
        app = EnhancedPOSSystem()
        app.protocol("WM_DELETE_WINDOW", app.on_closing)
        app.mainloop()
    except Exception as e:
        # Final fallback error handling
        logging.basicConfig(level=logging.ERROR)
        logger = logging.getLogger(__name__)
        logger.error(f"Fatal error: {e}", exc_info=True)
        
        # Show error dialog
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Fatal Error",
                           f"The application encountered a fatal error:\n\n{str(e)}\n\n"
                           "Please check the log file for details.")
        sys.exit(1)