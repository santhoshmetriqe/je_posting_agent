import os
import requests
import json
from dotenv import load_dotenv

def test_simple_payload():
    """Test with minimal payload"""
    load_dotenv()
    
    rpa_endpoint = os.getenv('RPA_ENDPOINT')
    
    # Minimal test payload - flat object to match your schema
    simple_payload = {
        "url": "https://9239188-sb1.app.netsuite.com/app/login/secure/enterpriselogin.nl?c=9239188_SB1&redirect=%2Fapp%2Fsetup%2Fmainsetup.nl%3Fsc%3D-10%26whence%3D&whence=",
        "userName": "balajid@metriqe.com",
        "password": "Metriqe@25",
        "max_retries": 2,
        "timeout": 30,
        "subsidiary": "Staybridge Suites Fargo",
        "memo_main": "MTQ-GL-11/25 Property Tax Accrued Nov-25",
        "account_debit": "NHS-00003-10100",
        "memo_debit": "MTQ-GL-11/25 Property Tax Accrued Nov-25",
        "account_credit": "NHS-00003-10100",
        "amount_debit": 5000,
        "amount_credit": 5000,
        "memo_credit": "Memo Des - ADP Tax MTQ-BNK-11/25"
    }
    
    print("Testing with minimal payload...")
    print(f"Payload: {json.dumps(simple_payload, indent=2)}")
    
    try:
        response = requests.post(rpa_endpoint, json=simple_payload, timeout=300)  # 5 minutes
        print(f"✅ Success! Status: {response.status_code}")
        print(f"Response: {response.text}")
        
    except requests.Timeout:
        print("❌ Flow is taking too long (>2 minutes)")
        print("Your Power Automate flow needs a Response action to return immediately")
        
    except requests.RequestException as e:
        print(f"❌ Request failed: {e}")

if __name__ == "__main__":
    test_simple_payload()