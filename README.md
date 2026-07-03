# 🏦 Enterprise Banking System

A robust and scalable Enterprise Banking System built using **FastAPI**, **SQLAlchemy**, and **MySQL**. This project provides a complete backend solution for managing banking operations including authentication, customer management, accounts, transactions, loans, cards, employees, notifications, reports, and security features.

---

## 🚀 Features

### 🔐 Authentication & Security
- User Registration
- Login with JWT Authentication
- Refresh Token
- Forgot Password
- Reset Password
- Multi-Factor Authentication (OTP)
- Role-Based Access Control (RBAC)
- Account Locking
- Login History
- Audit Logs
- API Rate Limiting
- IP Tracking

### 👤 Customer Management
- Customer CRUD Operations
- KYC Management
- Address Management
- Nominee Management
- Customer Document Management

### 💳 Account Management
- Create Bank Accounts
- Joint Accounts
- Fixed Deposits
- Recurring Deposits
- Freeze/Activate/Close Accounts

### 💸 Transaction Management
- Deposit Money
- Withdraw Money
- Fund Transfer
- Beneficiary Management
- Scheduled Transfers

### 💰 Loan Management
- Apply for Loans
- Approve/Reject Loans
- Loan Repayment Management

### 💳 Card Management
- Debit Card Management
- Credit Card Management
- Activate/Block Cards

### 🏢 Branch Management
- Branch CRUD Operations
- Employee Assignment
- Branch Reports

### 👨‍💼 Employee Management
- Employee CRUD
- Attendance Management
- Leave Management
- Payroll Management

### 🔔 Notification Management
- In-App Notifications
- Email Notifications (Mock)
- SMS Notifications (Mock)
- Push Notifications (Mock)

### 📊 Reports & Dashboard
- Admin Dashboard
- Customer Dashboard
- Revenue Reports
- Transaction Reports
- Loan Reports
- Fraud Reports

### 📂 Advanced Features
- File Upload
- PDF Statement Generation
- CSV Export
- Docker Support
- Unit Testing
- Integration Testing
- CI/CD Pipeline
- API Versioning

---

## 🛠️ Tech Stack

- **Backend:** FastAPI
- **Database:** MySQL
- **ORM:** SQLAlchemy
- **Authentication:** JWT
- **Validation:** Pydantic
- **Server:** Uvicorn
- **Containerization:** Docker
- **Testing:** Pytest
- **CI/CD:** GitHub Actions

---

## 📁 Project Structure

```text
Enterprise_Banking_System/
│
├── app/
│   ├── api/
│   │   └── v1/endpoints/
│   ├── core/
│   ├── models/
│   ├── schemas/
│   ├── services/
│   ├── utils/
│   └── main.py
│
├── uploads/
├── exports/
├── tests/
├── .github/workflows/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── README.md
└── .env
```

---

## ⚙️ Installation

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/Enterprise_Banking_System.git
cd Enterprise_Banking_System
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

### 3. Activate Virtual Environment

#### Windows

```bash
venv\Scripts\activate
```

#### Linux/Mac

```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 🗄️ Database Configuration

Create a `.env` file in the root directory.

```env
DATABASE_URL=mysql+pymysql://root:password@localhost/enterprise_banking_db

SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
```

Create the database in MySQL:

```sql
CREATE DATABASE enterprise_banking_db;
```

---

## ▶️ Run the Application

```bash
uvicorn app.main:app --reload
```

Application URL:

```text
http://127.0.0.1:8000
```

Swagger Documentation:

```text
http://127.0.0.1:8000/docs
```

ReDoc Documentation:

```text
http://127.0.0.1:8000/redoc
```

---

## 🐳 Docker Support

### Build Docker Image

```bash
docker build -t enterprise-banking .
```

### Run Docker Container

```bash
docker run -d -p 8000:8000 --name enterprise-banking-api enterprise-banking
```

---

## 🧪 Running Tests

Run all tests:

```bash
pytest
```

---

## 🔄 API Versioning

All APIs are versioned under:

```text
/ api / v1
```

Example:

```text
/auth/login
/customers/
/accounts/
```

---

## 🔑 Default Roles

- SUPER_ADMIN
- ADMIN
- EMPLOYEE
- CUSTOMER

---

## 📌 Sample API Modules

- Authentication APIs
- Customer APIs
- Account APIs
- Transaction APIs
- Loan APIs
- Card APIs
- Employee APIs
- Branch APIs
- Notification APIs
- Dashboard APIs
- Security APIs
- Report APIs

---

## 👨‍💻 Author

**Akhil**

---

## 📄 License

This project is developed for educational and portfolio purposes.