# FreshCart - Grocery Delivery Website

A fully functional, responsive grocery delivery website similar to Blinkit and Zepto, built with Flask, HTML5, CSS3, and JavaScript.

## 🌟 Features

### Core Features
- ✅ User Authentication (Registration, Login, Logout)
- ✅ Product Management (30+ pre-seeded products)
- ✅ Shopping Cart with dynamic calculations
- ✅ Order Management & Tracking
- ✅ Payment Options (COD, UPI simulation)
- ✅ Invoice Generation

### Advanced Features
- 🤖 AI-based Product Recommendations
- 📦 Subscription System (Daily, Weekly, Monthly, Custom)
- 💳 Coupon & Discount System
- 🌙 Dark Mode Toggle
- 🔍 Live Search with Voice Search
- ❤️ Wishlist Feature
- 📱 Fully Responsive Design (Mobile, Tablet, Desktop)
- ⏱️ Estimated Delivery Time
- 📊 Real-time Stock Indicators
- 🔄 Quick Reorder Functionality

### Admin Dashboard
- 👤 Secure Admin Login
- 📦 Product Management (Add, Edit, Delete)
- 📋 Order Management & Status Updates
- 💰 Sales Summary Dashboard
- 🎫 Coupon Management

## 🚀 Tech Stack

- **Backend**: Python Flask
- **Database**: SQLite
- **Frontend**: HTML5, CSS3, JavaScript
- **UI Framework**: Bootstrap 5
- **Icons**: Font Awesome 6
- **Authentication**: Flask-Login

## 📁 Project Structure

```
FreshCart/
├── app.py                      # Main Flask application
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── instance/
│   └── freshcart.db           # SQLite database (auto-generated)
├── templates/
│   ├── layout.html            # Base template
│   ├── index.html             # Homepage
│   ├── products.html          # Product listing
│   ├── product_detail.html    # Product details
│   ├── cart.html              # Shopping cart
│   ├── checkout.html          # Checkout page
│   ├── order_confirmation.html # Order confirmation
│   ├── login.html             # Login page
│   ├── register.html          # Registration page
│   ├── wishlist.html          # Wishlist page
│   ├── subscriptions.html     # Subscription plans
│   ├── create_subscription.html # Create subscription
│   ├── my_orders.html         # User orders
│   └── admin/
│       ├── dashboard.html     # Admin dashboard
│       ├── products.html      # Admin product management
│       ├── edit_product.html  # Edit product
│       ├── orders.html        # Admin order management
│       └── coupons.html       # Admin coupon management
└── static/
    ├── css/                   # Custom CSS files
    ├── js/                    # Custom JavaScript files
    └── images/                # Static images
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Clone or Download the Project
```bash
cd FreshCart
```

### Step 2: Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Run the Application
```bash
python app.py
```

The application will automatically:
- Create the SQLite database
- Initialize all tables
- Seed 30 products with real images
- Create admin user account

### Step 5: Access the Application
Open your browser and navigate to:
```
http://localhost:5000
```

## 👤 Demo Accounts

### Admin Account
- **Username**: `admin`
- **Password**: `admin123`

### User Account
- Register a new account through the registration page
- Or use the admin account to test user features

## 📦 Pre-seeded Products

The application comes with 30 pre-seeded products across 6 categories:

### Categories
1. **Fruits** (5 products)
   - Apple, Banana, Orange, Mango, Watermelon

2. **Vegetables** (5 products)
   - Tomato, Potato, Onion, Carrot, Spinach

3. **Dairy** (5 products)
   - Amul Milk, Butter, Cheese, Paneer, Curd

4. **Snacks** (5 products)
   - Lays Chips, Kurkure Masala, Oreo Biscuits, Good Day Biscuits, Haldiram's Bhujia

5. **Beverages** (5 products)
   - Coca Cola, Pepsi, Tropicana Orange Juice, Real Mango Juice, Red Bull

6. **Household** (5 products)
   - Surf Excel, Vim Dishwash Liquid, Colgate Toothpaste, Dove Soap, Hand Sanitizer

All products include:
- High-quality images from Unsplash
- Realistic pricing
- Stock quantities
- Unit measurements
- Descriptions

## 🎯 Key Features Explained

### 1. Shopping Cart
- Add/remove products
- Update quantities
- Automatic GST calculation (5%)
- Delivery charge logic
- Coupon code application

### 2. Subscription System
- **Daily Essentials**: 15% discount, daily delivery
- **Weekly Grocery**: 12% discount, weekly delivery
- **Monthly Grocery**: 10% discount, monthly delivery
- **Custom Subscription**: Build your own subscription
- Pause, Resume, Cancel anytime

### 3. Coupon System
Pre-loaded coupons:
- `FRESH10`: 10% off on orders above ₹500
- `SAVE50`: ₹50 off on orders above ₹300
- `WELCOME20`: 20% off on orders above ₹200

### 4. Voice Search
- Click the microphone icon in the search bar
- Speak the product name
- Automatically searches and displays results

### 5. Dark Mode
- Toggle between light and dark themes
- Persists user preference using localStorage

### 6. Admin Dashboard
- View sales statistics
- Manage products (add, edit, delete)
- Update order statuses
- Create and manage coupons

## 🚢 Deployment Guide

### Deploy to Render

1. **Create a Render Account**
   - Go to [render.com](https://render.com)
   - Sign up for a free account

2. **Prepare for Deployment**
   - Create a `runtime.txt` file:
     ```
     python-3.11.0
     ```
   
   - Create a `.gitignore` file:
     ```
     venv/
     __pycache__/
     instance/
     *.pyc
     ```

3. **Push to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git push origin main
   ```

4. **Deploy on Render**
   - Go to Render Dashboard
   - Click "New +"
   - Select "Web Service"
   - Connect your GitHub repository
   - Configure:
     - **Name**: freshcart
     - **Runtime**: Python 3
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `python app.py`
   - Click "Deploy Web Service"

5. **Environment Variables** (Optional)
   - Add `SECRET_KEY` in Render dashboard
   - Add `DATABASE_URL` for PostgreSQL (optional)

### Deploy to Vercel

1. **Install Vercel CLI**
   ```bash
   npm install -g vercel
   ```

2. **Create vercel.json**
   ```json
   {
     "version": 2,
     "builds": [
       {
         "src": "app.py",
         "use": "@vercel/python"
       }
     ],
     "routes": [
       {
         "src": "/(.*)",
         "dest": "app.py"
       }
     ]
   }
   ```

3. **Deploy**
   ```bash
   vercel
   ```

### Deploy to Heroku

1. **Install Heroku CLI**
   ```bash
   # Download from heroku.com/cli
   ```

2. **Create Procfile**
   ```
   web: python app.py
   ```

3. **Deploy**
   ```bash
   heroku create freshcart
   git push heroku main
   ```

## 🔧 Configuration

### Database Configuration
By default, the app uses SQLite. To use PostgreSQL:

```python
# In app.py, change:
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///freshcart.db'

# To:
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://user:password@localhost/freshcart'
```

### Secret Key
Change the secret key in production:
```python
app.config['SECRET_KEY'] = 'your-secret-key-here'
```

## 📱 Responsive Design

The website is fully responsive and works on:
- 📱 Mobile phones (320px+)
- 📱 Tablets (768px+)
- 💻 Desktops (1024px+)

## 🐛 Troubleshooting

### Database Issues
If you encounter database errors:
```bash
# Delete the database and restart
rm instance/freshcart.db
python app.py
```

### Port Already in Use
Change the port in app.py:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Use 5001 instead of 5000
```

### Images Not Loading
Ensure you have an internet connection as images are loaded from Unsplash.

## 📄 License

This project is created for educational purposes. Feel free to use and modify as needed.

## 👨‍💻 Author

Created by SuperNinja AI Agent

## 🙏 Acknowledgments

- Images from [Unsplash](https://unsplash.com)
- Icons from [Font Awesome](https://fontawesome.com)
- UI Framework: [Bootstrap 5](https://getbootstrap.com)

## 📞 Support

For issues or questions, please refer to the code comments or create an issue in the repository.

---

**Happy Shopping! 🛒**