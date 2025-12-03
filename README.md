# 🏦 HDFC Smart KYC Optimization Engine

> **Capstone Project**: Reducing Digital KYC Drop-Off Rates & Lifting Conversion

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-purple.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

---

## 📋 Problem Statement

HDFC Bank's digital KYC process faces a **high rejection rate** due to:

| Problem | Impact |
|---------|--------|
| 🔄 Duplicate KYC submissions | Wasted server resources |
| ⏱️ High response times (>15-20 sec) | Customer frustration |
| 📸 35% document scan failure rate | High drop-offs |
| ❌ Auto-rejection after 3 attempts | Customer loss |

**Current Flow Issues:**
- Customers who fail 3 scan attempts are **automatically rejected**
- Duplicate applications **waste server resources**
- No **rescue mechanism** for struggling users

---

## 💡 Solution: Smart KYC Engine

### Smart Feature 1: Duplicate Detection
```
Before: User submits → System processes → Rejects as duplicate → User frustrated
After:  User enters ID → System checks → Shows "Already on file!" → User happy
```

### Smart Feature 2: Rescue Mechanism
```
Before: Attempt 1 ❌ → Attempt 2 ❌ → Attempt 3 ❌ → REJECTED (customer lost!)
After:  Attempt 1 ❌ → Attempt 2 ❌ → Attempt 3 ❌ → VIDEO KYC OFFERED (customer saved!)
```

---

## 🚀 Features

| Feature | Description |
|---------|-------------|
| ✅ **Duplicate Detection** | Checks if KYC already exists before processing |
| ✅ **Rescue Mechanism** | Offers Video KYC instead of rejection |
| ✅ **Real-time Scan Simulation** | 35% failure rate (matching real-world data) |
| ✅ **Session Management** | Tracks attempts per user securely |
| ✅ **Professional UI** | HDFC-branded Bootstrap 5 interface |
| ✅ **REST API Backend** | Flask-powered JSON APIs |

---

## 📁 Project Structure

```
hdfc-1/
├── app.py                          # Flask Backend (Main Application)
├── requirements.txt                # Python Dependencies
├── Digital KYC_...csv             # Source Data (400 records)
│
├── templates/
│   ├── login.html                 # Customer ID Entry Page
│   ├── scanner.html               # Document Scanning Simulation
│   └── success.html               # KYC Success Page
│
├── static/
│   └── css/
│       └── style.css              # HDFC-branded Styling
│
└── README.md                       # This File
```

---

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.9 or higher
- pip (Python package manager)

### Step 1: Clone the Repository
```bash
git clone https://github.com/yourusername/hdfc-smart-kyc.git
cd hdfc-smart-kyc
```

### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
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

### Step 5: Open in Browser
```
http://127.0.0.1:5000
```

---

## 🎮 Demo Walkthrough

### Test Case 1: Duplicate Detection
1. Enter Customer ID: `2939630`
2. **Expected Result**: Green success box saying "Welcome Back! Your KYC application is already on file."
3. **Problem Solved**: User didn't waste time re-submitting!

### Test Case 2: Rescue Mechanism
1. Enter any new Customer ID: `1234567`
2. Click "Scan Now" until you fail 3 times
3. **Expected Result**: Instead of rejection, you see "Video KYC" option
4. **Problem Solved**: Customer rescued, not rejected!

### Test Case 3: Successful Scan
1. Enter Customer ID: `9999999`
2. Click "Scan Now" (65% chance of success)
3. **Expected Result**: Success message and proceed to completion

---

## 📊 Data Analysis Insights

From the 400 records in the CSV:

| Stage | Failure Rate | Records |
|-------|-------------|---------|
| Document Scan | 35% | 130 |
| Upload Document | 25% | 95 |
| KYC Check | 15% | 55 |
| Select Document Type | 15% | 52 |
| KYC Approved | 10% | 68 |

**Key Finding**: 16 customers hit "Maximum tries exceeded" - these are the ones our **Rescue Mechanism** would save!

---

## 🔌 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Redirect to login |
| `/login` | GET | Customer ID entry page |
| `/scanner` | GET | Document scanning page |
| `/success` | GET | KYC success page |
| `/api/check_user` | POST | Check for duplicates |
| `/api/simulate_scan` | POST | Simulate document scan |
| `/api/reset_attempts` | POST | Reset attempt counter |
| `/api/get_stats` | GET | Get KYC statistics |

---

## 🎯 Expected Outcomes Achieved

| Goal | How We Solved It |
|------|-----------------|
| ⬇️ Fewer Abandonments | Rescue mechanism offers Video KYC |
| ⏱️ Faster TAT | Early duplicate detection saves time |
| 👁️ Clearer Next Steps | Progressive UI with clear messaging |
| 🔄 Fewer Re-submissions | Duplicate check prevents redundant apps |

---

## 🛡️ Technologies Used

- **Backend**: Python 3.9+, Flask 3.0
- **Frontend**: HTML5, Bootstrap 5.3, JavaScript
- **Data**: Pandas for CSV processing
- **Styling**: Custom CSS with HDFC brand colors

---

## 📸 Screenshots

### Login Page
- Clean customer ID entry
- Duplicate detection display

### Scanner Page  
- Document scanning simulation
- Attempt counter (0/3)
- Rescue mechanism after 3 fails

### Success Page
- KYC completion confirmation
- Next steps information

---

## 👨‍💻 Author

**Student Capstone Project**  
Digital KYC Optimization for HDFC Bank

---

## 📄 License

This project is for educational purposes as part of a capstone project.

---

## 🙏 Acknowledgments

- HDFC Bank for the problem statement
- Flask & Bootstrap communities
- Course instructors for guidance
