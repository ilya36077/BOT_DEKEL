#!/usr/bin/env python3
"""
Test raw AliExpress API response
"""

import iop
import json
from dotenv import load_dotenv
import os

load_dotenv()

def test_raw_api():
    print("🔧 Testing raw AliExpress API...")
    
    # Create client
    client = iop.IopClient(
        'https://api-sg.aliexpress.com/sync',
        os.getenv('ALI_APP_KEY'),
        os.getenv('ALI_APP_SECRET')
    )
    
    # Create simple request
    request = iop.IopRequest('aliexpress.affiliate.product.query', 'POST')
    request.set_simplify()
    request.add_api_param('keywords', 'phone')
    request.add_api_param('page_size', 1)
    
    # Add tracking_id if available
    tracking_id = os.getenv('ALI_TRACKING_ID')
    if tracking_id:
        request.add_api_param('tracking_id', tracking_id)
        print(f"📍 Using tracking_id: {tracking_id}")
    
    # Execute
    response = client.execute(request, os.getenv('ALI_ACCESS_TOKEN'))
    
    print(f"📊 Full Response:")
    print(f"   Type: {response.type}")
    print(f"   Code: {response.code}")
    print(f"   Message: {response.message}")
    print(f"   Request ID: {response.request_id}")
    print(f"   Body: {json.dumps(response.body, indent=2, ensure_ascii=False)}")

if __name__ == "__main__":
    test_raw_api()