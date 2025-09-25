import json
import os
from datetime import datetime, date

class MkulimaSmart:
    def __init__(self):
        self.data_file = "data/crop_prices.json"
        self.ensure_data_file_exists()
        self.crop_prices = self.load_crop_prices()
    
    def ensure_data_file_exists(self):
        """Create data directory and file if they don't exist"""
        os.makedirs("data", exist_ok=True)
        if not os.path.exists(self.data_file):
            # Sample initial data
            initial_data = {
                "MAIZE": {"price": 50, "unit": "KG", "last_updated": str(date.today())},
                "BEANS": {"price": 120, "unit": "KG", "last_updated": str(date.today())},
                "TOMATO": {"price": 80, "unit": "KG", "last_updated": str(date.today())},
                "POTATO": {"price": 60, "unit": "KG", "last_updated": str(date.today())},
                "SUGARCANE": {"price": 3000, "unit": "TONNE", "last_updated": str(date.today())}
            }
            self.save_crop_prices(initial_data)
    
    def load_crop_prices(self):
        """Load crop prices from JSON file"""
        try:
            with open(self.data_file, "r") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}
    
    def save_crop_prices(self, prices=None):
        """Save crop prices to JSON file"""
        if prices is None:
            prices = self.crop_prices
        with open(self.data_file, "w") as f:
            json.dump(prices, f, indent=2)
    
    def get_crop_price(self, crop_name):
        """Get the price for a specific crop"""
        crop_name = crop_name.upper().strip()
        
        if crop_name in self.crop_prices:
            crop_data = self.crop_prices[crop_name]
            return f"{crop_name}: KES {crop_data['price']} per {crop_data['unit']} (Updated: {crop_data['last_updated']})"
        else:
            # Try to find similar crops (fuzzy matching)
            similar_crops = [crop for crop in self.crop_prices.keys() 
                           if crop_name in crop or crop in crop_name]
            
            if similar_crops:
                suggestions = ", ".join(similar_crops)
                return f"Crop '{crop_name}' not found. Did you mean: {suggestions}?"
            else:
                available_crops = ", ".join(self.crop_prices.keys())
                return f"Crop '{crop_name}' not found. Available crops: {available_crops}"
    
    def update_crop_price(self, crop_name, new_price, unit="KG"):
        """Admin function to update crop prices"""
        crop_name = crop_name.upper().strip()
        self.crop_prices[crop_name] = {
            "price": new_price,
            "unit": unit,
            "last_updated": str(date.today())
        }
        self.save_crop_prices()
        return f"Price for {crop_name} updated successfully!"
    
    def handle_sms_request(self, phone_number, message):
        """Process incoming SMS messages"""
        # Remove common SMS words and clean the message
        message = message.upper().strip()
        stop_words = ["PRICE", "OF", "GET", "FIND", "CHECK", "WHAT", "IS", "THE"]
        
        for word in stop_words:
            message = message.replace(word, "")
        
        crop_name = message.strip()
        
        if not crop_name:
            return "Please specify a crop. Example: 'MAIZE'"
        
        response = self.get_crop_price(crop_name)
        return response

# The rest remains the same...