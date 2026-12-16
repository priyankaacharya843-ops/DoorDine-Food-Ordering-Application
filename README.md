# DoorDine-Food-Ordering-Application
# 🍜 DoorDine — Restaurant Management & Food Ordering System

> Delivering hot & fresh, daily.

DoorDine is a full-stack food ordering web application where customers can sign up, order from local kitchens, and track their orders, while restaurant-side modules handle menu, cart, and inventory management. It is built with **Python, Django, and Django REST Framework**, backed by a **MySQL** database.

## 🚀 Live Demo

**[https://doordine-food-ordering-application-1.onrender.com/](https://doordine-food-ordering-application-1.onrender.com/)**

> If the app has been idle, the first load may take a few seconds to wake up.

## ✨ Features

- **User accounts** — sign up with username, email, mobile number, and delivery address; sign in securely
- **Authentication & authorization** — role-based access control so customers and restaurant-side users only reach what they are allowed to
- **Food ordering** — browse menu items from local kitchens and place orders
- **Cart management** — add, update, and remove items before checkout
- **Order tracking & reorder** — follow an order's progress and reorder past meals quickly
- **Inventory management** — keep menu items and stock up to date
- **RESTful APIs** — backend functionality exposed through Django REST Framework
- **Data validation** — validated inputs and well-structured relational schemas through Django ORM

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| Language | Python |
| Backend | Django, Django REST Framework (DRF), Django ORM |
| Database | MySQL |
| Frontend | HTML5, CSS3, JavaScript |
| Testing | PyTest |
| Version Control | Git, GitHub |
| Deployment | Render |

## 📦 Getting Started (Local Setup)

### Prerequisites

- Python 3.9+
- MySQL Server
- Git

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/<your-repo-name>.git
cd <your-repo-name>
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the database

Create a MySQL database for the project:

```sql
CREATE DATABASE doordine;
```

Then update the `DATABASES` settings in your Django settings file (or your environment variables) with your MySQL username, password, host, and database name.

### 5. Apply migrations

```bash
python manage.py migrate
```

### 6. (Optional) Create an admin user

```bash
python manage.py createsuperuser
```

### 7. Run the development server

```bash
python manage.py runserver
```

Open **http://127.0.0.1:8000/** in your browser.

## 🧪 Running Tests

```bash
pytest
```

## 🔐 Security Notes

- Passwords are handled through Django's built-in authentication system
- Access to features is controlled through role-based authorization
- Keep secrets (such as `SECRET_KEY` and database credentials) in environment variables — never commit them to the repository

## 🧠 What I Learned

- Designing relational schemas and writing optimized queries with Django ORM and MySQL
- Building RESTful APIs with Django REST Framework
- Implementing authentication, authorization, and role-based access control
- Debugging and troubleshooting issues across development and deployment
- Writing unit tests with PyTest and using Git/GitHub for version control and code review

## 👩‍💻 Author

**Priyanka**

- LinkedIn: [priyanka-acharya](https://www.linkedin.com/in/priyanka-acharya-7600302b8)
- Email: priyankaacharya843@gmail.com

---

⭐ If you found this project useful, consider giving it a star!
