from flask import Flask, render_template, request, jsonify
from mkulima_app import MkulimaSmart
import africastalking
from config import Config

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Initialize Mkulima Smart system
mkulima_system = MkulimaSmart()

# Initialize Africa's Talking SMS
def initialize_africas_talking():
    if Config.AT_API_KEY and Config.AT_USERNAME:
        africastalking.initialize(Config.AT_USERNAME, Config.AT_API_KEY)
        return africastalking.SMS
    return None

sms_service = initialize_africas_talking()

@app.route('/')
def index():
    """Main dashboard page"""
    crops = list(mkulima_system.crop_prices.keys())
    return render_template('index.html', crops=crops, prices=mkulima_system.crop_prices)

@app.route('/api/price/<crop_name>')
def get_price_api(crop_name):
    """API endpoint to get crop price"""
    result = mkulima_system.get_crop_price(crop_name)
    return jsonify({"crop": crop_name, "result": result})

@app.route('/api/prices')
def get_all_prices():
    """API endpoint to get all crop prices"""
    return jsonify(mkulima_system.crop_prices)

@app.route('/api/update_price', methods=['POST'])
def update_price():
    """Admin endpoint to update crop prices"""
    if request.method == 'POST':
        data = request.get_json()
        crop_name = data.get('crop_name')
        new_price = data.get('new_price')
        unit = data.get('unit', 'KG')
        
        if not crop_name or not new_price:
            return jsonify({"error": "Crop name and price are required"}), 400
        
        result = mkulima_system.update_crop_price(crop_name, new_price, unit)
        return jsonify({"message": result})

@app.route('/api/sms_webhook', methods=['POST'])
def sms_webhook():
    """Webhook endpoint for receiving SMS from Africa's Talking"""
    try:
        data = request.get_json()
        
        # Africa's Talking sends data in this format
        text = data.get('text', '').strip()
        from_number = data.get('from', '').strip()
        
        print(f"Received SMS from {from_number}: {text}")
        
        # Process the SMS
        response = mkulima_system.handle_sms_request(from_number, text)
        
        # Send response back via SMS (if Africa's Talking is configured)
        if sms_service:
            try:
                sms_service.send(response, [from_number])
                print(f"Sent response to {from_number}: {response}")
            except Exception as e:
                print(f"Error sending SMS: {e}")
        
        return jsonify({"status": "success"}), 200
        
    except Exception as e:
        print(f"Error processing SMS webhook: {e}")
        return jsonify({"status": "error"}), 500

@app.route('/send_test_sms', methods=['POST'])
def send_test_sms():
    """Endpoint to send a test SMS (for demonstration)"""
    if not sms_service:
        return jsonify({"error": "SMS service not configured"}), 400
    
    data = request.get_json()
    phone_number = data.get('phone_number')
    message = data.get('message')
    
    try:
        response = sms_service.send(message, [phone_number])
        return jsonify({"status": "success", "response": response})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)