import customtkinter as ctk
from tkinter import messagebox, ttk
from PIL import Image
import mysql.connector
import bcrypt
from datetime import datetime
from decimal import Decimal

# ------------------ DATABASE SETUP ------------------
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="qwerty",
    database="rest",
    auth_plugin="mysql_native_password"
)
cursor = db.cursor(dictionary=True)

# ------------------ APP ------------------
class RestaurantApp:
    def log_action(self, action, details=""):
        try:
            self.run_query(
                "INSERT INTO audit_logs (user_id, action, details) VALUES (%s, %s, %s)",
                (self.user_id, action, details),
                commit=True
            )
        except Exception as e:
            print("Audit log error:", e)
    def __init__(self, root):
        self.root = root
        self.root.title("Restaurant Ordering System")
        self.root.geometry("1400x820")
        self.root.minsize(1200, 750)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.user_id = None
        self.username = None
        self.is_admin = False
        self.cart = []

        self.colors = {
            "bg": "#0b1020",
            "panel": "#121a2b",
            "panel2": "#182338",
            "accent": "#ff7a18",
            "accent2": "#22c55e",
            "accent3": "#38bdf8",
            "text": "#e5e7eb",
            "muted": "#94a3b8",
            "sidebar": "#08101c"
        }
        self.selected_restaurant_id = None
        self.setup_treeview_style()
        self.show_login()

    def setup_treeview_style(self):
        style = ttk.Style()
        try:
            style.theme_use("default")
        except:
            pass

        style.configure(
            "Treeview",
            background=self.colors["panel2"],
            foreground=self.colors["text"],
            fieldbackground=self.colors["panel2"],
            rowheight=30,
            borderwidth=0
        )
        style.configure(
            "Treeview.Heading",
            background=self.colors["sidebar"],
            foreground="white",
            font=("Segoe UI", 11, "bold")
        )
        style.map(
            "Treeview",
            background=[("selected", self.colors["accent3"])],
            foreground=[("selected", "white")]
        )

    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()

    def hash_password(self, password):
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    def check_password(self, password, hashed):
        return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))

    def run_query(self, query, params=None, fetchone=False, fetchall=False, commit=False):
        cursor.execute(query, params or ())
        if commit:
            db.commit()
            return None
        if fetchone:
            return cursor.fetchone()
        if fetchall:
            return cursor.fetchall()

    def show_message(self, title, text, kind="info"):
        if kind == "error":
            messagebox.showerror(title, text)
        elif kind == "warning":
            messagebox.showwarning(title, text)
        else:
            messagebox.showinfo(title, text)

    def make_button(self, parent, text, command, fg_color=None, hover_color=None, width=220, height=44):
        btn = ctk.CTkButton(
            parent,
            text=text,
            command=command,
            width=width,
            height=height,
            corner_radius=24,
            fg_color=fg_color or self.colors["accent3"],
            hover_color=hover_color or "#5abcff",
            text_color="white",
            font=("Segoe UI", 14, "bold"),
            hover=True
        )
        btn.pack_propagate(False)
        return btn

    def make_accent_button(self, parent, text, command, width=220, height=44):
        return self.make_button(parent, text, command, fg_color=self.colors["accent"], hover_color="#ff9440", width=width, height=height)

    def make_success_button(self, parent, text, command, width=220, height=44):
        return self.make_button(parent, text, command, fg_color=self.colors["accent2"], hover_color="#34d86d", width=width, height=height)

    def make_secondary_button(self, parent, text, command, width=220, height=44):
        return self.make_button(parent, text, command, fg_color="#334155", hover_color="#475569", width=width, height=height)

    def make_danger_button(self, parent, text, command, width=220, height=44):
        return self.make_button(parent, text, command, fg_color="#dc2626", hover_color="#ef4444", width=width, height=height)

    def make_input(self, parent, label, show=None):
        ctk.CTkLabel(parent, text=label, text_color=self.colors["muted"], font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(10, 4))
        entry = ctk.CTkEntry(
            parent,
            height=42,
            corner_radius=18,
            fg_color=self.colors["panel2"],
            border_color="#334155",
            text_color=self.colors["text"],
            placeholder_text_color=self.colors["muted"],
            show=show
        )
        entry.pack(fill="x", pady=(0, 4))
        return entry

    def header(self, parent, title, subtitle=""):
        box = ctk.CTkFrame(parent, fg_color=self.colors["panel"], corner_radius=24)
        box.pack(fill="x", pady=(0, 18))
        ctk.CTkLabel(box, text=title, font=("Segoe UI", 28, "bold"), text_color="white").pack(anchor="w", padx=24, pady=(18, 4))
        if subtitle:
            ctk.CTkLabel(box, text=subtitle, font=("Segoe UI", 13), text_color=self.colors["muted"]).pack(anchor="w", padx=24, pady=(0, 18))
        return box

    def sidebar_button(self, parent, text, command, color="secondary"):
        if color == "primary":
            btn = self.make_button(parent, text, command, fg_color="#2563eb", hover_color="#3b82f6")
        elif color == "success":
            btn = self.make_success_button(parent, text, command)
        elif color == "info":
            btn = self.make_button(parent, text, command, fg_color="#0ea5e9", hover_color="#38bdf8")
        elif color == "warning":
            btn = self.make_button(parent, text, command, fg_color="#f59e0b", hover_color="#fbbf24")
        elif color == "danger":
            btn = self.make_danger_button(parent, text, command)
        elif color == "dark":
            btn = self.make_button(parent, text, command, fg_color="#1f2937", hover_color="#374151")
        else:
            btn = self.make_secondary_button(parent, text, command)
        btn.pack(fill="x", padx=18, pady=7)
        return btn

    def page_shell(self):
        main = ctk.CTkFrame(self.root, fg_color=self.colors["bg"], corner_radius=0)
        main.pack(fill="both", expand=True)

        sidebar = ctk.CTkFrame(main, fg_color=self.colors["sidebar"], width=290, corner_radius=0)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        content = ctk.CTkFrame(main, fg_color=self.colors["bg"], corner_radius=0)
        content.pack(side="right", fill="both", expand=True)

        ctk.CTkLabel(sidebar, text="QuickEats", font=('Segoe UI Bold', 30, "bold"), text_color="white").pack(pady=(28, 8))
        ctk.CTkLabel(sidebar, text=f"Logged in as: {self.username or 'Guest'}", text_color=self.colors["muted"], font=("Segoe UI", 12)).pack()
        ctk.CTkFrame(sidebar, height=1, fg_color="#1e293b", corner_radius=0).pack(fill="x", padx=18, pady=16)

        self.sidebar_button(sidebar, "Dashboard", self.show_dashboard, "primary")
        self.sidebar_button(sidebar, "Cart", self.show_cart, "info")
        self.sidebar_button(sidebar, "Orders", self.show_orders, "secondary")
        self.sidebar_button(sidebar, "Menu", self.show_restaurants, "success")

        if self.is_admin:
            ctk.CTkFrame(sidebar, height=1, fg_color="#1e293b", corner_radius=0).pack(fill="x", padx=18, pady=16)
            self.sidebar_button(sidebar, "Add Menu Item", self.add_menu_item_screen, "warning")
            self.sidebar_button(sidebar, "Manage Menu", self.manage_menu_screen, "danger")

        ctk.CTkFrame(sidebar, height=1, fg_color="#1e293b", corner_radius=0).pack(fill="x", padx=18, pady=16)
        self.sidebar_button(sidebar, "Logout", self.confirm_logout, "dark")

        return content
        if self.is_admin:
            self.sidebar_button(sidebar, "Audit Logs", self.show_audit_logs, "warning")

    # ------------------ AUTH ------------------
    def show_login(self):
        self.clear()

        root = ctk.CTkFrame(self.root, fg_color="black")
        root.pack(fill="both", expand=True)

        # =========================
        # FULL BACKGROUND IMAGE
        # =========================
        from PIL import Image

        img = Image.open("C:/Users/debay/Downloads/10.png").convert("RGBA")

        # Dark overlay (for readability)
        overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        img = Image.alpha_composite(img, overlay)

        self.bg_image = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)

        bg_label = ctk.CTkLabel(root, image=self.bg_image, text="")
        bg_label.place(relwidth=1, relheight=1)

        # =========================
        # RIGHT SIDE LOGIN CARD
        # =========================
        login_card = ctk.CTkFrame(
            root,
            width=460,
            height=560,
            corner_radius=30,
            fg_color="#0f172a",
            border_width=1,
            border_color="#1e293b"
        )
        login_card.place(relx=0.78, rely=0.5, anchor="center")
        login_card.pack_propagate(False)

        card = ctk.CTkFrame(login_card, fg_color="transparent")
        card.pack(fill="both", expand=True, padx=30, pady=30)

        # =========================
        # HEADER
        # =========================
        ctk.CTkLabel(
            card,
            text="Welcome Back",
            font=("Segoe UI", 34, "bold"),
            text_color="white"
        ).pack(pady=(0, 8))

        ctk.CTkLabel(
            card,
            text="Sign in to your account to continue",
            text_color=self.colors["muted"],
            font=("Segoe UI", 14)
        ).pack(pady=(0, 25))

        # =========================
        # USERNAME
        # =========================
        self.login_user = self.create_icon_entry(
            card, "👤 Username", "Enter your username"
        )

        # =========================
        # PASSWORD
        # =========================
        pass_frame = ctk.CTkFrame(card, fg_color="transparent")
        pass_frame.pack(fill="x", pady=(10, 20))

        self.login_pass = ctk.CTkEntry(
            pass_frame,
            height=50,
            corner_radius=18,
            fg_color="#020617",
            border_color="#38bdf8",
            border_width=2,
            text_color=self.colors["text"],
            placeholder_text="Enter your password",
            show="*"
        )
        self.login_pass.pack(side="left", fill="x", expand=True, padx=(0, 10))

        # 👁 Toggle
        self.pass_visible = False
        self.toggle_btn = ctk.CTkButton(
            pass_frame,
            text="👁",
            width=50,
            height=50,
            corner_radius=18,
            fg_color="#1e293b",
            hover_color="#334155",
            command=self.toggle_password
        )
        self.toggle_btn.pack(side="right")

        # =========================
        # BUTTONS
        # =========================
        ctk.CTkButton(
            card,
            text="Sign In",
            command=self.login,
            height=50,
            corner_radius=25,
            fg_color="#22c55e",
            hover_color="#16a34a",
            font=("Segoe UI", 16, "bold")
        ).pack(fill="x", pady=(10, 12))

        ctk.CTkButton(
            card,
            text="Create New Account",
            command=self.show_register,
            height=50,
            corner_radius=25,
            fg_color="#3b82f6",
            hover_color="#2563eb",
            font=("Segoe UI", 16, "bold")
        ).pack(fill="x")

        # =========================
        # FOOTER
        # =========================
        hint = ctk.CTkFrame(card, fg_color="#1e293b", corner_radius=14)
        hint.pack(fill="x", pady=(20, 0))

        ctk.CTkLabel(
            hint,
            text="👨‍💼 Use admin account for menu management",
            text_color=self.colors["muted"]
        ).pack(pady=12)

    def create_icon_entry(self, parent, label_icon, placeholder):
        """Create enhanced input field with icon label"""
        # Icon label
        label = ctk.CTkLabel(
            parent,
            text=label_icon,
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
            text_color=self.colors["accent3"]
        )
        label.pack(anchor="w", pady=(0, 8))

        # Entry field
        entry = ctk.CTkEntry(
            parent,
            height=50,
            corner_radius=18,
            fg_color=self.colors["panel2"],
            border_color=self.colors["accent3"],
            border_width=2,
            text_color=self.colors["text"],
            placeholder_text=placeholder,
            placeholder_text_color=self.colors["muted"],
            font=ctk.CTkFont(family="Segoe UI", size=14)
        )
        entry.pack(fill="x", pady=(0, 16))
        return entry

    def toggle_password(self):
        """Toggle password visibility"""
        self.pass_visible = not self.pass_visible
        self.login_pass.configure(show="" if self.pass_visible else "*")
        self.toggle_btn.configure(
            text="🙈" if self.pass_visible else "👁"
        )

    def make_scrollable(self, parent):
        scroll = ctk.CTkScrollableFrame(
            parent,
            fg_color="transparent"
        )
        scroll.pack(fill="both", expand=True)

        # ✅ WINDOWS SCROLL FIX
        def _on_mousewheel(event):
            scroll._parent_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        scroll.bind("<Enter>", lambda e: scroll.bind_all("<MouseWheel>", _on_mousewheel))
        scroll.bind("<Leave>", lambda e: scroll.unbind_all("<MouseWheel>"))

        # ✅ LINUX SUPPORT
        scroll.bind("<Enter>",
                    lambda e: scroll.bind_all("<Button-4>", lambda e: scroll._parent_canvas.yview_scroll(-1, "units")))
        scroll.bind("<Enter>",
                    lambda e: scroll.bind_all("<Button-5>", lambda e: scroll._parent_canvas.yview_scroll(1, "units")))

        return scroll
    def show_restaurants(self):
        self.clear()
        content = self.page_shell()
        scroll = self.make_scrollable(content)
        self.header(scroll, "Select Restaurant", "Choose where you want to order from")

        container = ctk.CTkFrame(scroll, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=20, pady=10)

        restaurants = self.run_query(
            "SELECT id, name, location, image FROM restaurants",
            fetchall=True
        )

        if not restaurants:
            ctk.CTkLabel(container, text="No restaurants available", text_color="white").pack(pady=50)
            return

        cols = 3
        row = col = 0

        for index, r in enumerate(restaurants, start=1):--version

            # MAIN CARD
            card = ctk.CTkFrame(
                container,
                fg_color=self.colors["panel"],
                corner_radius=24,
                width=320,
                height=320,
                border_width=1,
                border_color="#1e293b"
            )
            card.grid(row=row, column=col, padx=18, pady=18, sticky="nsew")
            card.grid_propagate(False)

            try:
                img_path = r["image"]

                # Fix path format (important for Windows)
                img_path = img_path.replace("\\", "/")

                img = Image.open(img_path)
                img = img.resize((300, 140))

                img_ctk = ctk.CTkImage(img, size=(300, 140))

                img_label = ctk.CTkLabel(card, image=img_ctk, text="")
                img_label.image = img_ctk
                img_label.pack(fill="x", padx=10, pady=10)

            except Exception as e:
                # fallback if image fails
                fallback = ctk.CTkFrame(
                    card,
                    fg_color="#1f2937",
                    height=140,
                    corner_radius=20
                )
                fallback.pack(fill="x", padx=10, pady=10)




            # 🍽 NAME
            ctk.CTkLabel(
                card,
                text=r["name"],
                font=("Segoe UI", 16, "bold"),
                text_color="white"
            ).pack(anchor="w", padx=16, pady=(6, 0))

            # 📍 LOCATION
            ctk.CTkLabel(
                card,
                text=f"📍 {r['location']}",
                font=("Segoe UI", 12),
                text_color=self.colors["muted"]
            ).pack(anchor="w", padx=16, pady=(2, 0))

            # 🍜 CUISINE (STATIC FOR NOW)
            ctk.CTkLabel(
                card,
                text="Indian • Chinese • Fast Food",
                font=("Segoe UI", 11),
                text_color="#9ca3af"
            ).pack(anchor="w", padx=16, pady=(4, 0))

            # ⭐ RATING
            rating = ctk.CTkLabel(
                card,
                text="⭐ 4.3",
                fg_color="#16a34a",
                corner_radius=12,
                width=60
            )
            rating.pack(anchor="w", padx=16, pady=6)

            # 🔥 BUTTON
            btn = ctk.CTkButton(
                card,
                text="Order Now →",
                command=lambda rid=r["id"]: self.select_restaurant(rid),
                height=40,
                corner_radius=20,
                fg_color=self.colors["accent"],
                hover_color="#ff9440"
            )
            btn.pack(fill="x", padx=16, pady=10)

            # ✨ HOVER EFFECT
            def on_enter(e, c=card):
                c.configure(fg_color=self.colors["panel2"])

            def on_leave(e, c=card):
                c.configure(fg_color=self.colors["panel"])

            card.bind("<Enter>", on_enter)
            card.bind("<Leave>", on_leave)

            # GRID POSITION
            col += 1
            if col >= cols:
                col = 0
                row += 1

        for i in range(cols):
            container.grid_columnconfigure(i, weight=1)

    def select_restaurant(self, restaurant_id):
        self.selected_restaurant_id = restaurant_id
        self.cart.clear()
        self.show_menu()
    def show_register(self):
        self.clear()

        root = ctk.CTkFrame(self.root, fg_color=self.colors["bg"])
        root.pack(fill="both", expand=True)

        # -------- LEFT PANEL --------
        left = ctk.CTkFrame(root, fg_color=self.colors["sidebar"], width=420)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        ctk.CTkLabel(left, text="🧾 Register", font=("Segoe UI", 32, "bold")).pack(pady=(100, 10))
        ctk.CTkLabel(left, text="Create your account", text_color=self.colors["muted"]).pack()

        # -------- RIGHT PANEL --------
        right = ctk.CTkFrame(root, fg_color=self.colors["bg"])
        right.pack(side="right", fill="both", expand=True)

        # CARD
        card = ctk.CTkFrame(
            right,
            fg_color=self.colors["panel"],
            corner_radius=30,
            width=520,
            height=700
        )
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)

        # 🔥 SCROLLABLE FORM (FIXES BUTTON ISSUE)
        scroll = ctk.CTkScrollableFrame(card, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=30, pady=25)

        inner = scroll

        # HEADER
        ctk.CTkLabel(inner, text="Create Account", font=("Segoe UI", 28, "bold")).pack(anchor="w")
        ctk.CTkLabel(inner, text="Fill your details below", text_color=self.colors["muted"]).pack(anchor="w",
                                                                                                  pady=(0, 10))

        # -------- INPUT FIELDS --------
        self.reg_user = self.make_input(inner, "👤 Username")
        self.reg_email = self.make_input(inner, "📧 Email")
        self.reg_phone = self.make_input(inner, "📱 Phone Number")
        self.reg_address = self.make_input(inner, "🏠 Address")
        self.reg_pass = self.make_input(inner, "🔒 Password", show="*")
        self.reg_confirm = self.make_input(inner, "🔐 Confirm Password", show="*")

        # -------- BUTTONS --------
        self.make_success_button(
            inner,
            "Create Account",
            self.register,
            width=320,
            height=50
        ).pack(pady=(30, 10))

        self.make_secondary_button(
            inner,
            "Back to Login",
            self.show_login,
            width=320,
            height=50
        ).pack(pady=(0, 20))
    def login(self):
        username = self.login_user.get().strip()
        password = self.login_pass.get().strip()
        if not username or not password:
            self.show_message("Error", "Please enter username and password.", "error")
            return

        user = self.run_query("SELECT id, username, password, role FROM users WHERE username=%s", (username,), fetchone=True)
        if user and self.check_password(password, user["password"]):
            self.user_id = user["id"]
            self.username = user["username"]
            self.is_admin = user["role"] == "admin"
            self.show_message("Success", f"Welcome, {self.username}!")
            self.show_dashboard()
        else:
            self.show_message("Error", "Invalid credentials.", "error")
        if user and self.check_password(password, user["password"]):
            self.user_id = user["id"]
            self.username = user["username"]
            self.is_admin = user["role"] == "admin"

            self.log_action("LOGIN", f"{self.username} logged in")

            self.show_message("Success", f"Welcome, {self.username}!")
            self.show_dashboard()

    def register(self):
        username = self.reg_user.get().strip()
        email = self.reg_email.get().strip()
        phone = self.reg_phone.get().strip()
        address = self.reg_address.get().strip()
        password = self.reg_pass.get().strip()
        confirm = self.reg_confirm.get().strip()

        # -------- VALIDATIONS --------
        if not all([username, email, phone, address, password]):
            self.show_message("Error", "All fields are required.", "error")
            return

        if "@" not in email or "." not in email:
            self.show_message("Error", "Invalid email address.", "error")
            return

        if not phone.isdigit() or len(phone) < 10:
            self.show_message("Error", "Invalid phone number.", "error")
            return

        if password != confirm:
            self.show_message("Error", "Passwords do not match.", "error")
            return

        if len(password) < 6:
            self.show_message("Error", "Password must be at least 6 characters.", "error")
            return

        # -------- CHECK EXISTING --------
        existing = self.run_query(
            "SELECT id FROM users WHERE username=%s OR email=%s",
            (username, email),
            fetchone=True
        )

        if existing:
            self.show_message("Error", "Username or Email already exists.", "error")
            return

        hashed = self.hash_password(password)

        # -------- INSERT INTO YOUR DB --------
        self.run_query(
            """INSERT INTO users 
            (username, password, role, email, phone, address) 
            VALUES (%s, %s, %s, %s, %s, %s)""",
            (username, hashed, "customer", email, phone, address),
            commit=True
        )

        self.show_message("Success", "Account created successfully!")
        self.show_login()
        self.log_action("REGISTER", f"New user registered: {username}")
    # ------------------ DASHBOARD ------------------
    def show_dashboard(self):
        self.clear()
        content = self.page_shell()
        scroll = self.make_scrollable(content)
        self.dashboard_home(content)

    def dashboard_home(self, content):
        for w in content.winfo_children():
            w.destroy()

        # ---------------- GREETING ----------------
        hour = datetime.now().hour
        greet = "Good Morning ☀️" if hour < 12 else "Good Afternoon 🌤️" if hour < 18 else "Good Evening 🌙"

        top = ctk.CTkFrame(content, fg_color="#111827", corner_radius=28)
        top.pack(fill="x", pady=(0, 20))

        ctk.CTkLabel(
            top,
            text=f"{greet}, {self.username}",
            font=("Segoe UI", 28, "bold"),
            text_color="white"
        ).pack(anchor="w", padx=24, pady=(18, 4))

        ctk.CTkLabel(
            top,
            text="Here’s what’s happening with your restaurant today 🚀",
            text_color="#94a3b8"
        ).pack(anchor="w", padx=24, pady=(0, 18))

        # ---------------- STATS ----------------
        stats = ctk.CTkFrame(content, fg_color="transparent")
        stats.pack(fill="x", pady=10)

        user = self.run_query(
            "SELECT total_spent, loyalty_points FROM users WHERE id=%s",
            (self.user_id,),
            fetchone=True
        ) or {"total_spent": 0.0, "loyalty_points": 0}

        total_spent = float(user["total_spent"])
        loyalty_points = user["loyalty_points"]

        total_users = self.run_query("SELECT COUNT(*) AS c FROM users", fetchone=True)["c"]
        total_menu = self.run_query("SELECT COUNT(*) AS c FROM menu", fetchone=True)["c"]
        total_orders = self.run_query("SELECT COUNT(*) AS c FROM orders", fetchone=True)["c"]

        cards = [
            ("👥 Users", total_users, "#38bdf8"),
            ("🍽 Menu", total_menu, "#22c55e"),
            ("📦 Orders", total_orders, "#ff7a18"),
            ("💰 Spent", int(total_spent), "#f59e0b"),
            ("⭐ Points", loyalty_points, "#22c55e"),
        ]

        def animate(label, target):
            val = 0

            def step():
                nonlocal val
                if val < target:
                    val += max(1, target // 25 if target > 0 else 1)
                    label.configure(text=str(val))
                    label.after(20, step)
                else:
                    label.configure(text=str(target))

            step()

        for title, value, color in cards:
            card = ctk.CTkFrame(stats, fg_color="#1a2333", corner_radius=26, border_width=1, border_color="#2a3a55")
            card.pack(side="left", expand=True, fill="both", padx=8)

            ctk.CTkLabel(card, text=title, text_color="#94a3b8", font=("Segoe UI", 12, "bold")).pack(
                anchor="w", padx=20, pady=(16, 4))

            value_label = ctk.CTkLabel(card, text="0", text_color=color, font=("Segoe UI", 34, "bold"))
            value_label.pack(anchor="w", padx=20, pady=(0, 18))

            animate(value_label, value)

        # ---------------- QUICK ACTIONS ----------------
        body = ctk.CTkFrame(content, fg_color="#121a2b", corner_radius=28)
        body.pack(fill="x", pady=12)

        ctk.CTkLabel(body, text="⚡ Quick Actions", font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=22,
                                                                                       pady=(18, 12))

        actions = ctk.CTkFrame(body, fg_color="transparent")
        actions.pack(fill="x", padx=12, pady=12)

        def hover(btn):
            btn.bind("<Enter>", lambda e: btn.configure(fg_color="#34d86d"))
            btn.bind("<Leave>", lambda e: btn.configure(fg_color=self.colors["accent2"]))

        btn1 = self.make_success_button(actions, "🍽 Open Menu", self.show_restaurants, width=180)
        btn1.pack(side="left", padx=8)
        hover(btn1)

        btn2 = self.make_button(actions, "🛒 View Cart", self.show_cart, fg_color="#0ea5e9", width=180)
        btn2.pack(side="left", padx=8)
        hover(btn2)

        btn3 = self.make_secondary_button(actions, "📜 Orders", self.show_orders, width=180)
        btn3.pack(side="left", padx=8)
        hover(btn3)

        btn4 = self.make_accent_button(actions, "🎁 Rewards", self.show_reward_center, width=180)
        btn4.pack(side="left", padx=8)
        hover(btn4)

        # ---------------- ACTIVITY FEED ----------------
        activity = ctk.CTkFrame(content, fg_color="#121a2b", corner_radius=28)
        activity.pack(fill="both", expand=True, pady=10)

        ctk.CTkLabel(activity, text="📊 Recent Activity", font=("Segoe UI", 18, "bold")).pack(
            anchor="w", padx=20, pady=12)

        logs = [
            "🛒 Item added to cart",
            "💳 Payment completed",
            "⭐ Earned loyalty points",
            "📦 Order placed successfully"
        ]

        for log in logs:
            item = ctk.CTkLabel(activity, text=log, text_color="#94a3b8", font=("Segoe UI", 13))
            item.pack(anchor="w", padx=20, pady=4)
    def show_reward_center(self):
        self.clear()
        content = self.page_shell()
        scroll = self.make_scrollable(content)
        self.header(scroll, "Reward Center", "Redeem your loyalty points for offers.")

        user = self.run_query(
            "SELECT loyalty_points FROM users WHERE id=%s",
            (self.user_id,),
            fetchone=True
        ) or {"loyalty_points": 0}
        points = user["loyalty_points"]

        card = ctk.CTkFrame(content, fg_color=self.colors["panel"], corner_radius=24)
        card.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(
            card,
            text=f"Available Points: {points}",
            font=("Segoe UI", 20, "bold"),
            text_color="white"
        ).pack(pady=16)

        offers = ctk.CTkFrame(card, fg_color="transparent")
        offers.pack(fill="x", padx=12, pady=12)

        # Example rewards (100 points = ₹100 off)
        def redeem_100():
            if points < 100:
                self.show_message("Warning", "Not enough points.", "warning")
            else:
                self.run_query(
                    "UPDATE users SET loyalty_points=loyalty_points-100 WHERE id=%s",
                    (self.user_id,),
                    commit=True
                )
                self.show_message("Success", "Redeemed ₹100 off coupon! (code: REWARD100)")

        def redeem_200():
            if points < 200:
                self.show_message("Warning", "Not enough points.", "warning")
            else:
                self.run_query(
                    "UPDATE users SET loyalty_points=loyalty_points-200 WHERE id=%s",
                    (self.user_id,),
                    commit=True
                )
                self.show_message("Success", "Redeemed ₹200 off coupon! (code: REWARD200)")

        self.make_accent_button(
            offers, "₹100 off (100 pts)", redeem_100, width=220
        ).pack(pady=6)
        self.make_accent_button(
            offers, "₹200 off (200 pts)", redeem_200, width=220
        ).pack(pady=6)

        self.make_button(
            offers, "Back to Dashboard", self.show_dashboard, width=220
        ).pack(pady=12)
    # ------------------ MENU ------------------
    def show_menu(self):
        self.clear()
        content = self.page_shell()
        scroll = self.make_scrollable(content)
        self.header(scroll, "Menu", "Search items and add them to the cart.")

        top = ctk.CTkFrame(scroll, fg_color="transparent")
        top.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(top, text="Search:", text_color=self.colors["text"], font=("Segoe UI", 24, "bold")).pack(side="left")
        self.search_entry = ctk.CTkEntry(top, height=42, corner_radius=18, fg_color=self.colors["panel2"], border_color="#334155", width=340)
        self.search_entry.pack(side="left", padx=10)
        self.make_accent_button(top, "Search", self.load_menu_table, width=130).pack(side="left", padx=5)
        self.make_secondary_button(top, "Refresh", self.load_menu_table, width=130).pack(side="left", padx=5)

        table_frame = ctk.CTkFrame(scroll, fg_color=self.colors["panel"], corner_radius=24)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        cols = ("id", "name", "category", "price")
        self.menu_tree = ttk.Treeview(table_frame, columns=cols, show="headings")
        style = ttk.Style()

        style.configure(
            "Treeview",
            font=("Segoe UI", 14),  # 🔥 increase row text size
            rowheight=35  # 🔥 increase row height
        )

        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 15, "bold")  # 🔥 header size
        )
        self.menu_tree.pack(fill="both", expand=True, padx=12, pady=12)

        for c, text, w in [("id", "ID", 80), ("name", "Item Name", 340), ("category", "Category", 220), ("price", "Price", 120)]:
            self.menu_tree.heading(c, text=text)
            self.menu_tree.column(c, width=w, anchor="center")

        self.make_success_button(scroll, "Add Selected to Cart", self.add_selected_to_cart, width=240).pack(pady=12)
        self.load_menu_table()

    def load_menu_table(self):
        if not hasattr(self, "menu_tree"):
            return

        for row in self.menu_tree.get_children():
            self.menu_tree.delete(row)

        if not self.selected_restaurant_id:
            self.show_message("Error", "Please select a restaurant first.", "error")
            return

        search = self.search_entry.get().strip() if hasattr(self, "search_entry") else ""

        if search:
            items = self.run_query(
                """SELECT id, item_name, category, price 
                   FROM menu 
                   WHERE restaurant_id=%s 
                   AND (item_name LIKE %s OR category LIKE %s)""",
                (self.selected_restaurant_id, f"%{search}%", f"%{search}%"),
                fetchall=True
            )
        else:
            items = self.run_query(
                "SELECT id, item_name, category, price FROM menu WHERE restaurant_id=%s",
                (self.selected_restaurant_id,),
                fetchall=True
            )

        for item in items:
            self.menu_tree.insert("", "end", values=(
                item["id"],
                item["item_name"],
                item["category"],
                f"{float(item['price']):.2f}"
            ))
    def add_selected_to_cart(self):
        sel = self.menu_tree.selection()
        if not sel:
            self.show_message("Warning", "Select a menu item first.", "warning")
            return
        item = self.menu_tree.item(sel[0], "values")
        item_id, name, category, price = item
        price = float(price)
        for row in self.cart:
            if row["id"] == int(item_id):
                row["qty"] += 1
                break
        else:
            self.cart.append({"id": int(item_id), "name": name, "category": category, "price": price, "qty": 1})
        self.show_message("Added", f"{name} added to cart.")
        self.log_action("ADD_TO_CART", f"{name} added to cart")

    # ------------------ CART ------------------
    def show_cart(self):
        self.clear()
        content = self.page_shell()
        scroll = self.make_scrollable(content)
        self.header(scroll, "Cart", "Review quantity and checkout with a premium experience.")

        frame = ctk.CTkFrame(content, fg_color=self.colors["panel"], corner_radius=24)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        cols = ("name", "category", "price", "qty", "subtotal")
        self.cart_tree = ttk.Treeview(frame, columns=cols, show="headings")
        self.cart_tree.pack(fill="both", expand=True, padx=12, pady=12)

        for c, text, w in [("name", "Item Name", 280), ("category", "Category", 180), ("price", "Price", 110), ("qty", "Qty", 80), ("subtotal", "Subtotal", 130)]:
            self.cart_tree.heading(c, text=text)
            self.cart_tree.column(c, width=w, anchor="center")

        total = 0
        for item in self.cart:
            subtotal = item["price"] * item["qty"]
            total += subtotal
            self.cart_tree.insert("", "end", values=(item["name"], item["category"], f"{item['price']:.2f}", item["qty"], f"{subtotal:.2f}"))

        bottom = ctk.CTkFrame(content, fg_color="transparent")
        bottom.pack(fill="x", pady=12)

        ctk.CTkLabel(bottom, text=f"Total: ₹{total:.2f}", text_color="white", font=("Segoe UI", 20, "bold")).pack(side="left")

        pay = ctk.CTkFrame(bottom, fg_color="transparent")
        pay.pack(side="right")
        ctk.CTkLabel(pay, text="Payment Method:", text_color=self.colors["text"], font=("Segoe UI", 13, "bold")).pack(side="left", padx=6)
        self.payment_var = ctk.StringVar(value="Cash")
        ctk.CTkOptionMenu(pay, values=["Cash", "Card", "UPI"], variable=self.payment_var, corner_radius=18, fg_color=self.colors["panel2"]).pack(side="left", padx=6)

        self.make_success_button(content, "Confirm Payment", lambda: self.confirm_payment(total), width=240).pack(pady=8)
        self.make_danger_button(content, "Clear Cart", self.clear_cart, width=240).pack(pady=4)

    def clear_cart(self):
        self.cart.clear()
        self.show_message("Success", "Cart cleared.")
        self.show_cart()

    def show_processing(self, parent, text="Processing...", duration=1000):
        self.processing_label = ctk.CTkLabel(
            parent,
            text=text,
            text_color=self.colors["accent"],
            font=("Segoe UI", 14, "bold")
        )
        self.processing_label.pack(pady=10)
        self.root.update()
        self.root.after(duration, self.processing_label.destroy)

    # Wrapper for slow-ish DB ops (e.g., confirm_payment)
    def confirm_payment(self, total):
        if not self.cart:
            self.show_message("Warning", "Your cart is empty.", "warning")
            return

        # Show spinner on bottom frame
        if hasattr(self, "bottom_frame"):
            self.show_processing(self.bottom_frame)

        method = self.payment_var.get()

        # Insert order
        self.run_query(
            """INSERT INTO orders 
            (user_id, total, payment_method, status, order_time, restaurant_id)
            VALUES (%s, %s, %s, %s, NOW(), %s)""",
            (self.user_id, total, method, "pending", self.selected_restaurant_id),
            commit=True
        )
        order_id = cursor.lastrowid

        # Insert order items
        for item in self.cart:
            self.run_query(
                "INSERT INTO order_items (order_id, menu_id, item_name, price, quantity) "
                "VALUES (%s, %s, %s, %s, %s)",
                (order_id, item["id"], item["name"], item["price"], item["qty"]),
                commit=True
            )

        # Update user total spent and loyalty points (1 point per ₹10)
        current_total = self.run_query(
            "SELECT total_spent FROM users WHERE id=%s",
            (self.user_id,),
            fetchone=True
        )["total_spent"]

        current_total = current_total or Decimal("0.00")
        total = Decimal(str(total))

        new_total = current_total + total
        loyalty_points = int(new_total // Decimal("10"))
        self.run_query(
            "INSERT INTO payments (order_id, amount, status, method) VALUES (%s, %s, %s, %s)",
            (order_id, total, "success", method),
            commit=True
        )

        self.run_query(
            "UPDATE users SET total_spent=%s, loyalty_points=%s WHERE id=%s",
            (new_total, loyalty_points, self.user_id),
            commit=True
        )

        self.cart.clear()

        self.show_message("Success", f"Order placed using {method}.")
        self.show_dashboard()
        self.log_action("ORDER_PLACED", f"Order ID {order_id}, Total ₹{total}")

    def show_orders(self):
        self.clear()
        content = self.page_shell()
        scroll = self.make_scrollable(content)

        title = "Manage Order Status" if self.is_admin else "Order Tracking"
        subtitle = "Update order statuses for all customers." if self.is_admin else "Track your orders and view their status."
        self.header(scroll, title, subtitle)

        frame = ctk.CTkFrame(content, fg_color=self.colors["panel"], corner_radius=24)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Orders table
        cols = ("id", "total", "payment_method", "order_time", "status")
        self.order_tree = ttk.Treeview(frame, columns=cols, show="headings")
        self.order_tree.pack(fill="both", expand=True, padx=12, pady=(12, 2))

        for c, text, w in [
            ("id", "Order ID", 100),
            ("total", "Total", 120),
            ("payment_method", "Payment", 120),
            ("order_time", "Time", 160),
            ("status", "Status", 120)
        ]:
            self.order_tree.heading(c, text=text)
            self.order_tree.column(c, width=w, anchor="center")

        if self.is_admin:
            q = "SELECT id, total, payment_method, order_time, status FROM orders ORDER BY id DESC"
        else:
            q = "SELECT id, total, payment_method, order_time, status FROM orders WHERE user_id=%s ORDER BY id DESC"

        orders = self.run_query(q, () if self.is_admin else (self.user_id,), fetchall=True)

        for o in orders:
            self.order_tree.insert(
                "",
                "end",
                values=(
                    o["id"],
                    f"₹{float(o['total']):.2f}",
                    o["payment_method"],
                    str(o["order_time"]),
                    o.get("status", "pending")
                )
            )

        # Double‑click to show order items
        def show_order_items(event):
            sel = self.order_tree.selection()
            if not sel:
                return
            order_id = self.order_tree.item(sel[0], "values")[0]
            self.view_order_items(order_id)

        self.order_tree.bind("<Double-1>", show_order_items)

        if self.is_admin:
            btns = ctk.CTkFrame(content, fg_color="transparent")
            btns.pack(fill="x", padx=12, pady=10)

            def update_status(new_status):
                sel = self.order_tree.selection()
                if not sel:
                    self.show_message("Warning", "Select an order to update.", "warning")
                    return
                order_id = self.order_tree.item(sel[0], "values")[0]
                self.run_query(
                    "UPDATE orders SET status=%s WHERE id=%s",
                    (new_status, order_id),
                    commit=True
                )
                self.show_message("Success", f"Order status updated to {new_status}.")
                self.show_orders()

            self.make_success_button(
                btns, "Preparing", lambda: update_status('preparing'), width=130
            ).pack(side="left", padx=6)
            self.make_accent_button(
                btns, "Ready", lambda: update_status('ready'), width=130
            ).pack(side="left", padx=6)
            self.make_button(
                btns, "Delivered", lambda: update_status('delivered'), fg_color="#22c55e", hover_color="#34d86d",
                width=130
            ).pack(side="left", padx=6)

    def view_order_items(self, order_id):
        top = ctk.CTkToplevel(self.root)
        top.title(f"Order #{order_id} Items")
        top.geometry("700x400")
        top.configure(fg_color=self.colors["bg"])
        top.grab_set()

        card = ctk.CTkFrame(top, fg_color=self.colors["panel"], corner_radius=24)
        card.pack(fill="both", expand=True, padx=18, pady=18)

        ctk.CTkLabel(card, text="Order Items", font=("Segoe UI", 20, "bold"), text_color="white").pack(pady=12)

        tree = ttk.Treeview(
            card,
            columns=("name", "price", "qty", "subtotal"),
            show="headings"
        )
        tree.pack(fill="both", expand=True, padx=12, pady=12)

        for c, text, w in [("name", "Item", 240), ("price", "Price", 100), ("qty", "Qty", 80),
                           ("subtotal", "Subtotal", 100)]:
            tree.heading(c, text=text)
            tree.column(c, width=w, anchor="center")

        items = self.run_query(
            "SELECT item_name, price, quantity FROM order_items WHERE order_id=%s",
            (order_id,),
            fetchall=True
        )

        for row in items:
            subtotal = float(row["price"]) * row["quantity"]
            tree.insert(
                "", "end",
                values=(row["item_name"], f"{float(row['price']):.2f}", row["quantity"], f"{subtotal:.2f}")
            )

        self.make_button(tree, "Close", top.destroy, width=180).pack(side="bottom", pady=12)
    # ------------------ ADMIN MENU MGMT ------------------
    def add_menu_item_screen(self):
        if not self.is_admin:
            self.show_message("Denied", "Admin access required.", "error")
            return
        self.clear()
        content = self.page_shell()
        scroll = self.make_scrollable(content)
        self.header(scroll, "Add Menu Item", "Create a new item for the restaurant menu.")
        card = ctk.CTkFrame(content, fg_color=self.colors["panel"], corner_radius=24)
        card.pack(fill="x", pady=20, padx=10)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=24, pady=24)

        self.new_name = self.make_input(inner, "Item Name")
        self.new_category = self.make_input(inner, "Category")
        self.new_price = self.make_input(inner, "Price")

        self.make_success_button(inner, "Save Item", self.add_menu_item, width=240).pack(pady=(20, 8))
        self.make_secondary_button(inner, "Back", self.manage_menu_screen, width=240).pack()
        self.log_action("ADD_MENU_ITEM", f"{self.username} added to menu")

    def add_menu_item(self):
        name = self.new_name.get().strip()
        category = self.new_category.get().strip()
        price = self.new_price.get().strip()
        if not name or not category or not price:
            self.show_message("Error", "All fields are required.", "error")
            return
        try:
            price = float(price)
        except ValueError:
            self.show_message("Error", "Price must be numeric.", "error")
            return
        self.run_query(
            "INSERT INTO menu (item_name, category, price, restaurant_id) VALUES (%s, %s, %s, %s)",
            (name, category, price, self.selected_restaurant_id),
            commit=True
        )
        self.show_message("Success", "Menu item added.")
        self.manage_menu_screen()

    def manage_menu_screen(self):
        if not self.is_admin:
            self.show_message("Denied", "Admin access required.", "error")
            return
        self.clear()
        content = self.page_shell()
        scroll = self.make_scrollable(content)
        self.header(scroll, "Manage Menu", "Edit or delete menu items from the database.")

        card = ctk.CTkFrame(content, fg_color=self.colors["panel"], corner_radius=24)
        card.pack(fill="both", expand=True, pady=10, padx=10)

        cols = ("id", "name", "category", "price")
        tree = ttk.Treeview(card, columns=cols, show="headings")
        tree.pack(fill="both", expand=True, padx=12, pady=(12, 10))

        for c, text, w in [("id", "ID", 100), ("name", "Item Name", 320), ("category", "Category", 220), ("price", "Price", 120)]:
            tree.heading(c, text=text)
            tree.column(c, width=w, anchor="center")

        items = self.run_query("SELECT id, item_name, category, price FROM menu ORDER BY id ASC", fetchall=True)
        for item in items:
            tree.insert("", "end", values=(item["id"], item["item_name"], item["category"], f"{float(item['price']):.2f}"))

        btns = ctk.CTkFrame(card, fg_color="transparent")
        btns.pack(fill="x", padx=12, pady=(0, 12))

        def edit_selected():
            sel = tree.selection()
            if not sel:
                self.show_message("Warning", "Select an item.", "warning")
                return
            item = tree.item(sel[0], "values")
            self.edit_menu_item_dialog(item)

        def delete_selected():
            sel = tree.selection()
            if not sel:
                self.show_message("Warning", "Select an item.", "warning")
                return
            item = tree.item(sel[0], "values")
            if messagebox.askyesno("Confirm", f"Delete {item[1]}?"):
                self.run_query("DELETE FROM menu WHERE id=%s", (item[0],), commit=True)
                self.show_message("Success", "Item deleted.")
                self.manage_menu_screen()

        self.make_accent_button(btns, "Edit Selected", edit_selected, width=170).pack(side="left", padx=6)
        self.make_danger_button(btns, "Delete Selected", delete_selected, width=170).pack(side="left", padx=6)
        self.make_secondary_button(btns, "Back", self.show_dashboard, width=120).pack(side="right", padx=6)
        self.log_action("DELETE_MENU_ITEM", f"{item[1]} removed")

    def edit_menu_item_dialog(self, item):
        top = ctk.CTkToplevel(self.root)
        top.title("Edit Menu Item")
        top.geometry("430x340")
        top.configure(fg_color=self.colors["bg"])
        top.grab_set()

        card = ctk.CTkFrame(top, fg_color=self.colors["panel"], corner_radius=24)
        card.pack(fill="both", expand=True, padx=18, pady=18)

        ctk.CTkLabel(card, text="Edit Menu Item", font=("Segoe UI", 20, "bold"), text_color="white").pack(pady=(20, 10))

        name = ctk.CTkEntry(card, height=42, corner_radius=18, fg_color=self.colors["panel2"])
        name.insert(0, item[1])
        name.pack(fill="x", padx=24, pady=6)

        category = ctk.CTkEntry(card, height=42, corner_radius=18, fg_color=self.colors["panel2"])
        category.insert(0, item[2])
        category.pack(fill="x", padx=24, pady=6)

        price = ctk.CTkEntry(card, height=42, corner_radius=18, fg_color=self.colors["panel2"])
        price.insert(0, item[3])
        price.pack(fill="x", padx=24, pady=6)

        def save():
            try:
                p = float(price.get().strip())
            except ValueError:
                self.show_message("Error", "Invalid price.", "error")
                return
            self.run_query(
                "UPDATE menu SET item_name=%s, category=%s, price=%s WHERE id=%s",
                (name.get().strip(), category.get().strip(), p, item[0]),
                commit=True
            )
            self.show_message("Success", "Item updated.")
            top.destroy()
            self.manage_menu_screen()

        self.make_success_button(card, "Save Changes", save, width=220).pack(pady=18)
        self.make_secondary_button(card, "Cancel", top.destroy, width=220).pack()

    def show_audit_logs(self):
        self.clear()
        content = self.page_shell()
        scroll = self.make_scrollable(content)

        self.header(scroll, "Audit Logs", "Track all system activity.")

        frame = ctk.CTkFrame(content, fg_color=self.colors["panel"], corner_radius=24)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        cols = ("user_id", "action", "details", "time")
        tree = ttk.Treeview(frame, columns=cols, show="headings")
        tree.pack(fill="both", expand=True, padx=12, pady=12)

        for c, text, w in [
            ("user_id", "User ID", 100),
            ("action", "Action", 180),
            ("details", "Details", 300),
            ("time", "Time", 200)
        ]:
            tree.heading(c, text=text)
            tree.column(c, width=w, anchor="center")

        logs = self.run_query(
            "SELECT user_id, action, details, timestamp FROM audit_logs ORDER BY id DESC",
            fetchall=True
        )

        for log in logs:
            tree.insert("", "end", values=(
                log["user_id"],
                log["action"],
                log["details"],
                str(log["timestamp"])
            ))

    def confirm_logout(self):
        if messagebox.askyesno("Confirm Logout", "Are you sure you want to logout? Your cart will be cleared."):
            self.cart.clear()
            self.show_login()
# ------------------ RUN ------------------
if __name__ == "__main__":
    root = ctk.CTk()
    app = RestaurantApp(root)
    root.mainloop()

#auditlogsystem Password hashing with stronger policy enforcement


#4. Secure Session Logging / Activity Log (Mini Audit Trail)
#What it does: Log key user actions in a DB table.

#Add a user_logs table:
#(id, user_id, action, timestamp, ip_or_session)

#On important events (login, logout, order placed, payment method changed, status update) insert a log row.

#Add an “Audit Logs” page for admin to view recent activity.

#Present this as “Security Logging & Audit Trail Module”.




#import cv and import face_recognition





#auditlogsystem Password hashing with stronger policy enforcement #editprofile   #creditcarddetails for sqli


#Why biometric authentication fails in real apps despite hype — and robust alternatives that actually stick


#How to implement biometric login in CustomTkinter app


#Code example for SQL injection prevention in login


#Integrate blockchain data integrity for user addresses
