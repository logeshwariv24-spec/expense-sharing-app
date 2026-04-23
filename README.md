# 💸 Expense Sharing App

A Python CLI application to split and track expenses among friends — inspired by Google Pay expense sharing.

---

## 🚀 Features

- Add multiple users
- Add expenses with descriptions and amounts
- **Equal split** among all or selected users
- **Custom split** with manual amounts
- View net balances (who owes whom)
- Smart **settlement plan** (minimum transactions to settle up)
- Full transaction history
- Per-user summary
- Data saved to `expenses_data.json` (persists between sessions)

---

## 🛠️ Requirements

- Python 3.6+
- No external libraries needed (uses only built-in modules)

---

## ▶️ How to Run

```bash
python expense_app.py
```

---

## 📖 Usage Example

```
1. Add users: Alice, Bob, Charlie
2. Alice pays ₹300 for dinner → split equally → each owes ₹100
3. Bob pays ₹200 for movie → split equally → each owes ~₹66.67
4. View balances → see who owes whom
5. Settlement plan shows minimum payments to clear all debts
```

---

## 📁 File Structure

```
expense_sharing/
│
├── expense_app.py       # Main application
├── expenses_data.json   # Auto-generated data file
└── README.md            # This file
```

---

## 📤 Submission

- Submit as ZIP or GitHub repository
- Include this README
- Run the app and take screenshots for demo
