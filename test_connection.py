#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
اختبار سريع للتحقق من ربط الموقع بالتطبيق
Quick test to verify website-application connection
"""

import requests
import json
import sys
from pathlib import Path

# الإعدادات
BASE_URL = "http://localhost:5000"
ENDPOINTS = {
    "ping": "/api/ping",
    "health": "/api/health",
    "config": "/config.json",
    "data": "/data.json",
    "products": "/api/products",
    "doctors": "/api/doctors",
    "news": "/api/news",
}

def test_endpoint(name, url):
    """اختبار نقطة نهاية واحدة"""
    try:
        response = requests.get(url, timeout=5)
        status = "✅" if response.status_code == 200 else "⚠️"
        print(f"{status} {name:15} - {response.status_code} - {url}")
        return response.status_code == 200
    except requests.exceptions.ConnectionError:
        print(f"❌ {name:15} - فشل الاتصال - {url}")
        return False
    except Exception as e:
        print(f"❌ {name:15} - {str(e)}")
        return False

def main():
    print("=" * 70)
    print("🔍 اختبار ربط الموقع بالتطبيق - Connection Test")
    print("=" * 70)
    
    # التحقق من وجود ملفات البيانات
    print("\n📁 فحص ملفات البيانات:")
    data_file = Path(__file__).with_name("data.json")
    config_file = Path(__file__).with_name("config.json")
    
    print(f"  {'✅' if data_file.exists() else '❌'} data.json    - {data_file}")
    print(f"  {'✅' if config_file.exists() else '❌'} config.json  - {config_file}")
    
    # فحص نقاط النهاية
    print(f"\n📡 فحص نقاط النهاية ({BASE_URL}):")
    results = {}
    
    for name, endpoint in ENDPOINTS.items():
        url = BASE_URL + endpoint
        results[name] = test_endpoint(name, url)
    
    # التقرير النهائي
    print("\n" + "=" * 70)
    passed = sum(results.values())
    total = len(results)
    
    if passed == total:
        print(f"✅ النتيجة: {passed}/{total} - جميع الاختبارات نجحت!")
        print("🎉 الربط سليم والخادم يعمل بشكل صحيح")
        return 0
    elif passed >= total * 0.5:
        print(f"⚠️  النتيجة: {passed}/{total} - معظم الاختبارات نجحت")
        print("ℹ️ قد تكون هناك مشاكل طفيفة")
        return 1
    else:
        print(f"❌ النتيجة: {passed}/{total} - عدة اختبارات فشلت")
        print("ℹ️ تأكد من تشغيل الخادم: python server.py")
        return 2

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n⏸️  تم إيقاف الاختبار")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ خطأ: {e}")
        sys.exit(2)