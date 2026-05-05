from flask import Flask, render_template, request, jsonify, send_from_directory
import json
import os
from datetime import datetime

app = Flask(__name__, static_folder='.', static_url_path='')

DATA_FILE = "dulieu_chitieu_gui.json"

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {"transactions": [], "budgets": {}}
    return {"transactions": [], "budgets": {}}

def save_data(data):
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        return True
    except Exception:
        return False

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/api/transactions', methods=['GET'])
def get_transactions():
    data = load_data()
    return jsonify(data.get("transactions", []))

@app.route('/api/transactions', methods=['POST'])
def add_transaction():
    new_t = request.json
    data = load_data()
    
    # Generate ID if not present
    if "id" not in new_t:
        new_t["id"] = datetime.now().strftime("%Y%m%d%H%M%S")
    
    # Map fields if necessary (Web uses amount, category, date, note, type)
    # Python GUI uses so_tien, danh_muc, ngay, ghi_chu, loai
    # Let's standardize to the Python format for the JSON file
    
    tx = {
        "id": new_t.get("id"),
        "loai": new_t.get("type"),
        "so_tien": float(new_t.get("amount", 0)),
        "danh_muc": new_t.get("category"),
        "ngay": new_t.get("date"),
        "ghi_chu": new_t.get("note")
    }
    
    data["transactions"].append(tx)
    save_data(data)
    return jsonify({"status": "success", "transaction": tx})

@app.route('/api/transactions/<id>', methods=['DELETE'])
def delete_transaction(id):
    data = load_data()
    data["transactions"] = [t for t in data["transactions"] if t.get("id") != id]
    save_data(data)
    return jsonify({"status": "success"})

@app.route('/api/budgets', methods=['GET'])
def get_budgets():
    data = load_data()
    return jsonify(data.get("budgets", {}))

@app.route('/api/stats', methods=['GET'])
def get_stats():
    data = load_data()
    transactions = data.get("transactions", [])
    
    total_balance = sum(t["so_tien"] if t["loai"] == "thu" else -t["so_tien"] for t in transactions)
    
    return jsonify({
        "total_balance": total_balance,
        "transaction_count": len(transactions)
    })

if __name__ == '__main__':
    print("Server is running at http://localhost:5000")
    app.run(debug=True, port=5000)
