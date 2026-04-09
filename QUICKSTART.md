# FreshCart - Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies
```bash
cd FreshCart
pip install -r requirements.txt
```

### Step 2: Run the Application
```bash
python app.py
```

### Step 3: Access the Website
Open your browser and go to:
```
http://localhost:5001
```

## 👤 Login Credentials

### Admin Account
- **Username**: `admin`
- **Password**: `admin123`

### User Account
- Click "Register" to create a new account
- Or use the admin account to test all features

## 🎯 Key Features to Try

1. **Browse Products**: Click on categories or use the search bar
2. **Add to Cart**: Click "Add" button on any product
3. **Voice Search**: Click the microphone icon and speak
4. **Dark Mode**: Click the moon icon in the navbar
5. **Wishlist**: Click the heart icon on products
6. **Checkout**: Go to cart and proceed to checkout
7. **Subscriptions**: Explore subscription plans
8. **Admin Dashboard**: Login as admin to manage products and orders

## 🎫 Coupon Codes

Try these coupon codes at checkout:
- `FRESH10` - 10% off on orders above ₹500
- `SAVE50` - ₹50 off on orders above ₹300
- `WELCOME20` - 20% off on orders above ₹200

## 📱 Mobile Access

The website is fully responsive! Try it on your mobile device by accessing the same URL.

## 🛠️ Troubleshooting

### Port Already in Use
If port 5001 is busy, change the port in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5002)
```

### Database Issues
Delete the database and restart:
```bash
rm instance/freshcart.db
python app.py
```

## 📚 Full Documentation

For detailed information, see [README.md](README.md)

---

**Happy Shopping! 🛒**