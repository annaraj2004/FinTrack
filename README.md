# Expense Tracker

A professional, fully functional **Personal Expense Tracker Web Application** built with **Python**, **Django**, **MySQL**, **HTML5**, **CSS3**, and **Vanilla JavaScript**.

Developed as a portfolio project to demonstrate Python Full Stack Development skills.

---

## 📋 Project Overview

Expense Tracker helps users manage their personal finances by recording income and expense transactions, categorizing them, and providing insightful summaries and reports — all through a clean, modern web interface.

---

## ✨ Features

| Feature | Description |
|---|---|
| User Registration & Login | Secure account creation with password validation |
| Session Authentication | Django session-based login/logout |
| Dashboard | Financial summary cards + monthly overview |
| Add Transactions | Record income and expense with category |
| View Transactions | Paginated table with income/expense visual distinction |
| Edit Transactions | Modify any existing transaction |
| Delete Transactions | With confirmation dialog |
| Search | Search by title, category, description |
| Filter | Filter by type, category, date range |
| Reports | Monthly totals and category-wise expense breakdown |
| Admin Panel | Django built-in admin for superusers |

---

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.10+, Django 4.2 |
| Database | MySQL 8.0 |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Auth | Django built-in authentication |
| ORM | Django ORM + raw SQL for reports |

---

## 📁 Project Structure

```
expense_tracker/
│
├── ExpenseTracker/          # Django project package
│   ├── settings.py          # Project settings (configure DB here)
│   ├── urls.py              # Root URL configuration
│   ├── wsgi.py
│   └── asgi.py
│
├── Tracker/                 # Main Django application
│   ├── models.py            # Expense model
│   ├── views.py             # All view functions
│   ├── forms.py             # Django forms
│   ├── urls.py              # App URL patterns
│   ├── admin.py             # Admin configuration
│   ├── tests.py             # Unit tests
│   └── migrations/          # Database migrations
│
├── templates/               # HTML templates
│   ├── base.html
│   ├── dashboard.html
│   ├── transactions.html
│   ├── add_transaction.html
│   ├── edit_transaction.html
│   ├── reports.html
│   ├── login.html
│   └── register.html
│
├── static/
│   ├── css/style.css        # Custom CSS
│   └── js/script.js         # Vanilla JavaScript
│
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 📦 Prerequisites

- Python 3.10 or higher
- MySQL 8.0 or higher
- MySQL Workbench (recommended)
- Git
- VS Code or any editor

---

## 🚀 Setup & Installation (Windows)

### STEP 1 — Create Virtual Environment
```cmd
python -m venv venv
```

### STEP 2 — Activate Virtual Environment
```cmd
venv\Scripts\activate
```

### STEP 3 — Install Dependencies
```cmd
pip install -r requirements.txt
```

> **Note:** If `mysqlclient` fails to install, download the appropriate `.whl` file from https://www.lfd.uci.edu/~gohlke/pythonlibs/#mysqlclient and install it manually:
> ```cmd
> pip install mysqlclient‑2.2.0‑cp310‑cp310‑win_amd64.whl
> ```

---

## 🗄️ Database Setup

### STEP 4 — Create MySQL Database

Open MySQL Workbench or MySQL Command Line and run:

```sql
CREATE DATABASE expense_tracker CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### STEP 5 — Configure Database Credentials

Open `ExpenseTracker/settings.py` and update the database section:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'expense_tracker',
        'USER': 'root',
        'PASSWORD': 'YOUR_ACTUAL_MYSQL_PASSWORD',  # <-- Change this
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

---

## ⚙️ Running the Application

### STEP 6 — Verify Configuration
```cmd
python manage.py check
```

### STEP 7 — Create Migrations
```cmd
python manage.py makemigrations
```

### STEP 8 — Apply Migrations
```cmd
python manage.py migrate
```

### STEP 9 — Create Superuser (Admin)
```cmd
python manage.py createsuperuser
```

### STEP 10 — Start Development Server
```cmd
python manage.py runserver
```

---

## 🌐 Application URLs

| URL | Description |
|---|---|
| `http://127.0.0.1:8000/` | Homepage → redirects to login |
| `http://127.0.0.1:8000/register/` | User registration |
| `http://127.0.0.1:8000/login/` | User login |
| `http://127.0.0.1:8000/dashboard/` | Financial dashboard |
| `http://127.0.0.1:8000/transactions/` | View all transactions |
| `http://127.0.0.1:8000/add/` | Add new transaction |
| `http://127.0.0.1:8000/edit/<id>/` | Edit transaction |
| `http://127.0.0.1:8000/delete/<id>/` | Delete transaction |
| `http://127.0.0.1:8000/reports/` | Financial reports |
| `http://127.0.0.1:8000/admin/` | Django admin panel |

---

## 🧪 Running Tests

```cmd
python manage.py test Tracker
```

---

## 📸 Screenshots

> _Add screenshots here after running the application_

- Dashboard
- Transactions List
- Add Transaction Form
- Reports Page

---

## 🔮 Future Improvements

- Export transactions to CSV/PDF
- Email notifications for budget limits
- Multi-currency support
- Budget goal setting
- Recurring transaction automation
- Charts using vanilla JS canvas

---

## 🔐 GitHub Upload

```cmd
git init
git add .
git commit -m "Initial commit: Expense Tracker Django application"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/expense-tracker.git
git push -u origin main
```

---

## 👤 Author

Developed as a Python Full Stack Developer portfolio project.

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).
