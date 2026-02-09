from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime

# ------------------------------------
# App setup
# ------------------------------------
app = Flask(__name__)
CORS(app)

# ------------------------------------
# Seed Data
# ------------------------------------

authors = [
    {"id": 1, "name": "Priya Sharma", "email": "priya@email.com", "bank": "1234567890", "ifsc": "HDFC0001234"},
    {"id": 2, "name": "Rahul Verma", "email": "rahul@email.com", "bank": "0987654321", "ifsc": "ICIC0005678"},
    {"id": 3, "name": "Anita Desai", "email": "anita@email.com", "bank": "5678901234", "ifsc": "SBIN0009012"},
]

books = [
    {"id": 1, "title": "The Silent River", "author_id": 1, "royalty": 45},
    {"id": 2, "title": "Midnight in Mumbai", "author_id": 1, "royalty": 60},
    {"id": 3, "title": "Code & Coffee", "author_id": 2, "royalty": 75},
    {"id": 4, "title": "Startup Diaries", "author_id": 2, "royalty": 50},
    {"id": 5, "title": "Poetry of Pain", "author_id": 2, "royalty": 30},
    {"id": 6, "title": "Garden of Words", "author_id": 3, "royalty": 40},
]

sales = [
    {"book_id": 1, "quantity": 25, "date": "2025-01-05"},
    {"book_id": 1, "quantity": 40, "date": "2025-01-12"},
    {"book_id": 2, "quantity": 15, "date": "2025-01-08"},
    {"book_id": 3, "quantity": 60, "date": "2025-01-03"},
    {"book_id": 3, "quantity": 45, "date": "2025-01-15"},
    {"book_id": 4, "quantity": 30, "date": "2025-01-10"},
    {"book_id": 5, "quantity": 20, "date": "2025-01-18"},
    {"book_id": 6, "quantity": 10, "date": "2025-01-20"},
]

withdrawals = []

# ------------------------------------
# Helper Functions (LOGIC)
# ------------------------------------

def calculate_earnings(author_id):
    total = 0
    for book in books:
        if book["author_id"] == author_id:
            for sale in sales:
                if sale["book_id"] == book["id"]:
                    total += sale["quantity"] * book["royalty"]
    return total


def total_withdrawn(author_id):
    return sum(w["amount"] for w in withdrawals if w["author_id"] == author_id)

# ------------------------------------
# API Endpoints
# ------------------------------------

@app.route("/authors", methods=["GET"])
def get_authors():
    result = []
    for a in authors:
        earnings = calculate_earnings(a["id"])
        withdrawn = total_withdrawn(a["id"])
        result.append({
            "id": a["id"],
            "name": a["name"],
            "total_earnings": earnings,
            "current_balance": earnings - withdrawn
        })
    return jsonify(result)


@app.route("/authors/<int:author_id>", methods=["GET"])
def get_author(author_id):
    author = next((a for a in authors if a["id"] == author_id), None)
    if not author:
        return jsonify({"error": "Author not found"}), 404

    earnings = calculate_earnings(author_id)
    withdrawn = total_withdrawn(author_id)

    author_books = []
    for book in books:
        if book["author_id"] == author_id:
            sold = sum(s["quantity"] for s in sales if s["book_id"] == book["id"])
            author_books.append({
                "id": book["id"],
                "title": book["title"],
                "royalty_per_sale": book["royalty"],
                "total_sold": sold,
                "total_royalty": sold * book["royalty"]
            })

    return jsonify({
        "id": author["id"],
        "name": author["name"],
        "email": author["email"],
        "total_books": len(author_books),
        "total_earnings": earnings,
        "current_balance": earnings - withdrawn,
        "books": author_books
    })


@app.route("/authors/<int:author_id>/sales", methods=["GET"])
def author_sales(author_id):
    author_books = [b["id"] for b in books if b["author_id"] == author_id]

    result = []
    for s in sales:
        if s["book_id"] in author_books:
            book = next(b for b in books if b["id"] == s["book_id"])
            result.append({
                "book_title": book["title"],
                "quantity": s["quantity"],
                "royalty_earned": s["quantity"] * book["royalty"],
                "sale_date": s["date"]
            })

    result.sort(key=lambda x: x["sale_date"], reverse=True)
    return jsonify(result)


@app.route("/withdrawals", methods=["POST"])
def create_withdrawal():
    data = request.json
    author_id = data.get("author_id")
    amount = data.get("amount")

    author = next((a for a in authors if a["id"] == author_id), None)
    if not author:
        return jsonify({"error": "Author not found"}), 404

    if amount < 500:
        return jsonify({"error": "Minimum withdrawal is ₹500"}), 400

    earnings = calculate_earnings(author_id)
    withdrawn = total_withdrawn(author_id)
    balance = earnings - withdrawn

    if amount > balance:
        return jsonify({"error": "Insufficient balance"}), 400

    withdrawal = {
        "id": len(withdrawals) + 1,
        "author_id": author_id,
        "amount": amount,
        "status": "pending",
        "created_at": datetime.now().isoformat()
    }

    withdrawals.append(withdrawal)

    return jsonify({
        "message": "Withdrawal created",
        "new_balance": balance - amount,
        "withdrawal": withdrawal
    }), 201


@app.route("/authors/<int:author_id>/withdrawals", methods=["GET"])
def get_withdrawals(author_id):
    result = [w for w in withdrawals if w["author_id"] == author_id]
    result.sort(key=lambda x: x["created_at"], reverse=True)
    return jsonify(result)

# ------------------------------------
# Run App
# ------------------------------------
if __name__ == "__main__":
    app.run(debug=True)