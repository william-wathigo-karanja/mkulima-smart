# sms_service.py - Handles SMS functionality
import os
import africastalking
from dotenv import load_dotenv

load_dotenv()

class SMSService:
    def __init__(self):
        self.api_key = os.getenv('AT_API_KEY', '')
        self.username = os.getenv('AT_USERNAME', 'sandbox')
        self.sms = None
        self.initialize()
    
    def initialize(self):
        """Initialize Africa's Talking SDK"""
        if self.api_key and self.username:
            try:
                africastalking.initialize(self.username, self.api_key)
                self.sms = africastalking.SMS
                print("✅ Africa's Talking SMS service initialized")
            except Exception as e:
                print(f"❌ Error initializing Africa's Talking: {e}")
                self.sms = None
        else:
            print("⚠️ Africa's Talking credentials not found. Running in demo mode.")
            self.sms = None
    
    def send_sms(self, phone_number, message):
        """Send an SMS to a phone number"""
        if self.sms:
            try:
                response = self.sms.send(message, [phone_number])
                print(f"✅ SMS sent to {phone_number}: {response}")
                return response
            except Exception as e:
                print(f"❌ Error sending SMS: {e}")
                return None
        else:
            # Demo mode - just print the message
            print(f"📱 [DEMO] SMS to {phone_number}: {message}")
            return {"status": "demo_mode", "message": "SMS would be sent in production"}
    
    def send_bulk_sms(self, phone_numbers, message):
        """Send SMS to multiple numbers"""
        if self.sms:
            try:
                response = self.sms.send(message, phone_numbers)
                print(f"✅ Bulk SMS sent to {len(phone_numbers)} numbers")
                return response
            except Exception as e:
                print(f"❌ Error sending bulk SMS: {e}")
                return None
        else:
            print(f"📱 [DEMO] Bulk SMS to {len(phone_numbers)} numbers: {message}")
            return {"status": "demo_mode"}

# Create a global instance
sms_service = SMSService()