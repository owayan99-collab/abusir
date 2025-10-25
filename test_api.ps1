# Script لاختبار API endpoints
# Test Script for API Endpoints

$BaseURL = "http://localhost:5000"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "🔍 اختبار API - API Test Script" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# فحص الاتصال
Write-Host "1️⃣  اختبار الاتصال الأساسي..." -ForegroundColor Yellow
Write-Host ""

try {
    Write-Host "   📡 GET /api/ping" -ForegroundColor Blue
    $response = Invoke-WebRequest -Uri "$BaseURL/api/ping" -Method GET
    Write-Host "   ✅ Status: $($response.StatusCode)" -ForegroundColor Green
    Write-Host "   Response: $($response.Content)" -ForegroundColor Gray
} catch {
    Write-Host "   ❌ Error: $_" -ForegroundColor Red
}

Write-Host ""

try {
    Write-Host "   📡 GET /api/health" -ForegroundColor Blue
    $response = Invoke-WebRequest -Uri "$BaseURL/api/health" -Method GET
    Write-Host "   ✅ Status: $($response.StatusCode)" -ForegroundColor Green
    Write-Host "   Response: $($response.Content)" -ForegroundColor Gray
} catch {
    Write-Host "   ❌ Error: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "2️⃣  اختبار الحصول على البيانات..." -ForegroundColor Yellow
Write-Host ""

# اختبار الحصول على البيانات
try {
    Write-Host "   📡 GET /api/products" -ForegroundColor Blue
    $response = Invoke-WebRequest -Uri "$BaseURL/api/products" -Method GET
    Write-Host "   ✅ Status: $($response.StatusCode)" -ForegroundColor Green
    $products = $response.Content | ConvertFrom-Json
    Write-Host "   عدد المنتجات: $($products.Count)" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Error: $_" -ForegroundColor Red
}

Write-Host ""

try {
    Write-Host "   📡 GET /api/doctors" -ForegroundColor Blue
    $response = Invoke-WebRequest -Uri "$BaseURL/api/doctors" -Method GET
    Write-Host "   ✅ Status: $($response.StatusCode)" -ForegroundColor Green
    $doctors = $response.Content | ConvertFrom-Json
    Write-Host "   عدد الأطباء: $($doctors.Count)" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Error: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "3️⃣  اختبار إضافة منتج..." -ForegroundColor Yellow
Write-Host ""

try {
    Write-Host "   📡 POST /api/product" -ForegroundColor Blue
    $body = @{
        name = "تفاح أحمر طازج"
        category = "خضار وفواكه"
        price = "25 جنيه للكيلو"
        seller = "محمود حسن"
        contact = "01123456789"
        location = "حقول الفاكهة"
    } | ConvertTo-Json -Encoding UTF8
    
    $response = Invoke-WebRequest -Uri "$BaseURL/api/product" `
        -Method POST `
        -ContentType "application/json; charset=utf-8" `
        -Body $body
    
    Write-Host "   ✅ Status: $($response.StatusCode)" -ForegroundColor Green
    Write-Host "   Response: $($response.Content)" -ForegroundColor Gray
} catch {
    Write-Host "   ❌ Error: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "✅ اختبار اكتمل" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan