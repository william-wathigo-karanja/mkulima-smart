# run_app.py - Enhanced version with SMS
from flask import Flask, render_template, request, jsonify
import json
import os
from datetime import date
from sms_service import sms_service

class MkulimaSmart:
    def __init__(self):
        self.data_file = "data/crop_prices.json"
        self.ensure_data_file_exists()
        self.crop_prices = self.load_crop_prices()
    
    def ensure_data_file_exists(self):
        os.makedirs("data", exist_ok=True)
        if not os.path.exists(self.data_file):
            initial_data = {
                "MAIZE": {"price": 50, "unit": "KG", "last_updated": str(date.today())},
                "BEANS": {"price": 120, "unit": "KG", "last_updated": str(date.today())},
                "TOMATO": {"price": 80, "unit": "KG", "last_updated": str(date.today())},
                "POTATO": {"price": 60, "unit": "KG", "last_updated": str(date.today())},
                "SUGARCANE": {"price": 3000, "unit": "TONNE", "last_updated": str(date.today())},
                "COFFEE": {"price": 200, "unit": "KG", "last_updated": str(date.today())},
                "TEA": {"price": 150, "unit": "KG", "last_updated": str(date.today())}
            }
            self.save_crop_prices(initial_data)
    
    def load_crop_prices(self):
        try:
            with open(self.data_file, "r") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}
    
    def save_crop_prices(self, prices=None):
        if prices is None:
            prices = self.crop_prices
        with open(self.data_file, "w") as f:
            json.dump(prices, f, indent=2)
    
    def get_crop_price(self, crop_name):
        crop_name = crop_name.upper().strip()
        
        if crop_name in self.crop_prices:
            crop_data = self.crop_prices[crop_name]
            return f"{crop_name}: KES {crop_data['price']} per {crop_data['unit']}"
        else:
            # Fuzzy matching for similar crops
            similar_crops = []
            for available_crop in self.crop_prices.keys():
                if crop_name in available_crop or available_crop in crop_name:
                    similar_crops.append(available_crop)
            
            if similar_crops:
                suggestions = ", ".join(similar_crops)
                return f"Crop '{crop_name}' not found. Did you mean: {suggestions}?"
            else:
                available_crops = ", ".join(self.crop_prices.keys())
                return f"Crop '{crop_name}' not found. Available crops: {available_crops}"
    
    def update_crop_price(self, crop_name, new_price, unit="KG"):
        crop_name = crop_name.upper().strip()
        self.crop_prices[crop_name] = {
            "price": new_price,
            "unit": unit,
            "last_updated": str(date.today())
        }
        self.save_crop_prices()
        return f"Price for {crop_name} updated successfully!"
    
    def handle_sms_request(self, phone_number, message):
        message = message.upper().strip()
        stop_words = ["PRICE", "OF", "GET", "FIND", "CHECK", "WHAT", "IS", "THE"]
        
        for word in stop_words:
            message = message.replace(word, "")
        
        crop_name = message.strip()
        
        if not crop_name:
            return "Please specify a crop. Example: 'MAIZE'"
        
        response = self.get_crop_price(crop_name)
        return response

# Create Flask app
app = Flask(__name__)
mkulima_system = MkulimaSmart()

@app.route('/')
def index():
    return render_template('index.html', prices=mkulima_system.crop_prices)

@app.route('/api/price/<crop_name>')
def get_price_api(crop_name):
    result = mkulima_system.get_crop_price(crop_name)
    return jsonify({"crop": crop_name, "result": result})

@app.route('/api/prices')
def get_all_prices():
    return jsonify(mkulima_system.crop_prices)

@app.route('/api/update_price', methods=['POST'])
def update_price():
    data = request.get_json()
    crop_name = data.get('crop_name')
    new_price = data.get('new_price')
    
    if not crop_name or not new_price:
        return jsonify({"error": "Crop name and price are required"}), 400
    
    result = mkulima_system.update_crop_price(crop_name, new_price)
    return jsonify({"message": result})

@app.route('/api/send_sms', methods=['POST'])
def send_sms():
    """Send an SMS using Africa's Talking"""
    data = request.get_json()
    phone_number = data.get('phone_number')
    message = data.get('message')
    
    if not phone_number or not message:
        return jsonify({"error": "Phone number and message are required"}), 400
    
    # Validate Kenyan phone number format
    if not phone_number.startswith('+254') and not phone_number.startswith('254'):
        return jsonify({"error": "Please use Kenyan phone number format: +2547XXXXXX"}), 400
    
    try:
        response = sms_service.send_sms(phone_number, message)
        return jsonify({"status": "success", "response": response})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/sms_demo')
def sms_demo():
    """Demo page for testing SMS functionality"""
    return """
    <html>
        <body>
            <h1>📱 SMS Demo</h1>
            <input type="text" id="phone" placeholder="+254711123456" value="+254711123456">
            <input type="text" id="message" placeholder="maize" value="maize">
            <button onclick="sendSMS()">Send Test SMS</button>
            <div id="result"></div>
            <script>
                async function sendSMS() {
                    const response = await fetch('/api/send_sms', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({
                            phone_number: document.getElementById('phone').value,
                            message: document.getElementById('message').value
                        })
                    });
                    const result = await response.json();
                    document.getElementById('result').innerHTML = JSON.stringify(result);
                }
            </script>
        </body>
    </html>
    """

if __name__ == '__main__':
    print("🌱 Starting Mkulima Smart Server...")
    print("📊 Available crops:", list(mkulima_system.crop_prices.keys()))
    print("📱 SMS Service:", "Active" if sms_service.sms else "Demo Mode")
    print("🌐 Server: http://localhost:5000")
    print("📧 SMS Demo: http://localhost:5000/sms_demo")
    print("🛑 Press Ctrl+C to stop the server")
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)