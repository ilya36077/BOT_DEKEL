#!/usr/bin/env python3
import requests
import json

def check_system_status():
    try:
        response = requests.get('http://localhost:8000/health')
        health = response.json()
        
        print("📊 מצב המערכת:")
        print(f"   סטטוס כללי: {health['overall_status']}")
        print("\n🔍 מצב השירותים:")
        
        for name, info in health['services'].items():
            status = info['status']
            error = info.get('error_message', '')
            
            status_icon = "✅" if status == "healthy" else "⚠️" if status == "degraded" else "❌"
            print(f"   {status_icon} {name}: {status}")
            
            if error:
                print(f"      שגיאה: {error}")
        
        return health
        
    except Exception as e:
        print(f"❌ שגיאה בבדיקת המערכת: {e}")
        return None

if __name__ == "__main__":
    check_system_status()