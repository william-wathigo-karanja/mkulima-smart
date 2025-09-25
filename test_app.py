from mkulima_app import MkulimaSmart

def test_basic_functionality():
    """Test the basic price checking functionality"""
    print("🧪 Testing Mkulima Smart...")
    
    mkulima = MkulimaSmart()
    
    # Test 1: Basic price retrieval
    result = mkulima.get_crop_price("maize")
    assert "KES" in result
    print("✅ Basic price retrieval works")
    
    # Test 2: Unknown crop
    result = mkulima.get_crop_price("avocado")
    assert "not found" in result.lower()
    print("✅ Unknown crop handling works")
    
    # Test 3: SMS processing
    response = mkulima.handle_sms_request("+254700000000", "maize")
    assert "MAIZE" in response
    print("✅ SMS processing works")
    
    # Test 4: Price update
    mkulima.update_crop_price("maize", 55)
    result = mkulima.get_crop_price("maize")
    assert "55" in result
    print("✅ Price updating works")
    
    print("\n🎉 All tests passed! Your Mkulima Smart system is working.")

if __name__ == "__main__":
    test_basic_functionality()