"""
Google Pay Style Expense Sharing Application
"""

import json
import os
from datetime import datetime


DATA_FILE = "expenses_data.json"


def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"users": [], "expenses": [], "transactions": []}


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def add_user(data):
    name = input("Enter user name: ").strip()
    if not name:
        print("Name cannot be empty.")
        return
    if name in data["users"]:
        print(f"User '{name}' already exists.")
        return
    data["users"].append(name)
    save_data(data)
    print(f"✅ User '{name}' added successfully!")


def list_users(data):
    if not data["users"]:
        print("No users found. Please add users first.")
        return
    print("\n👥 Users:")
    for i, user in enumerate(data["users"], 1):
        print(f"  {i}. {user}")


def add_expense(data):
    if len(data["users"]) < 2:
        print("Need at least 2 users to add an expense.")
        return

    list_users(data)
    paid_by = input("\nWho paid? Enter name: ").strip()
    if paid_by not in data["users"]:
        print(f"User '{paid_by}' not found.")
        return

    description = input("Expense description: ").strip()
    if not description:
        print("Description cannot be empty.")
        return

    try:
        amount = float(input("Total amount (₹): "))
        if amount <= 0:
            print("Amount must be positive.")
            return
    except ValueError:
        print("Invalid amount.")
        return

    print("\nSplit type:")
    print("  1. Equal split among all users")
    print("  2. Equal split among selected users")
    print("  3. Custom split (enter amounts)")
    choice = input("Choose (1/2/3): ").strip()

    splits = {}

    if choice == "1":
        share = round(amount / len(data["users"]), 2)
        for user in data["users"]:
            splits[user] = share

    elif choice == "2":
        print("Select users to split among (comma separated names):")
        selected = [u.strip() for u in input().split(",")]
        invalid = [u for u in selected if u not in data["users"]]
        if invalid:
            print(f"Unknown users: {invalid}")
            return
        share = round(amount / len(selected), 2)
        for user in selected:
            splits[user] = share

    elif choice == "3":
        print(f"Enter custom amounts for each user (must total ₹{amount}):")
        total_custom = 0
        for user in data["users"]:
            try:
                amt = float(input(f"  {user}: ₹"))
                splits[user] = amt
                total_custom += amt
            except ValueError:
                print("Invalid input.")
                return
        if round(total_custom, 2) != round(amount, 2):
            print(f"❌ Custom amounts total ₹{total_custom:.2f} but expense is ₹{amount:.2f}. Must match!")
            return
    else:
        print("Invalid choice.")
        return

    expense = {
        "id": len(data["expenses"]) + 1,
        "description": description,
        "amount": amount,
        "paid_by": paid_by,
        "splits": splits,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M")
    }
    data["expenses"].append(expense)
    save_data(data)
    print(f"\n✅ Expense '{description}' of ₹{amount:.2f} added!")
    print(f"   Paid by: {paid_by}")
    print("   Split:")
    for user, amt in splits.items():
        print(f"     {user}: ₹{amt:.2f}")


def calculate_balances(data):
    """
    Returns a dict of {user: net_balance}
    Positive = others owe this user
    Negative = this user owes others
    """
    balances = {user: 0.0 for user in data["users"]}

    for expense in data["expenses"]:
        paid_by = expense["paid_by"]
        splits = expense["splits"]
        for user, share in splits.items():
            if user == paid_by:
                balances[paid_by] += (expense["amount"] - share)
            else:
                balances[paid_by] += 0  # already added above
                balances[user] -= share

        # Recalculate: payer gets credit for what others owe
        # Reset and redo cleanly
    balances = {user: 0.0 for user in data["users"]}
    for expense in data["expenses"]:
        paid_by = expense["paid_by"]
        total = expense["amount"]
        splits = expense["splits"]
        # Payer paid 'total', but only owes their own share
        balances[paid_by] += total  # they spent this
        for user, share in splits.items():
            balances[user] -= share  # everyone owes their share

    return balances


def show_balances(data):
    if not data["users"]:
        print("No users found.")
        return
    if not data["expenses"]:
        print("No expenses yet.")
        return

    balances = calculate_balances(data)

    print("\n💰 Current Balances:")
    print("-" * 35)
    for user, balance in balances.items():
        if balance > 0.01:
            print(f"  ✅ {user} is OWED ₹{balance:.2f}")
        elif balance < -0.01:
            print(f"  ❌ {user} OWES ₹{abs(balance):.2f}")
        else:
            print(f"  ⚖️  {user} is SETTLED UP")

    # Simplify debts
    print("\n📋 Settlement Plan:")
    print("-" * 35)
    creditors = {u: b for u, b in balances.items() if b > 0.01}
    debtors = {u: -b for u, b in balances.items() if b < -0.01}

    creditors = dict(sorted(creditors.items(), key=lambda x: -x[1]))
    debtors = dict(sorted(debtors.items(), key=lambda x: -x[1]))

    cred_list = list(creditors.items())
    debt_list = list(debtors.items())

    ci, di = 0, 0
    settlements = []
    cred_list = [[u, b] for u, b in cred_list]
    debt_list = [[u, b] for u, b in debt_list]

    while ci < len(cred_list) and di < len(debt_list):
        creditor, credit = cred_list[ci]
        debtor, debt = debt_list[di]
        settle = min(credit, debt)
        settlements.append((debtor, creditor, settle))
        cred_list[ci][1] -= settle
        debt_list[di][1] -= settle
        if cred_list[ci][1] < 0.01:
            ci += 1
        if debt_list[di][1] < 0.01:
            di += 1

    if settlements:
        for debtor, creditor, amount in settlements:
            print(f"  👉 {debtor} pays {creditor} ₹{amount:.2f}")
    else:
        print("  🎉 Everyone is settled up!")


def view_history(data):
    if not data["expenses"]:
        print("No expenses recorded yet.")
        return

    print(f"\n📜 Transaction History ({len(data['expenses'])} expenses):")
    print("=" * 50)
    for exp in data["expenses"]:
        print(f"\n  #{exp['id']} | {exp['date']}")
        print(f"  📌 {exp['description']}")
        print(f"  💳 Paid by: {exp['paid_by']} | Total: ₹{exp['amount']:.2f}")
        print("  Split:")
        for user, amt in exp["splits"].items():
            print(f"    - {user}: ₹{amt:.2f}")


def user_summary(data):
    if not data["users"]:
        print("No users found.")
        return
    list_users(data)
    name = input("\nEnter user name for summary: ").strip()
    if name not in data["users"]:
        print("User not found.")
        return

    print(f"\n📊 Summary for {name}:")
    print("=" * 40)

    paid_expenses = [e for e in data["expenses"] if e["paid_by"] == name]
    involved_expenses = [e for e in data["expenses"] if name in e["splits"]]

    total_paid = sum(e["amount"] for e in paid_expenses)
    total_share = sum(e["splits"].get(name, 0) for e in involved_expenses)

    print(f"  Total paid:       ₹{total_paid:.2f}")
    print(f"  Total share owed: ₹{total_share:.2f}")
    print(f"  Net balance:      ₹{total_paid - total_share:.2f}")

    if paid_expenses:
        print(f"\n  Expenses paid ({len(paid_expenses)}):")
        for e in paid_expenses:
            print(f"    - {e['description']}: ₹{e['amount']:.2f} on {e['date']}")


def main():
    print("=" * 50)
    print("  💸 Expense Sharing App  ")
    print("=" * 50)

    data = load_data()

    while True:
        print("\n📋 MENU:")
        print("  1. Add User")
        print("  2. View Users")
        print("  3. Add Expense")
        print("  4. View Balances & Settlement")
        print("  5. Transaction History")
        print("  6. User Summary")
        print("  0. Exit")

        choice = input("\nEnter choice: ").strip()

        if choice == "1":
            add_user(data)
        elif choice == "2":
            list_users(data)
        elif choice == "3":
            add_expense(data)
        elif choice == "4":
            show_balances(data)
        elif choice == "5":
            view_history(data)
        elif choice == "6":
            user_summary(data)
        elif choice == "0":
            print("\n👋 Goodbye!")
            break
        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    main()
