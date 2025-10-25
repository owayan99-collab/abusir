#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
سيرفر Flask بسيط لتطبيق ابو صير
Simple Flask server for AbuSir app
"""

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from pathlib import Path
import json
from datetime import datetime
import os

app = Flask(__name__, static_folder=os.path.dirname(os.path.abspath(__file__)))

# تفعيل CORS مع الخيارات الآمنة
CORS(app, resources={
    r"/api/*": {"origins": "*", "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"]},
    r"/*.json": {"origins": "*", "methods": ["GET", "OPTIONS"]},
    r"/*.html": {"origins": "*", "methods": ["GET", "OPTIONS"]},
    r"/*.css": {"origins": "*", "methods": ["GET", "OPTIONS"]},
    r"/*.js": {"origins": "*", "methods": ["GET", "OPTIONS"]},
    r"/*.ttf": {"origins": "*", "methods": ["GET", "OPTIONS"]}
})

# إضافة headers أمان
@app.after_request
def add_security_headers(response):
    """إضافة headers الأمان للاستجابات"""
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    return response

DATA_FILE = Path(__file__).with_name("data.json")
CONFIG_FILE = Path(__file__).with_name("config.json")

def load_data():
    """تحميل البيانات من ملف JSON"""
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"⚠️  ملف البيانات غير موجود: {DATA_FILE}")
        return {"settings": {}, "products": [], "doctors": [], "news": [], "requests": []}
    except json.JSONDecodeError as e:
        print(f"❌ خطأ في صيغة JSON: {e}")
        return {"settings": {}, "products": [], "doctors": [], "news": [], "requests": []}
    except Exception as e:
        print(f"❌ خطأ غير متوقع عند تحميل البيانات: {e}")
        return {"settings": {}, "products": [], "doctors": [], "news": [], "requests": []}

def save_data(data):
    """حفظ البيانات إلى ملف JSON"""
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"✅ تم حفظ البيانات بنجاح: {len(str(data))} حرف")
        return True
    except IOError as e:
        print(f"❌ خطأ في الكتابة للملف: {e}")
        return False
    except TypeError as e:
        print(f"❌ خطأ في تحويل البيانات إلى JSON: {e}")
        return False
    except Exception as e:
        print(f"❌ خطأ غير متوقع عند حفظ البيانات: {e}")
        return False

# ===================== STATIC FILES & CONFIG =====================

@app.route('/config.json', methods=['GET'])
def get_config():
    """الحصول على ملف الإعدادات"""
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        response = jsonify(data)
        response.headers['Content-Type'] = 'application/json; charset=utf-8'
        return response
    except FileNotFoundError:
        return jsonify({"error": "Config not found"}), 404
    except json.JSONDecodeError as e:
        print(f"❌ خطأ في صيغة config.json: {e}")
        return jsonify({"error": "Invalid JSON in config"}), 500
    except Exception as e:
        print(f"❌ خطأ في الحصول على config: {e}")
        return jsonify({"error": "Server error"}), 500

@app.route('/api/config', methods=['PUT', 'POST'])
def update_config():
    """تحديث ملف الإعدادات"""
    try:
        # قراءة البيانات المرسلة
        new_config = request.get_json()
        
        if not new_config:
            return jsonify({"error": "No JSON data provided"}), 400
        
        # قراءة الإعدادات الحالية
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                current_config = json.load(f)
        except:
            current_config = {}
        
        # دمج الإعدادات الجديدة مع الحالية
        current_config.update(new_config)
        
        # حفظ الإعدادات المحدثة
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(current_config, f, ensure_ascii=False, indent=2)
        
        print(f"✅ تم تحديث الإعدادات بنجاح في {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        response = jsonify({"status": "success", "message": "تم تحديث الإعدادات بنجاح", "config": current_config})
        response.headers['Content-Type'] = 'application/json; charset=utf-8'
        return response
        
    except json.JSONDecodeError:
        return jsonify({"error": "Invalid JSON data"}), 400
    except Exception as e:
        print(f"❌ خطأ في تحديث الإعدادات: {e}")
        return jsonify({"error": "Failed to update config", "details": str(e)}), 500

@app.route('/data.json', methods=['GET'])
def get_data_file():
    """الحصول على ملف البيانات"""
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        response = jsonify(data)
        response.headers['Content-Type'] = 'application/json; charset=utf-8'
        return response
    except FileNotFoundError:
        print(f"⚠️  ملف البيانات غير موجود: {DATA_FILE}")
        return jsonify({"error": "Data file not found"}), 404
    except json.JSONDecodeError as e:
        print(f"❌ خطأ في صيغة data.json: {e}")
        return jsonify({"error": "Invalid JSON in data"}), 500
    except Exception as e:
        print(f"❌ خطأ في الحصول على البيانات: {e}")
        return jsonify({"error": "Server error"}), 500

@app.route('/<path:filename>')
def serve_file(filename):
    """تقديم الملفات الثابتة (HTML, CSS, JS, etc)"""
    # تجاهل ملفات النقاط والملفات الخطرة
    if filename.startswith('.') or filename.lower().endswith('.py'):
        return jsonify({"error": "File not found"}), 404
    try:
        return send_from_directory(app.static_folder, filename)
    except Exception as e:
        return jsonify({"error": "File not found"}), 404

@app.route('/')
def serve_index():
    """تقديم الصفحة الرئيسية"""
    try:
        return send_from_directory(app.static_folder, 'index.html')
    except Exception as e:
        return jsonify({"error": "Index not found"}), 404

# ===================== API ENDPOINTS =====================

@app.route('/api/data', methods=['GET'])
def get_all_data():
    """الحصول على جميع البيانات"""
    return jsonify(load_data())

@app.route('/api/products', methods=['GET'])
def get_products():
    """الحصول على جميع المنتجات"""
    data = load_data()
    return jsonify(data.get('products', []))

@app.route('/api/doctors', methods=['GET'])
def get_doctors():
    """الحصول على جميع الأطباء"""
    data = load_data()
    return jsonify(data.get('doctors', []))

@app.route('/api/news', methods=['GET'])
def get_news():
    """الحصول على جميع الأخبار"""
    data = load_data()
    return jsonify(data.get('news', []))

@app.route('/api/requests', methods=['GET'])
def get_requests():
    """الحصول على جميع الطلبات"""
    data = load_data()
    return jsonify(data.get('requests', []))

@app.route('/api/product', methods=['POST'])
def add_product():
    """إضافة منتج جديد"""
    try:
        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400
        
        data = load_data()
        product = request.json
        
        if not product or not isinstance(product, dict):
            return jsonify({"error": "Invalid product data"}), 400
        
        if not product.get('name') or not product.get('seller'):
            return jsonify({"error": "Missing required fields: name, seller"}), 400
        
        product['id'] = f"p{len(data.get('products', [])) + 1}"
        data['products'].append(product)
        
        if save_data(data):
            return jsonify(product), 201
        return jsonify({"error": "Failed to save product"}), 500
    except Exception as e:
        print(f"❌ خطأ في إضافة منتج: {e}")
        return jsonify({"error": "Server error"}), 500

@app.route('/api/doctor', methods=['POST'])
def add_doctor():
    """إضافة طبيب جديد"""
    try:
        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400
        
        data = load_data()
        doctor = request.json
        
        if not doctor or not isinstance(doctor, dict):
            return jsonify({"error": "Invalid doctor data"}), 400
        
        if not doctor.get('name') or not doctor.get('specialty'):
            return jsonify({"error": "Missing required fields: name, specialty"}), 400
        
        doctor['id'] = f"d{len(data.get('doctors', [])) + 1}"
        data['doctors'].append(doctor)
        
        if save_data(data):
            return jsonify(doctor), 201
        return jsonify({"error": "Failed to save doctor"}), 500
    except Exception as e:
        print(f"❌ خطأ في إضافة طبيب: {e}")
        return jsonify({"error": "Server error"}), 500

@app.route('/api/news', methods=['POST'])
def add_news():
    """إضافة خبر جديد"""
    try:
        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400
        
        data = load_data()
        news = request.json
        
        if not news or not isinstance(news, dict):
            return jsonify({"error": "Invalid news data"}), 400
        
        if not news.get('title') or not news.get('category'):
            return jsonify({"error": "Missing required fields: title, category"}), 400
        
        news['id'] = f"n{len(data.get('news', [])) + 1}"
        news['date'] = datetime.now().isoformat()
        data['news'].append(news)
        
        if save_data(data):
            return jsonify(news), 201
        return jsonify({"error": "Failed to save news"}), 500
    except Exception as e:
        print(f"❌ خطأ في إضافة خبر: {e}")
        return jsonify({"error": "Server error"}), 500

@app.route('/api/request', methods=['POST'])
def add_request():
    """إضافة طلب جديد"""
    try:
        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400
        
        data = load_data()
        req = request.json
        
        if not req or not isinstance(req, dict):
            return jsonify({"error": "Invalid request data"}), 400
        
        req['id'] = f"r{len(data.get('requests', [])) + 1}"
        req['date'] = datetime.now().isoformat()
        data['requests'].append(req)
        
        if save_data(data):
            return jsonify(req), 201
        return jsonify({"error": "Failed to save request"}), 500
    except Exception as e:
        print(f"❌ خطأ في إضافة طلب: {e}")
        return jsonify({"error": "Server error"}), 500

@app.route('/api/product/<product_id>', methods=['PUT'])
def update_product(product_id):
    """تحديث منتج"""
    try:
        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400
        
        if not product_id or not product_id.strip():
            return jsonify({"error": "Invalid product ID"}), 400
        
        data = load_data()
        products = data.get('products', [])
        
        for i, p in enumerate(products):
            if p.get('id') == product_id:
                products[i].update(request.json)
                data['products'] = products
                if save_data(data):
                    return jsonify(products[i])
                return jsonify({"error": "Failed to save product"}), 500
        
        return jsonify({"error": "Product not found"}), 404
    except Exception as e:
        print(f"❌ خطأ في تحديث منتج: {e}")
        return jsonify({"error": "Server error"}), 500

@app.route('/api/product/<product_id>', methods=['DELETE'])
def delete_product(product_id):
    """حذف منتج"""
    try:
        if not product_id or not product_id.strip():
            return jsonify({"error": "Invalid product ID"}), 400
        
        data = load_data()
        products = data.get('products', [])
        original_count = len(products)
        data['products'] = [p for p in products if p.get('id') != product_id]
        
        if len(data['products']) < original_count:
            if save_data(data):
                return jsonify({"success": True, "message": "Product deleted"})
            return jsonify({"error": "Failed to save"}), 500
        else:
            return jsonify({"error": "Product not found"}), 404
    except Exception as e:
        print(f"❌ خطأ في حذف منتج: {e}")
        return jsonify({"error": "Server error"}), 500

# ===================== HEALTH CHECK =====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """فحص صحة الخادم"""
    try:
        data = load_data()
        return jsonify({
            "status": "healthy",
            "message": "Server is running",
            "data_loaded": data is not None,
            "timestamp": datetime.now().isoformat()
        }), 200
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "error": str(e)
        }), 500

@app.route('/api/ping', methods=['GET'])
def ping():
    """اختبار بسيط للاتصال"""
    return jsonify({"status": "pong"}), 200

# ===================== ERROR HANDLERS =====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Not found"}), 404

@app.errorhandler(500)
def server_error(error):
    return jsonify({"error": "Server error"}), 500

# ===================== MAIN =====================

if __name__ == '__main__':
    print("=" * 60)
    print("🌾 ابو صير - AbuSir Server")
    print("=" * 60)
    print(f"📍 الخادم: http://localhost:5000")
    print(f"🌐 متاح على جميع الواجهات: http://0.0.0.0:5000")
    print(f"📁 ملف البيانات: {DATA_FILE}")
    print(f"📋 ملف الإعدادات: {CONFIG_FILE}")
    print()
    print("📡 نقاط نهاية API:")
    print("  - GET  /api/health        - فحص صحة الخادم")
    print("  - GET  /api/ping          - اختبار الاتصال")
    print("  - GET  /api/data          - جميع البيانات")
    print("  - GET  /api/products      - المنتجات")
    print("  - GET  /api/doctors       - الأطباء")
    print("  - GET  /api/news          - الأخبار")
    print("  - GET  /api/requests      - الطلبات")
    print("  - POST /api/product       - إضافة منتج")
    print("  - POST /api/doctor        - إضافة طبيب")
    print("  - POST /api/news          - إضافة خبر")
    print("  - POST /api/request       - إضافة طلب")
    print("  - PUT  /api/product/<id>  - تحديث منتج")
    print("  - DELETE /api/product/<id> - حذف منتج")
    print()
    print("🔗 الواجهة الأمامية: http://localhost:5000")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)