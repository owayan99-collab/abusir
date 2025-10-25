/* ========================================
   BALADNA APP - Main JavaScript
   ======================================== */

// اكتشاف البيئة تلقائياً
const API_BASE = window.location.origin;
const API_URL = `${API_BASE}/api`;
const DATA_URL = `${API_BASE}/data.json`;
const CONFIG_URL = `${API_BASE}/config.json`;

// ========== STATE ==========
const state = {
  data: null,
  theme: localStorage.getItem('baladna-theme') || 'auto'
};

// ========== DOM ELEMENTS ==========
let dom = {
  body: null,
  header: null,
  themeToggle: null,
  menuToggle: null,
  nav: null,
  productGrid: null,
  doctorGrid: null,
  newsGrid: null,
  productSearch: null,
  productCategory: null,
  doctorSearch: null,
  newsCategory: null,
  modal: null,
  modalBody: null,
  modalClose: null,
  year: null
};

// دالة لتهيئة DOM elements
function initializeDOMElements() {
  dom = {
    body: document.body,
    header: document.querySelector('.header'),
    themeToggle: document.getElementById('themeToggle'),
    menuToggle: document.getElementById('menuToggle'),
    nav: document.getElementById('navigation'),
    productGrid: document.getElementById('productGrid'),
    doctorGrid: document.getElementById('doctorGrid'),
    newsGrid: document.getElementById('newsGrid'),
    productSearch: document.getElementById('productSearch'),
    productCategory: document.getElementById('productCategory'),
    doctorSearch: document.getElementById('doctorSearch'),
    newsCategory: document.getElementById('newsCategory'),
    modal: document.getElementById('modal'),
    modalBody: document.getElementById('modalBody'),
    modalClose: document.querySelector('.modal__close'),
    year: document.getElementById('year')
  };
  
  console.log('✅ DOM elements initialized:', {
    themeToggle: !!dom.themeToggle,
    year: !!dom.year,
    body: !!dom.body
  });
}

// ========== CONNECTION CHECK ==========
async function checkServerConnection() {
  try {
    console.log('🔍 فحص الاتصال بالخادم...');
    const response = await fetch(`${API_BASE}/api/ping`, {
      method: 'GET',
      headers: { 'Accept': 'application/json' }
    });
    
    if (response.ok) {
      console.log('✅ الخادم يعمل بشكل صحيح');
      return true;
    }
  } catch (error) {
    console.warn('⚠️ تعذر الاتصال بالخادم:', error.message);
  }
  return false;
}

// ========== CONFIG LOADING ==========
async function loadConfig() {
  try {
    console.log('📋 جاري تحميل إعدادات الموقع من:', CONFIG_URL);
    const response = await fetch(CONFIG_URL);
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    const config = await response.json();
    console.log('✅ تم تحميل الإعدادات بنجاح:', config);
    
    // تطبيق إعدادات الموقع على الواجهة
    applyConfigToUI(config);
    
    return config;
  } catch (error) {
    console.warn('⚠️ خطأ في تحميل إعدادات الموقع:', error.message);
    return null;
  }
}

// ========== APPLY CONFIG TO UI ==========
function applyConfigToUI(config) {
  // تحديث اسم الموقع
  const logoName = document.querySelector('.logo-name');
  if (logoName && config.app?.name) {
    logoName.textContent = config.app.name;
    console.log('✅ تم تحديث اسم الموقع إلى:', config.app.name);
  }
  
  // تحديث الوصف في رأس الصفحة
  const logoTagline = document.querySelector('.logo-tagline');
  if (logoTagline && config.app?.description) {
    logoTagline.textContent = config.app.description;
    console.log('✅ تم تحديث وصف الموقع إلى:', config.app.description);
  }
  
  // تحديث عنوان الصفحة (في المتصفح)
  if (config.website?.title) {
    document.title = config.website.title;
    console.log('✅ تم تحديث عنوان الصفحة إلى:', config.website.title);
  }
  
  // تحديث رسالة البيان
  const footerText = document.querySelector('.footer__text strong');
  if (footerText && config.app?.name) {
    footerText.textContent = config.app.name;
    console.log('✅ تم تحديث اسم الموقع في التذييل إلى:', config.app.name);
  }
}

// ========== UPDATE CONFIG VIA API ==========
async function updateSiteConfig(newConfig) {
  try {
    console.log('📝 جاري تحديث الإعدادات على الخادم...');
    const response = await fetch(`${API_BASE}/api/config`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json'
      },
      body: JSON.stringify(newConfig)
    });
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    const result = await response.json();
    console.log('✅ تم تحديث الإعدادات بنجاح على الخادم:', result);
    
    // تطبيق الإعدادات الجديدة على الواجهة
    applyConfigToUI(result.config);
    
    return result;
  } catch (error) {
    console.error('❌ خطأ في تحديث الإعدادات:', error);
    throw error;
  }
}

// ========== INITIALIZATION ==========
document.addEventListener('DOMContentLoaded', async () => {
  console.log('🟢 DOMContentLoaded - بدء تهيئة التطبيق');
  console.log('📡 API_BASE:', API_BASE);
  
  // تهيئة DOM elements أولاً
  initializeDOMElements();
  
  // فحص الاتصال بالخادم
  const serverIsRunning = await checkServerConnection();
  if (!serverIsRunning) {
    console.warn('⚠️ الخادم قد لا يكون يعمل. الرجاء التأكد من تشغيل server.py');
  }
  
  // تحميل الإعدادات ديناميكياً من config.json
  await loadConfig();
  
  // تطبيق الوضع المحفوظ أو الافتراضي (dark)
  const savedTheme = localStorage.getItem('baladna-theme') || 'dark';
  state.theme = savedTheme;
  console.log('📌 Saved theme:', savedTheme);
  
  // تطبيق الثيم على الفور
  applyTheme(savedTheme);
  
  setupEventListeners();
  loadData();
  
  if (dom.year) {
    dom.year.textContent = new Date().getFullYear();
  }
  
  console.log('✅ التهيئة الأساسية اكتملت');
});

// ========== THEME MANAGEMENT ==========
function applyTheme(theme) {
  console.log('🎨 applyTheme called with:', theme);
  
  const isDark = theme === 'dark';
  
  if (isDark) {
    dom.body.classList.add('dark-mode');
    console.log('  ✅ Added dark-mode class to body');
  } else {
    dom.body.classList.remove('dark-mode');
    console.log('  ✅ Removed dark-mode class from body');
  }
  
  state.theme = theme;
  
  // حفظ في localStorage
  localStorage.setItem('baladna-theme', theme);
  console.log('  💾 Saved to localStorage:', theme);
  
  // تحديث زر التبديل
  updateThemeButton();
  
  console.log('  ✨ Theme fully applied');
}

function toggleTheme() {
  const currentIsDark = dom.body.classList.contains('dark-mode');
  console.log('🔄 toggleTheme started:');
  console.log('  - Current is dark:', currentIsDark);
  
  const newTheme = currentIsDark ? 'light' : 'dark';
  console.log('  - Switching to:', newTheme);
  
  applyTheme(newTheme);
}

function updateThemeButton() {
  if (!dom.themeToggle) {
    console.warn('⚠️ themeToggle element not found!');
    return;
  }
  
  const isDark = dom.body.classList.contains('dark-mode');
  
  // حذف الفئات السابقة
  dom.themeToggle.classList.remove('dark', 'light');
  
  // إضافة الفئة الجديدة
  const newClass = isDark ? 'dark' : 'light';
  dom.themeToggle.classList.add(newClass);
  
  // تحديث aria-label
  dom.themeToggle.setAttribute('aria-label', isDark ? 'الوضع الفاتح' : 'الوضع الداكن');
  
  console.log('🎨 Button updated:');
  console.log('  - isDark:', isDark);
  console.log('  - New class:', newClass);
  console.log('  - Button classes:', dom.themeToggle.className);
  console.log('  - Body classes:', dom.body.className);
}

// ========== NAVIGATION ==========
function toggleMenu() {
  dom.nav.classList.toggle('active');
  dom.menuToggle.classList.toggle('active');
}

function closeMenu() {
  dom.nav.classList.remove('active');
  dom.menuToggle.classList.remove('active');
}

// ========== DATA LOADING ==========
async function loadData(retryCount = 0, maxRetries = 3) {
  try {
    console.log(`📥 جاري تحميل البيانات من: ${DATA_URL} (المحاولة ${retryCount + 1}/${maxRetries + 1})`);
    
    const response = await fetch(DATA_URL, {
      method: 'GET',
      headers: {
        'Accept': 'application/json',
      }
    });
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    state.data = await response.json();
    console.log('✅ تم تحميل البيانات بنجاح:', state.data);
    renderAll();
    
  } catch (error) {
    console.error('❌ خطأ في تحميل البيانات:', error);
    
    // محاولة توضيح سبب الخطأ
    if (error.message.includes('status: 404')) {
      console.error('   ℹ️ الملف غير موجود - تحقق من وجود data.json');
      showError('ملف البيانات غير موجود');
    } else if (error.message.includes('Failed to fetch')) {
      console.error(`   ℹ️ فشل الاتصال - تأكد من تشغيل الخادم على ${API_BASE}`);
      
      // إعادة المحاولة
      if (retryCount < maxRetries) {
        const delayMs = 1000 * (retryCount + 1);
        console.log(`⏳ سيتم إعادة المحاولة بعد ${delayMs}ms...`);
        setTimeout(() => loadData(retryCount + 1, maxRetries), delayMs);
      } else {
        showError(`فشل الاتصال بالخادم على ${API_BASE}`);
      }
    } else {
      showError('حدث خطأ غير متوقع في تحميل البيانات');
    }
  }
}

function renderAll() {
  renderBannerImage();
  renderProducts();
  renderDoctors();
  renderNews();
  setupFilters();
}

// ========== BANNER IMAGE ==========
function renderBannerImage() {
  const bannerImage = document.getElementById('bannerImage');
  if (!bannerImage) return;
  
  const imageUrl = state.data?.settings?.bannerImage;
  
  if (imageUrl && imageUrl.trim()) {
    bannerImage.src = imageUrl;
    bannerImage.classList.add('active');
  } else {
    bannerImage.classList.remove('active');
  }
}

// ========== UPDATE BANNER IMAGE (من البرنامج) ==========
function updateBannerImage(imageUrl) {
  if (!state.data.settings) state.data.settings = {};
  state.data.settings.bannerImage = imageUrl;
  renderBannerImage();
}

// ========== PRODUCTS ==========
function renderProducts() {
  if (!state.data?.products) return;
  
  const query = dom.productSearch.value.toLowerCase();
  const category = dom.productCategory.value;
  
  let filtered = state.data.products;
  
  if (query) {
    filtered = filtered.filter(p => 
      p.name.toLowerCase().includes(query) ||
      p.category?.toLowerCase().includes(query) ||
      p.seller?.toLowerCase().includes(query)
    );
  }
  
  if (category) {
    filtered = filtered.filter(p => p.category === category);
  }
  
  dom.productGrid.innerHTML = filtered.length === 0 
    ? '<div class="empty">لا توجد منتجات</div>'
    : filtered.map(createProductCard).join('');
  
  attachCardListeners();
}

function createProductCard(product) {
  const image = product.image ? `style="background-image: url(${product.image})"` : '';
  return `
    <div class="card" onclick="showModal('product', ${JSON.stringify(product).replace(/"/g, '&quot;')})">
      <div class="card__image" ${image}>
        ${!product.image ? '🛒' : ''}
      </div>
      <div class="card__content">
        <h3 class="card__title">${escapeHtml(product.name)}</h3>
        <div class="card__meta">
          <div class="card__meta-item"><span class="card__meta-label">البائع:</span> ${escapeHtml(product.seller || 'N/A')}</div>
          <div class="card__meta-item"><span class="card__meta-label">السعر:</span> ${escapeHtml(product.price || 'متفق عليه')}</div>
          <div class="card__meta-item"><span class="card__meta-label">المكان:</span> ${escapeHtml(product.location || 'N/A')}</div>
        </div>
        <div class="card__actions">
          <button class="card__action-btn" onclick="callPhone('${product.contact}'); event.stopPropagation();">📞 اتصل</button>
          <button class="card__action-btn" onclick="openWhatsApp('${product.contact}'); event.stopPropagation();">💬 واتس</button>
        </div>
      </div>
    </div>
  `;
}

// ========== DOCTORS ==========
function renderDoctors() {
  if (!state.data?.doctors) return;
  
  const query = dom.doctorSearch.value.toLowerCase();
  
  let filtered = state.data.doctors;
  
  if (query) {
    filtered = filtered.filter(d =>
      d.name.toLowerCase().includes(query) ||
      d.specialty?.toLowerCase().includes(query) ||
      d.clinicAddress?.toLowerCase().includes(query)
    );
  }
  
  dom.doctorGrid.innerHTML = filtered.length === 0
    ? '<div class="empty">لا يوجد أطباء</div>'
    : filtered.map(createDoctorCard).join('');
  
  attachCardListeners();
}

function createDoctorCard(doctor) {
  return `
    <div class="card" onclick="showModal('doctor', ${JSON.stringify(doctor).replace(/"/g, '&quot;')})">
      <div class="card__image">🩺</div>
      <div class="card__content">
        <h3 class="card__title">${escapeHtml(doctor.name)}</h3>
        <div class="card__meta">
          <div class="card__meta-item"><span class="card__meta-label">التخصص:</span> ${escapeHtml(doctor.specialty || 'N/A')}</div>
          <div class="card__meta-item"><span class="card__meta-label">الهاتف:</span> ${escapeHtml(doctor.phone || 'N/A')}</div>
          <div class="card__meta-item"><span class="card__meta-label">العيادة:</span> ${escapeHtml(doctor.clinicAddress || 'N/A')}</div>
          <div class="card__meta-item"><span class="card__meta-label">الساعات:</span> ${escapeHtml(doctor.workingHours || 'N/A')}</div>
        </div>
        <div class="card__actions">
          <button class="card__action-btn" onclick="callPhone('${doctor.phone}'); event.stopPropagation();">📞 اتصل</button>
          <button class="card__action-btn" onclick="openWhatsApp('${doctor.phone}'); event.stopPropagation();">💬 واتس</button>
        </div>
      </div>
    </div>
  `;
}

// ========== NEWS ==========
function renderNews() {
  if (!state.data?.news) return;
  
  const category = dom.newsCategory.value;
  
  let filtered = state.data.news;
  
  if (category) {
    filtered = filtered.filter(n => n.category === category);
  }
  
  dom.newsGrid.innerHTML = filtered.length === 0
    ? '<div class="empty">لا توجد أخبار</div>'
    : filtered.map(createNewsCard).join('');
  
  attachCardListeners();
}

function createNewsCard(news) {
  const image = news.image ? `style="background-image: url(${news.image})"` : '';
  const categoryEmoji = {
    'أخبار عامة': '📰',
    'تهاني': '🎉',
    'تعازي': '🤍'
  }[news.category] || '📰';
  
  return `
    <div class="card" onclick="showModal('news', ${JSON.stringify(news).replace(/"/g, '&quot;')})">
      <div class="card__image" ${image}>
        ${!news.image ? categoryEmoji : ''}
      </div>
      <div class="card__content">
        <h3 class="card__title">${escapeHtml(news.title)}</h3>
        <div class="card__meta">
          <div class="card__meta-item"><span class="card__meta-label">النوع:</span> ${escapeHtml(news.category)}</div>
          <div class="card__meta-item"><span class="card__meta-label">الملخص:</span> ${escapeHtml((news.excerpt || news.content || '').substring(0, 100))}</div>
        </div>
      </div>
    </div>
  `;
}

// ========== MODAL ==========
function showModal(type, data) {
  let content = '';
  
  if (type === 'product') {
    content = `
      <h2>${escapeHtml(data.name)}</h2>
      <div class="modal__details">
        <p><strong>التصنيف:</strong> ${escapeHtml(data.category)}</p>
        <p><strong>السعر:</strong> ${escapeHtml(data.price || 'متفق عليه')}</p>
        <p><strong>البائع:</strong> ${escapeHtml(data.seller)}</p>
        <p><strong>التواصل:</strong> ${escapeHtml(data.contact)}</p>
        <p><strong>المكان:</strong> ${escapeHtml(data.location || 'N/A')}</p>
      </div>
      <div class="modal__actions">
        <button class="btn btn--primary btn--block" onclick="callPhone('${data.contact}')">📞 اتصل</button>
        <button class="btn btn--secondary btn--block" onclick="openWhatsApp('${data.contact}')">💬 راسل على واتس</button>
      </div>
    `;
  } else if (type === 'doctor') {
    content = `
      <h2>${escapeHtml(data.name)}</h2>
      <div class="modal__details">
        <p><strong>التخصص:</strong> ${escapeHtml(data.specialty)}</p>
        <p><strong>الهاتف:</strong> ${escapeHtml(data.phone)}</p>
        <p><strong>العيادة:</strong> ${escapeHtml(data.clinicAddress || 'N/A')}</p>
        <p><strong>مواعيد العمل:</strong> ${escapeHtml(data.workingHours || 'N/A').replace(/\n/g, '<br>')}</p>
      </div>
      <div class="modal__actions">
        <button class="btn btn--primary btn--block" onclick="callPhone('${data.phone}')">📞 اتصل الآن</button>
        <button class="btn btn--secondary btn--block" onclick="openWhatsApp('${data.phone}')">💬 تحدث على واتس</button>
      </div>
    `;
  } else if (type === 'news') {
    content = `
      <h2>${escapeHtml(data.title)}</h2>
      <div class="modal__details">
        <p><strong>النوع:</strong> ${escapeHtml(data.category)}</p>
        <div>${escapeHtml(data.content || data.excerpt).replace(/\n/g, '<br>')}</div>
      </div>
    `;
  }
  
  dom.modalBody.innerHTML = content;
  dom.modal.classList.add('active');
}

function closeModal() {
  dom.modal.classList.remove('active');
}

// ========== FORMS ==========
function setupFilters() {
  // Setup categories
  const categories = [...new Set(state.data.products?.map(p => p.category) || [])];
  dom.productCategory.innerHTML = '<option value="">كل الأصناف</option>' +
    categories.map(c => `<option value="${c}">${escapeHtml(c)}</option>`).join('');
  
  const newsCategories = [...new Set(state.data.news?.map(n => n.category) || [])];
  dom.newsCategory.innerHTML = '<option value="">كل الأخبار</option>' +
    newsCategories.map(c => `<option value="${c}">${escapeHtml(c)}</option>`).join('');
}


// ========== UTILITY FUNCTIONS ==========
function attachCardListeners() {
  const cards = document.querySelectorAll('.card');
  cards.forEach(card => {
    card.style.cursor = 'pointer';
  });
}

function escapeHtml(text) {
  if (!text) return '';
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

function callPhone(phone) {
  if (!phone) {
    alert('رقم الهاتف غير متوفر');
    return;
  }
  window.location.href = `tel:${phone}`;
}

function openWhatsApp(phone) {
  if (!phone) {
    alert('رقم الهاتف غير متوفر');
    return;
  }
  // Remove any non-digit characters
  const clean = phone.replace(/\D/g, '');
  // Add country code if missing
  const whatsappNumber = clean.startsWith('2') ? clean : '2' + clean;
  window.open(`https://wa.me/${whatsappNumber}`, '_blank');
}

function showError(message) {
  dom.productGrid.innerHTML = `<div class="empty">${escapeHtml(message)}</div>`;
  dom.doctorGrid.innerHTML = `<div class="empty">${escapeHtml(message)}</div>`;
  dom.newsGrid.innerHTML = `<div class="empty">${escapeHtml(message)}</div>`;
}

// ========== EVENT LISTENERS ==========
function setupEventListeners() {
  // Theme - مع التحقق من وجود العنصر
  if (dom.themeToggle) {
    console.log('✅ themeToggle found, adding click listener');
    dom.themeToggle.addEventListener('click', (e) => {
      console.log('🖱️ Theme button clicked');
      e.preventDefault();
      e.stopPropagation();
      toggleTheme();
    });
  } else {
    console.error('❌ themeToggle NOT FOUND!');
  }
  
  // Menu
  if (dom.menuToggle) {
    dom.menuToggle.addEventListener('click', (e) => {
      e.preventDefault();
      toggleMenu();
    });
  }
  
  dom.nav?.querySelectorAll('a').forEach(link => {
    link.addEventListener('click', closeMenu);
  });
  
  // Search & Filter
  dom.productSearch?.addEventListener('input', renderProducts);
  dom.productCategory?.addEventListener('change', renderProducts);
  dom.doctorSearch?.addEventListener('input', renderDoctors);
  dom.newsCategory?.addEventListener('change', renderNews);
  
  // Modal
  dom.modalClose?.addEventListener('click', closeModal);
  dom.modal?.addEventListener('click', (e) => {
    if (e.target === dom.modal) closeModal();
  });
}

// ========== KEYBOARD SHORTCUTS ==========
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    closeModal();
    closeMenu();
  }
});
