# Pharmacy POS System

A full-featured point-of-sale system built with Django, designed for pharmacies. Supports wholesale and retail sales, inventory tracking, and role-based access control (RBAC). The system enables staff and managers to handle sales, track stock, and manage users securely.

## Features
- Sales & Transactions

- Retail and wholesale sales processing

- Automatic invoice generation

- Real-time stock updates after each sale

- Transaction history tracking

- Inventory Management

- Add, update, and remove products

- Stock quantity alerts for low inventory

- Categorize products by type and pricing

- User Management & RBAC

- Role-based access control (Admin, Staff)

- Admin can manage users, products, and sales

- Staff can process sales and view assigned data

- Secure authentication system

## Reports

- Sales reports by date, product, or category

- Inventory reports with stock levels

- Exportable data for analysis

- Interactive UI

- AJAX-based updates for smoother experience (optional, if used)

- Clean responsive interface using TailwindCSS

## Key Technical Highlights

- Django models and relationships for inventory, users, and sales

- RBAC implementation for secure access

- Dynamic forms for adding/updating products

- Clean separation of views, templates, and business logic

- Optional AJAX for fast UI interactions

## Tech Stack

Backend: Python, Django
Frontend: HTML, TailwindCSS, JavaScript, AJAX
Database: PostgreSQL (or SQLite if used)

## Screenshots

![Drug addition](screenshots/add_drugs.png)
![Drug list](screenshots/listofdrugs.png)
![Role based login](screenshots/login_page.png)
![Sales](screenshots/sales.png)

## Installation
# Clone the repository
```bash
git clone https://github.com/yourusername/pharmacy-pos.git
cd pharmacy-pos
```

# Create virtual environment
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

# Install dependencies
```bash
pip install -r requirements.txt
```

# Apply migrations
```bash
python manage.py migrate
```

# Run development server
```bash
python manage.py runserver
```