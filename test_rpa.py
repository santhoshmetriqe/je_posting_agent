import os
import requests
import json
from dotenv import load_dotenv

def test_power_automate_flow():
    """Test Power Automate flow with mock payload"""
    load_dotenv()
    
    rpa_endpoint = os.getenv('RPA_ENDPOINT')
    
    # Mock journal entries payload
    mock_payload = {
        "entries": [
            {
                "id": "JE001",
                "amount": 1500,
                "account": "1001"
            },
            {
                "id": "JE002",
                "amount": -750,
                "account": "2001"
            },
            {
                "id": "JE003",
                "amount": 2250,
                "account": "3001"
            }
        ]
    }
    
    print("Testing Power Automate Flow...")
    print(f"Endpoint: {rpa_endpoint}")
    print(f"Payload: {json.dumps(mock_payload, indent=2)}")
    
    try:
        print("\nSending request to Power Automate...")
        response = requests.post(rpa_endpoint, json=mock_payload, timeout=60)
        print(f"\nResponse Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.text:
            print(f"Response Body: {response.text}")
            try:
                response_data = response.json()
                print(f"Parsed Response: {json.dumps(response_data, indent=2)}")
            except json.JSONDecodeError:
                print("Response is not valid JSON")
        
        response.raise_for_status()
        print("✅ Power Automate flow triggered successfully!")
        
        return response.json() if response.text else {}
        
    except requests.RequestException as e:
        print(f"❌ Power Automate flow failed: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Error Response: {e.response.text}")

if __name__ == "__main__":
    test_power_automate_flow()