// ==========================================
// Translation Dictionary (Bilingual support)
// ==========================================
const i18n = {
    en: {
        app_title: "ElecPredict",
        app_subtitle: "Smart Balance Forecaster",
        select_meter_title: "Select Electricity Meter",
        select_meter_desc: "Choose a meter ID from the local database to load real historical values and predict remaining balance days.",
        meter_label: "Meter ID",
        select_placeholder: "Select meter...",
        date_label: "Historical Reading Date",
        select_date_placeholder: "Choose a meter first...",
        simulation_title: "Live Parameters Simulator",
        sandbox_badge: "Simulation Sandbox",
        simulation_desc: "Tweak current usage metrics or add top-up amounts to simulate immediate impacts on depletion times.",
        sim_balance: "Current Balance (EGP)",
        sim_recharge: "Add Top-up (EGP)",
        sim_daily_kwh: "Daily Consumption (kWh)",
        sim_ac_hours: "AC Active Hours (per day)",
        reset_btn: "Reset to Original",
        predict_btn: "Calculate Forecast",
        days_unit: "Days Remaining",
        status_no_data: "No Data Loaded",
        depletion_est: "Balance Depletion Est.",
        alert_select_meter: "Please select a meter ID from the dropdown to run predictions.",
        billing_title: "Tariff & Billing",
        metric_tier: "Tariff Tier",
        metric_month_kwh: "Projected Monthly Usage",
        metric_month_cost: "Projected Monthly Cost",
        metric_remaining_kwh: "To Next Tier",
        spec_title: "Property Specs",
        spec_region: "Region",
        spec_location: "Property Type",
        spec_residents: "Residents",
        spec_ac_count: "AC count",
        chart_title: "Daily Balance Trend & Trajectory",
        chart_desc: "Electricity balance drawdown trajectory over the past week leading to estimated zero cutoff point.",
        footer_credits: "Smart Electricity Meter Forecaster.",
        status_critical: "Critical Alert",
        status_warning: "Low Balance Warning",
        status_healthy: "Healthy Status",
        alert_critical: "Cutoff imminent! Balance will run out in less than 3 days. Recharge immediately.",
        alert_warning: "Low balance. Remaining days are between 3 to 7 days. Plan to recharge soon.",
        alert_healthy: "Balance is healthy. Expected to last more than 7 days.",
        chart_balance: "Balance (EGP)",
        chart_forecast: "Forecast Path",
        nav_home: "Home",
        nav_dashboard: "Predictor Dashboard",
        nav_ocr: "OCR Reader",
        nav_anomaly: "Anomaly Detection",
        nav_agent: "AI Agent",
        ocr_title_page: "AI OCR Meter Scanner",
        ocr_desc_page: "Upload a photo of your meter LCD display or choose a preset sample. Our built-in OCR reads the balance and feeds it to the prediction model.",
        ocr_upload_header: "Meter Image Upload",
        ocr_drop_text: "Drag & drop meter photo, or click to browse",
        ocr_preset_title: "Or try a preset sample screen:",
        ocr_results_header: "Extracted Readings",
        ocr_parsed_balance: "Extracted Card Balance (EGP)",
        reset_btn_calc: "Calculate",
        anomaly_title_page: "Anomaly & Tamper Detection Sandbox",
        anomaly_desc_page: "Select a meter from the database and use sliders to simulate technical anomalies. Test the overfitted Model_Target_Days_Until_Balance_Zero classifier alongside physical diagnostics.",
        anomaly_risk_header: "Live Security Status",
        model_type_label: "Detection Model",
        slider_hour_label: "Time of Day (Hour)",
        models_registry_title: "Model Architecture & Pipeline",
        models_registry_desc: "A look inside the predictive machine learning models driving the ElecPredict intelligence engine.",
        pipe_step1: "Meter Stream",
        pipe_step1_details: "Voltage, Leakage, kWh",
        pipe_step2: "Feature Engine",
        pipe_step2_details: "Z-Scores, Lags, Dummies",
        pipe_step3: "Model Registry",
        pipe_step3_details: "XGBoost & Random Forest",
        pipe_step4: "Forecast Insights",
        pipe_step4_details: "Depletion Days & Alerts",
        model_depletion_title: "Credit Depletion Predictor",
        model_depletion_desc: "Predicts the exact number of days remaining before the prepaid smart meter balance hits zero.",
        model_anomaly_title: "Anomaly & Tamper Detector",
        model_anomaly_desc: "Analyzes electricity stream feeds to detect line tampering, bypasses, leakage, and hardware failures.",
        model_joblib_label: "Joblib File(s):",
        model_features_label: "Key Inputs:",
        model_depletion_feats: "Daily consumption, Tariff tier, AC count, Heater, Residents, Balance",
        model_anomaly_feats: "Earth Leakage, Power Mismatch, Inst. Power, Hour of Day, Voltage",
        hero_tag: "Smart Energy Platform",
        hero_headline: "Empower Your Home with Smart Energy Intelligence",
        hero_tagline: "Harness the power of machine learning to predict electricity card depletion dates, simulate usage shifts, and take charge of your monthly bills.",
        cta_launch: "Launch Predictor Dashboard",
        cta_learn: "View Tariff Rates",
        feat_title: "Core System Capabilities",
        feat_desc: "Discover how ElecPredict helps you avoid sudden outages and manage expenses.",
        feat_ai_title: "AI Depletion Forecasting",
        feat_ai_desc: "Trained Model_Target_Days_Until_Balance_Zero (XGBoost) model forecasts exactly when your credit will run out based on historical usage.",
        feat_sim_title: "Interactive Simulator",
        feat_sim_desc: "Simulate top-ups and adjust daily appliance usage to see instant predictive adjustments.",
        feat_calc_title: "Tier-Aware Billing",
        feat_calc_desc: "Calculates monthly utility costs taking into account the complex progressive tariff structure.",
        tariff_title: "Egyptian Residential Tariff Tiers",
        tariff_desc: "Official electricity tariff rates per kilowatt-hour (kWh).",
        th_tier: "Tier",
        th_range: "Consumption Range",
        th_rate: "Rate (EGP/kWh)",
        how_title: "How It Works",
        how_step1: "Select Meter ID",
        how_step1_desc: "Choose a smart meter from the dropdown menu to load historical usage records.",
        how_step2: "Analyze Usage Trends",
        how_step2_desc: "Observe historical daily drawdowns, current month bills, and tariff tiers.",
        how_step3: "Simulate and Forecast",
        how_step3_desc: "Drag simulator sliders to test future scenarios and predict the cutoff date.",
        ocr_crop_hint: "Draw a box around the meter display, then click \"Start OCR\"",
        ocr_start_btn: "Start OCR Reading",
        ocr_change_btn: "Change Image",
        ocr_status_preparing: "Preparing image...",
        ocr_status_sending: "Sending to AI model...",
        ocr_status_done: "Reading complete!",
        ocr_status_error: "OCR failed. Please try again with a clearer image."
    },
    ar: {
        app_title: "تنبؤ الكهرباء",
        app_subtitle: "متنبئ رصيد العداد الذكي",
        select_meter_title: "اختر عداد الكهرباء",
        select_meter_desc: "اختر رقم العداد من قاعدة البيانات المحلية لتحميل القراءات التاريخية والتنبؤ بالأيام المتبقية للرصيد.",
        meter_label: "رقم العداد",
        select_placeholder: "اختر عداد...",
        date_label: "تاريخ القراءة التاريخية",
        select_date_placeholder: "اختر العداد أولاً...",
        simulation_title: "محاكي المعايير المباشر",
        sandbox_badge: "بيئة المحاكاة التجريبية",
        simulation_desc: "قم بتعديل قيم الاستهلاك أو إضافة مبالغ شحن لمحاكاة التأثير المباشر على وقت نفاد الرصيد.",
        sim_balance: "الرصيد الحالي (جنيه)",
        sim_recharge: "إضافة شحنة (جنيه)",
        sim_daily_kwh: "الاستهلاك اليومي (كيلوواط ساعة)",
        sim_ac_hours: "ساعات عمل التكييف (يومياً)",
        reset_btn: "إعادة تعيين للأصل",
        predict_btn: "حساب التوقعات",
        days_unit: "يوم متبقي",
        status_no_data: "لا توجد قراءات",
        depletion_est: "تاريخ نفاد الرصيد المتوقع",
        alert_select_meter: "برجاء اختيار رقم العداد من القائمة لبدء التنبؤ والاستعلام.",
        billing_title: "شريحة الاستهلاك والفواتير",
        metric_tier: "شريحة الاستهلاك",
        metric_month_kwh: "الاستهلاك الشهري المتوقع",
        metric_month_cost: "التكلفة الشهرية المتوقعة",
        metric_remaining_kwh: "للشريحة القادمة",
        spec_title: "مواصفات العقار",
        spec_region: "المنطقة / المحافظة",
        spec_location: "نوع العقار",
        spec_residents: "عدد المقيمين",
        spec_ac_count: "أجهزة التكييف",
        chart_title: "مسار حركة الرصيد والتنبؤ",
        chart_desc: "رسم بياني يوضح معدل سحب الرصيد خلال الأيام السابقة مع رسم المسار المتوقع حتى النفاد.",
        footer_credits: "نظام ذكي للتنبؤ باستهلاك الكهرباء.",
        status_critical: "حالة حرجة",
        status_warning: "رصيد منخفض",
        alert_critical: "نفاد وشيك للرصيد! سينفد الرصيد في أقل من 3 أيام. يرجى الشحن فوراً لتجنب فصل الخدمة.",
        alert_warning: "رصيد منخفض. الأيام المتبقية تتراوح بين 3 إلى 7 أيام. خطط لشحن العداد قريباً.",
        alert_healthy: "الرصيد في حالة جيدة وآمنة. من المتوقع أن يستمر لأكثر من 7 أيام.",
        chart_balance: "الرصيد (جنيه)",
        chart_forecast: "المسار المتوقع",
        nav_home: "الرئيسية",
        nav_dashboard: "لوحة التنبؤ والمحاكاة",
        nav_ocr: "قارئ العداد (OCR)",
        nav_anomaly: "كشف الأعطال والتلاعب",
        nav_agent: "الوكيل الذكي",
        ocr_title_page: "قارئ العداد بالذكاء الاصطناعي",
        ocr_desc_page: "ارفع صورة لشاشة عداد الكهرباء الخاص بك أو اختر نموذجاً تجريبياً جاهزاً. سيقوم قارئ النصوص بقراءة الرصيد تلقائياً وحساب موعد نفاد الرصيد.",
        ocr_upload_header: "رفع صورة العداد",
        ocr_drop_text: "اسحب وأفلت صورة العداد هنا، أو اضغط للتصفح",
        ocr_preset_title: "أو جرب شاشة عداد تجريبية جاهزة:",
        ocr_results_header: "القراءات المستخرجة",
        ocr_parsed_balance: "الرصيد المستخرج من الكارت (جنيه)",
        reset_btn_calc: "حساب التوقع",
        anomaly_title_page: "محاكي وكشف الأعطال والتلاعب",
        anomaly_desc_page: "اختر عداداً من قاعدة البيانات وحرك مؤشرات الاستهلاك والكهرباء لتوليد ومحاكاة أعطال وتلاعب بالعداد، واختبر استجابة نموذج الذكاء الاصطناعي.",
        anomaly_risk_header: "حالة أمان العداد المباشرة",
        model_type_label: "نموذج الكشف",
        slider_hour_label: "وقت اليوم (ساعة)",
        models_registry_title: "معمارية النماذج ومسار المعالجة",
        models_registry_desc: "نظرة تفصيلية على نماذج تعلم الآلة التنبؤية التي تقود محرك ElecPredict الذكي.",
        pipe_step1: "تدفق القراءات",
        pipe_step1_details: "الجهد، التسريب، الكيلوواط",
        pipe_step2: "هندسة الخصائص",
        pipe_step2_details: "الدرجات المعيارية، الانحرافات",
        pipe_step3: "سجل النماذج",
        pipe_step3_details: "الغابات العشوائية وXGBoost",
        pipe_step4: "نتائج التنبؤ",
        pipe_step4_details: "أيام النفاد والتنبيهات",
        model_depletion_title: "متنبئ نفاد الرصيد",
        model_depletion_desc: "يتنبأ بعدد الأيام المتبقية بدقة قبل نفاد رصيد كارت العداد مسبق الدفع كلياً.",
        model_anomaly_title: "كاشف الأعطال والتلاعب",
        model_anomaly_desc: "يحلل البيانات اللحظية للعداد لكشف التلاعب المباشر أو سرقة التيار أو تسريب الكهرباء.",
        model_joblib_label: "ملفات النموذج (Joblib):",
        model_features_label: "المدخلات الأساسية:",
        model_depletion_feats: "الاستهلاك اليومي، شريحة الأسعار، أجهزة التكييف، السخان، السكان، الرصيد الحالي",
        model_anomaly_feats: "التسريب الأرضي، تباين الحمل، الطاقة اللحظية، ساعة اليوم، الجهد الكهربائي",
        hero_tag: "منصة الطاقة الذكية الأولى",
        hero_headline: "تحكّم في استهلاكك الكهربائي بذكاء واحترافية",
        hero_tagline: "استخدم قوة تعلم الآلة للتنبؤ الدقيق بموعد نفاد رصيد كارت الكهرباء، وحساب الشرائح والفاتورة المتوقعة ديناميكياً مع محاكي الأجهزة المنزلية المبتكر.",
        cta_launch: "ابدأ تشغيل لوحة التنبؤ",
        cta_learn: "عرض شرائح أسعار الكهرباء",
        feat_title: "أبرز مميزات المنصة الذكية",
        feat_desc: "اكتشف كيف يساعدك تطبيق ElecPredict في تجنب انقطاع التيار المفاجئ والتحكم التام بالمصاريف.",
        feat_ai_title: "التنبؤ الذكي بالاستهلاك",
        feat_ai_desc: "تنبؤات دقيقة مبنية على نموذج الذكاء الاصطناعي المخصص Model_Target_Days_Until_Balance_Zero للتنبؤ التلقائي بموعد نفاد الرصيد.",
        feat_sim_title: "محاكي الأجهزة التفاعلي",
        feat_sim_desc: "قم بتغيير ساعات عمل التكييف والاستهلاك اليومي لترى فوراً التغير المتوقع في رصيدك وأيام التشغيل.",
        feat_calc_title: "حساب الشرائح والفواتير",
        feat_calc_desc: "حساب فوري وتلقائي للفاتورة المتوقعة للشهر الحالي متماشياً مع تسعيرة الشرائح الرسمية.",
        tariff_title: "شرائح أسعار الكهرباء السكنية في مصر",
        tariff_desc: "الأسعار الرسمية المعتمدة لحساب الاستهلاك المنزلي لكل كيلوواط ساعة (kWh).",
        th_tier: "الشريحة",
        th_range: "نطاق الاستهلاك (كيلوواط ساعة)",
        th_rate: "سعر الكيلوواط ساعة (جنيه مصري)",
        how_title: "كيف تعمل المنصة؟",
        how_step1: "1. اختر رقم العداد",
        how_step1_desc: "اختر عداد الكهرباء الخاص بك من القائمة المنسدلة لتحميل كافة القراءات السابقة له.",
        how_step2: "2. استكشف الاستهلاك الحالي",
        how_step2_desc: "شاهد تفاصيل الفاتورة، الشريحة الحالية، ومسار سحب الرصيد على الرسم بياني.",
        how_step3: "3. قم بالمحاكاة والتنبؤ",
        how_step3_desc: "حرك مؤشرات الأجهزة وساعات التشغيل للحصول على تنبؤ فوري ومطابق للواقع لموعد نفاد الرصيد.",
        ocr_crop_hint: "ارسم مربعاً حول شاشة العداد، ثم اضغط \"ابدأ القراءة\"",
        ocr_start_btn: "ابدأ قراءة العداد",
        ocr_change_btn: "تغيير الصورة",
        ocr_status_preparing: "جاري تجهيز الصورة...",
        ocr_status_sending: "جاري القراءة بالموديل...",
        ocr_status_done: "اكتملت القراءة بنجاح!",
        ocr_status_error: "فشلت القراءة. حاول مرة أخرى بصورة أوضح."
    }
};

// Location Names Translations Mapping
const regionTranslations = {
    'Cairo': 'القاهرة',
    'Giza': 'الجيزة',
    'Alexandria': 'الإسكندرية',
    'Dakahlia': 'الدقهلية',
    'Qalyubia': 'القليوبية',
    'Sharqia': 'الشرقية',
    'Gharbia': 'الغربية',
    'Beheira': 'البحيرة',
    'Mansoura': 'المنصورة',
    'Minya': 'المنيا',
    'Assiut': 'أسيوط',
    'Port Said': 'بورسعيد',
    'Suez': 'السويس',
    'Luxor': 'الأقصر',
    'Aswan': 'أسوان'
};

const locationTranslations = {
    'Apartment': 'شقة',
    'Villa': 'فيلا',
    'Office': 'مكتب',
    'Shop': 'محل تجاري',
    'Workshop': 'ورشة عمل'
};

const meterFriendlyNames = {
    en: {
        'EGY-ALX-000002': 'Residential Apartment',
        'EGY-ALX-000010': 'Retail Shop',
        'EGY-ALX-000011': 'Private Villa',
        'EGY-ALX-000015': 'Industrial Workshop',
        'EGY-ALX-000022': 'Rental Apartment',
        'EGY-ALX-000034': 'Business Office',
        'EGY-ALX-000041': 'Family Apartment',
        'EGY-ALX-000047': 'Commercial Shop'
    },
    ar: {
        'EGY-ALX-000002': 'عداد الشقة السكنية',
        'EGY-ALX-000010': 'عداد المحل التجاري',
        'EGY-ALX-000011': 'عداد الفيلا الخاصة',
        'EGY-ALX-000015': 'عداد الورشة الصناعية',
        'EGY-ALX-000022': 'عداد الشقة المؤجرة',
        'EGY-ALX-000034': 'عداد المكتب الإداري',
        'EGY-ALX-000041': 'عداد الشقة العائلية',
        'EGY-ALX-000047': 'عداد المتجر التجاري'
    }
};

// State Variables
let currentLang = 'en';
let metersData = {};
let selectedMeterId = '';
let selectedRecord = null;
let historicalRecords = [];
let balanceChart = null;
let originalBalance = 0;
let originalDailyKwh = 0;

// ==========================================
// Initialization
// ==========================================
document.addEventListener('DOMContentLoaded', () => {
    initLocalization();
    initEventListeners();
    fetchMeters();
    initChart();
    checkOcrLocalStorage();
    initOCRPage();
    initAnomalyPage();
});

// ==========================================
// Localization Logic
// ==========================================
function initLocalization() {
    const langBtn = document.getElementById('lang-btn');
    langBtn.addEventListener('click', () => {
        currentLang = currentLang === 'en' ? 'ar' : 'en';
        applyLanguage(currentLang);
    });
    applyLanguage(currentLang);
}

function applyLanguage(lang) {
    const htmlTag = document.documentElement;
    const langText = document.getElementById('lang-text');
    
    htmlTag.setAttribute('lang', lang);
    htmlTag.setAttribute('dir', lang === 'ar' ? 'rtl' : 'ltr');
    langText.textContent = lang === 'ar' ? 'English' : 'العربية';
    
    // Apply text strings to DOM (safety checked)
    document.querySelectorAll('[data-i18n]').forEach(elem => {
        const key = elem.getAttribute('data-i18n');
        if (i18n[lang][key]) {
            elem.textContent = i18n[lang][key];
        }
    });

    // Update Slider Labels & Location Names translation (safely check page context)
    const balanceRange = document.getElementById('sim-balance-range');
    if (balanceRange) {
        updateSliderLabelDisplays();
    }
    
    const select = document.getElementById('meter-select');
    if (select && metersData && Object.keys(metersData).length > 0) {
        populateMeterDropdown();
    }

    if (selectedRecord) {
        const specsElem = document.getElementById('spec-location');
        if (specsElem) {
            updatePropertySpecs(selectedRecord);
        }
        
        const predNumElem = document.getElementById('prediction-number');
        if (predNumElem) {
            const days = parseFloat(predNumElem.textContent) || 0;
            updateAlertBox(days);
        }
        
        const chartCanvas = document.getElementById('balanceChart');
        if (chartCanvas) {
            updateChart();
        }
    }
}

// ==========================================
// API Calls & Meter Selection
// ==========================================
function fetchMeters() {
    fetch('/api/meters')
        .then(res => res.json())
        .then(data => {
            metersData = data;
            populateMeterDropdown();
            populateAnomalyMeterDropdown();
        })
        .catch(err => console.error("Error fetching meters:", err));
}

function populateMeterDropdown() {
    const select = document.getElementById('meter-select');
    if (!select) return; // Safety guard for Landing Page
    
    const previousVal = select.value;
    select.innerHTML = '';
    
    const defaultOpt = document.createElement('option');
    defaultOpt.value = "";
    defaultOpt.disabled = true;
    defaultOpt.selected = !previousVal;
    defaultOpt.textContent = i18n[currentLang]['select_placeholder'];
    select.appendChild(defaultOpt);

    Object.keys(metersData).forEach(mId => {
        const opt = document.createElement('option');
        opt.value = mId;
        opt.textContent = (meterFriendlyNames[currentLang] && meterFriendlyNames[currentLang][mId]) 
                           ? meterFriendlyNames[currentLang][mId] 
                           : mId;
        opt.selected = (mId === previousVal);
        select.appendChild(opt);
    });

    if (previousVal) {
        select.value = previousVal;
    }
}

function initEventListeners() {
    const meterSelect = document.getElementById('meter-select');
    const predictBtn = document.getElementById('predict-btn');
    const resetBtn = document.getElementById('reset-sim-btn');

    if (meterSelect) {
        meterSelect.addEventListener('change', (e) => {
            selectedMeterId = e.target.value;
            historicalRecords = metersData[selectedMeterId];
            
            // Automatically select the latest record (last in array)
            if (historicalRecords && historicalRecords.length > 0) {
                selectedRecord = historicalRecords[historicalRecords.length - 1];
                loadRecordDetails(selectedRecord);
            }
        });
    }

    // Debounce helper to prevent flooding backend with requests during slider dragging
    function debounce(func, wait) {
        let timeout;
        return function(...args) {
            clearTimeout(timeout);
            timeout = setTimeout(() => func.apply(this, args), wait);
        };
    }

    const debouncedPredict = debounce(triggerPrediction, 120);

    // Sliders event listeners
    const sliders = [
        'sim-balance-range',
        'sim-recharge-range',
        'sim-daily-kwh-range',
        'sim-ac-hours-range'
    ];

    sliders.forEach(id => {
        const input = document.getElementById(id);
        if (input) {
            input.addEventListener('input', () => {
                updateSliderLabelDisplays(); // Updates values instantly locally
                debouncedPredict();          // Debounced API prediction request
            });
        }
    });

    if (predictBtn) {
        predictBtn.addEventListener('click', triggerPrediction);
    }
    if (resetBtn) {
        resetBtn.addEventListener('click', () => {
            if (selectedRecord) {
                loadRecordDetails(selectedRecord);
            }
        });
    }
}

function loadRecordDetails(record) {
    if (!record) return;

    // Save original values for the simulator reactivity check
    originalBalance = record.balance_egp || 0;
    originalDailyKwh = record.daily_kwh || 15;

    // Load specs and translate them if Arabic is selected
    updatePropertySpecs(record);

    // Billing metrics are now calculated and updated dynamically in updatePredictionResults()

    // Initialize Simulator sliders
    const balanceRange = document.getElementById('sim-balance-range');
    const rechargeRange = document.getElementById('sim-recharge-range');
    const dailyKwhRange = document.getElementById('sim-daily-kwh-range');
    const acHoursRange = document.getElementById('sim-ac-hours-range');

    balanceRange.value = record.balance_egp || 0;
    rechargeRange.value = 0;
    dailyKwhRange.value = record.daily_kwh || 15;
    acHoursRange.value = record.ac_avg_hours_per_day || 0;

    updateSliderLabelDisplays();

    // Enable Buttons
    document.getElementById('predict-btn').disabled = false;
    document.getElementById('reset-sim-btn').disabled = false;

    // Run initial prediction
    triggerPrediction();
}

function updatePropertySpecs(record) {
    const locName = record.location_type || '-';

    // Apply translations in Arabic language mode
    const translatedLocation = currentLang === 'ar' ? (locationTranslations[locName] || locName) : locName;

    document.getElementById('spec-location').textContent = translatedLocation;
    document.getElementById('spec-residents').textContent = record.num_residents || '-';
    document.getElementById('spec-ac-count').textContent = record.ac_count || '-';
}

function updateSliderLabelDisplays() {
    const balanceRange = document.getElementById('sim-balance-range');
    if (!balanceRange) return; // Safety guard for Landing Page

    const balVal = balanceRange.value;
    const recVal = document.getElementById('sim-recharge-range').value;
    const kwhVal = document.getElementById('sim-daily-kwh-range').value;
    const acVal = document.getElementById('sim-ac-hours-range').value;

    const enSuffixes = { bal: ' EGP', rec: ' EGP', kwh: ' kWh', ac: ' Hours' };
    const arSuffixes = { bal: ' ج.م', rec: ' ج.م', kwh: ' ك.و.س', ac: ' ساعة' };
    const suf = currentLang === 'ar' ? arSuffixes : enSuffixes;

    document.getElementById('val-balance').textContent = balVal + suf.bal;
    document.getElementById('val-recharge').textContent = '+' + recVal + suf.rec;
    document.getElementById('val-daily-kwh').textContent = kwhVal + suf.kwh;
    document.getElementById('val-ac-hours').textContent = acVal + suf.ac;
}

// ==========================================
// Inference execution
// ==========================================
function triggerPrediction() {
    if (!selectedRecord) return;

    const simBalance = parseFloat(document.getElementById('sim-balance-range').value);
    const simRecharge = parseFloat(document.getElementById('sim-recharge-range').value);
    const simDailyKwh = parseFloat(document.getElementById('sim-daily-kwh-range').value);
    const simAcHours = parseFloat(document.getElementById('sim-ac-hours-range').value);

    let payload = { ...selectedRecord };

    // Calculate total simulated daily kWh including AC contribution (approx 1.8 kWh per hour of active AC usage)
    const totalDailyKwh = simDailyKwh + (simAcHours * 1.8);

    payload.balance_egp = simBalance + simRecharge;
    payload.daily_kwh = totalDailyKwh;
    payload.ac_avg_hours_per_day = simAcHours;
    payload.balance_kwh_equivalent = payload.balance_egp / 1.3;
    
    // Pass original values to backend to detect simulation active state
    payload.balance_egp_original = originalBalance;
    payload.daily_kwh_original = originalDailyKwh;
    
    // Scale cost and phase current to match simulated usage
    payload.daily_cost_egp = totalDailyKwh * 1.3;
    payload.daily_avg_current_amp_phase = totalDailyKwh * 0.21;

    // Propagate simulated daily kWh to lag and rolling features to make model highly reactive
    payload.daily_kwh_lag_1 = totalDailyKwh;
    payload.daily_kwh_lag_3 = totalDailyKwh;
    payload.daily_kwh_lag_7 = totalDailyKwh;
    payload.rolling_mean_7 = totalDailyKwh;
    payload.rolling_mean_30 = totalDailyKwh;
    payload.rolling_max_7 = totalDailyKwh;

    fetch('/api/predict', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            updatePredictionResults(data.prediction, payload.balance_egp);
        } else {
            console.error("API error:", data.error);
        }
    })
    .catch(err => console.error("Error predicting:", err));
}

function updatePredictionResults(daysRemaining, simulatedBalance) {
    const valElem = document.getElementById('prediction-number');
    const depletionDateElem = document.getElementById('depletion-date');
    const gaugeBar = document.getElementById('gauge-bar');

    // 1. Animate counting value
    animateValue(valElem, parseFloat(valElem.textContent) || 0, daysRemaining, 800);

    // 2. Set estimated depletion date
    const baseDate = new Date(selectedRecord.date);
    baseDate.setDate(baseDate.getDate() + Math.ceil(daysRemaining));
    const options = { year: 'numeric', month: 'long', day: 'numeric' };
    depletionDateElem.textContent = baseDate.toLocaleDateString(currentLang === 'ar' ? 'ar-EG' : 'en-US', options);

    // 3. Update radial gauge dashoffset (490 is the full perimeter of r=78 circle)
    const maxDaysRange = 30;
    const progressPercent = Math.min(1.0, daysRemaining / maxDaysRange);
    const offsetValue = 490 - (progressPercent * 490);
    gaugeBar.style.strokeDashoffset = offsetValue;

    // 4. Update status colors & messages
    updateAlertBox(daysRemaining);
    
    // 5. Update graph trajectory with simulated prediction line
    updateChart(daysRemaining, simulatedBalance);

    // 6. Calculate and Update Projected Monthly Billing Metrics
    const simDailyKwh = parseFloat(document.getElementById('sim-daily-kwh-range').value);
    const simAcHours = parseFloat(document.getElementById('sim-ac-hours-range').value);
    const totalDailyKwh = simDailyKwh + (simAcHours * 1.8);
    const projectedUsage = totalDailyKwh * 30;

    // Calculate the actual billing rate of the loaded meter from the database record to support both Residential and Commercial tariffs
    const baseRate = selectedRecord.current_month_cost_egp / Math.max(1.0, selectedRecord.current_month_kwh);
    const isCommercial = baseRate > 2.0;

    // Estimate Tariff Tier and Rate based on monthly consumption
    let projectedTier = 3;
    let rate = 0.83;
    let maxTierReached = false;

    if (isCommercial) {
        // Commercial flat-rate property (e.g. shops)
        projectedTier = selectedRecord.current_tariff_tier || 1;
        rate = baseRate;
        maxTierReached = true;
    } else {
        // Progressive residential property
        if (projectedUsage <= 50) {
            projectedTier = 1;
            rate = 0.58;
        } else if (projectedUsage <= 100) {
            projectedTier = 2;
            rate = 0.68;
        } else if (projectedUsage <= 200) {
            projectedTier = 3;
            rate = 0.83;
        } else if (projectedUsage <= 350) {
            projectedTier = 4;
            rate = 1.25;
        } else if (projectedUsage <= 650) {
            projectedTier = 5;
            rate = 1.40;
        } else if (projectedUsage <= 1000) {
            projectedTier = 6;
            rate = 1.50;
        } else {
            projectedTier = 7;
            rate = 1.65;
            maxTierReached = true;
        }
    }

    const projectedCost = projectedUsage * rate;

    // Calculate remaining kWh to next tier boundary
    let remainingKwh = 0;
    if (!isCommercial) {
        if (projectedUsage <= 50) {
            remainingKwh = 50 - projectedUsage;
        } else if (projectedUsage <= 100) {
            remainingKwh = 100 - projectedUsage;
        } else if (projectedUsage <= 200) {
            remainingKwh = 200 - projectedUsage;
        } else if (projectedUsage <= 350) {
            remainingKwh = 350 - projectedUsage;
        } else if (projectedUsage <= 650) {
            remainingKwh = 650 - projectedUsage;
        } else if (projectedUsage <= 1000) {
            remainingKwh = 1000 - projectedUsage;
        } else {
            maxTierReached = true;
        }
    }

    // Update DOM fields
    document.getElementById('val-tier').textContent = projectedTier;
    document.getElementById('val-month-kwh').textContent = `${projectedUsage.toFixed(1)} kWh`;
    document.getElementById('val-month-cost').textContent = `${projectedCost.toFixed(1)} EGP`;

    if (maxTierReached) {
        document.getElementById('val-next-tier').textContent = currentLang === 'ar' ? 'أقصى شريحة استهلاك' : 'Max Tier Reached';
    } else {
        document.getElementById('val-next-tier').textContent = `${remainingKwh.toFixed(1)} kWh`;
    }
}

function updateAlertBox(days) {
    const alertBox = document.getElementById('status-alert-box');
    const alertIcon = alertBox.querySelector('.alert-icon');
    const alertMsg = document.getElementById('status-message');
    const badge = document.getElementById('status-badge');
    const progressRing = document.getElementById('gauge-bar');

    alertBox.className = 'status-alert';
    badge.className = 'badge';

    if (days < 3) {
        alertBox.classList.add('danger');
        badge.classList.add('badge-rose');
        badge.textContent = i18n[currentLang]['status_critical'];
        alertMsg.textContent = i18n[currentLang]['alert_critical'];
        alertIcon.className = 'fa-solid fa-triangle-exclamation alert-icon';
        progressRing.style.stroke = 'var(--accent-rose)';
    } else if (days >= 3 && days <= 7) {
        alertBox.classList.add('warning');
        badge.classList.add('badge-amber');
        badge.textContent = i18n[currentLang]['status_warning'];
        alertMsg.textContent = i18n[currentLang]['alert_warning'];
        alertIcon.className = 'fa-solid fa-circle-exclamation alert-icon';
        progressRing.style.stroke = 'var(--accent-amber)';
    } else {
        alertBox.classList.add('success');
        badge.classList.add('badge-green');
        badge.textContent = i18n[currentLang]['status_healthy'];
        alertMsg.textContent = i18n[currentLang]['alert_healthy'];
        alertIcon.className = 'fa-solid fa-circle-check alert-icon';
        progressRing.style.stroke = 'var(--accent-green)';
    }
}

// Counting value animation helper
function animateValue(obj, start, end, duration) {
    if (isNaN(start)) start = 0;
    if (start === end) {
        obj.textContent = end.toFixed(1);
        return;
    }
    let startTimestamp = null;
    const step = (timestamp) => {
        if (!startTimestamp) startTimestamp = timestamp;
        const progress = Math.min((timestamp - startTimestamp) / duration, 1);
        const currentVal = progress * (end - start) + start;
        obj.textContent = currentVal.toFixed(1);
        if (progress < 1) {
            window.requestAnimationFrame(step);
        }
    };
    window.requestAnimationFrame(step);
}

// ==========================================
// Charting Trajectory
// ==========================================
function initChart() {
    const canvas = document.getElementById('balanceChart');
    if (!canvas) return; // Safety guard for Landing Page
    
    const ctx = canvas.getContext('2d');
    balanceChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: i18n[currentLang]['chart_balance'],
                    data: [],
                    borderColor: '#6c5ce7',
                    backgroundColor: 'rgba(108, 92, 231, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.3,
                    pointBackgroundColor: '#00f2fe',
                    pointBorderColor: '#ffffff',
                    pointHoverRadius: 6
                },
                {
                    label: i18n[currentLang]['chart_forecast'],
                    data: [],
                    borderColor: '#ff4757',
                    borderDash: [5, 5],
                    borderWidth: 2,
                    fill: false,
                    tension: 0,
                    pointRadius: 0
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    labels: {
                        color: '#909bb4',
                        font: {
                            family: currentLang === 'ar' ? 'Cairo' : 'Inter',
                            size: 11
                        }
                    }
                }
            },
            scales: {
                x: {
                    grid: {
                        color: 'rgba(255, 255, 255, 0.03)'
                    },
                    ticks: {
                        color: '#5e6b89',
                        font: {
                            family: currentLang === 'ar' ? 'Cairo' : 'Inter',
                            size: 10
                        }
                    }
                },
                y: {
                    grid: {
                        color: 'rgba(255, 255, 255, 0.03)'
                    },
                    ticks: {
                        color: '#5e6b89',
                        font: {
                            size: 10
                        }
                    }
                }
            }
        }
    });
}

function updateChart(predictedDays = 0, currentBalance = 0) {
    if (!balanceChart || !historicalRecords.length) return;

    const curIndex = historicalRecords.findIndex(r => r.date === selectedRecord.date);
    const historyWindow = historicalRecords.slice(Math.max(0, curIndex - 9), curIndex + 1);

    const labels = historyWindow.map(r => r.date);
    const dataVals = historyWindow.map(r => r.balance_egp);

    balanceChart.data.labels = [...labels];
    balanceChart.data.datasets[0].data = [...dataVals];
    balanceChart.data.datasets[0].label = i18n[currentLang]['chart_balance'];

    balanceChart.data.datasets[1].data = [];
    balanceChart.data.datasets[1].label = i18n[currentLang]['chart_forecast'];

    if (predictedDays > 0) {
        const lastIdx = dataVals.length - 1;
        
        let forecastLabels = [...labels];
        let forecastVals = Array(dataVals.length).fill(null);
        forecastVals[lastIdx] = currentBalance;

        const lastDate = new Date(selectedRecord.date);
        
        lastDate.setDate(lastDate.getDate() + Math.ceil(predictedDays));
        const dateStr = lastDate.toISOString().split('T')[0];
        
        forecastLabels.push(dateStr);
        forecastVals.push(0);

        balanceChart.data.labels = forecastLabels;
        balanceChart.data.datasets[1].data = forecastVals;
    }

    balanceChart.options.plugins.legend.labels.font.family = currentLang === 'ar' ? 'Cairo' : 'Inter';
    balanceChart.options.scales.x.ticks.font.family = currentLang === 'ar' ? 'Cairo' : 'Inter';

    balanceChart.update();
}

// ==========================================
// OCR Reader Logic
// ==========================================
let ocrResultVal = 0;
let cropperInstance = null;
let ocrUploadedFile = null;

function triggerFileInputClick() {
    const fileInput = document.getElementById('file-input');
    if (fileInput) {
        fileInput.click();
    }
}

function checkOcrLocalStorage() {
    const ocrBalance = localStorage.getItem('ocr_extracted_balance');
    if (ocrBalance) {
        const meterSelect = document.getElementById('meter-select');
        const balanceNum = document.getElementById('sim-balance-number');
        const balanceRange = document.getElementById('sim-balance-range');
        
        if (meterSelect && balanceNum && balanceRange) {
            // Select Apartment meter (EGY-ALX-000002 is Apartment type)
            meterSelect.value = 'EGY-ALX-000002';
            
            // Dispatch change event to load specifications and sliders
            const event = new Event('change');
            meterSelect.dispatchEvent(event);
            
            // Override balance with OCR extracted value
            balanceNum.value = ocrBalance;
            balanceRange.value = ocrBalance;
            
            localStorage.removeItem('ocr_extracted_balance');
            
            // Allow dashboard DOM and stats to populate before predicting
            setTimeout(() => {
                const predictBtn = document.getElementById('predict-btn');
                if (predictBtn) predictBtn.click();
            }, 600);
        }
    }
}

function initOCRPage() {
    const dropzone = document.getElementById('dropzone');
    if (!dropzone) return; // Safety guard for other pages
    
    const fileInput = document.getElementById('file-input');
    const prompt = document.getElementById('dropzone-prompt');
    const previewContainer = document.getElementById('preview-container');
    const previewImage = document.getElementById('image-preview');
    const laser = document.getElementById('scan-laser');
    
    dropzone.addEventListener('click', triggerFileInputClick);
    
    dropzone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropzone.classList.add('dragover');
    });
    
    dropzone.addEventListener('dragleave', () => {
        dropzone.classList.remove('dragover');
    });
    
    dropzone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropzone.classList.remove('dragover');
        if (e.dataTransfer.files.length) {
            handleOcrFile(e.dataTransfer.files[0]);
        }
    });
    
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length) {
            handleOcrFile(e.target.files[0]);
        }
    });
}

function handleOcrFile(file) {
    const prompt = document.getElementById('dropzone-prompt');
    const previewContainer = document.getElementById('preview-container');
    const previewImage = document.getElementById('image-preview');
    const startBtn = document.getElementById('ocr-start-btn');
    const changeBtn = document.getElementById('ocr-change-btn');
    const errorMsg = document.getElementById('ocr-error-msg');
    const statusContainer = document.getElementById('ocr-status-container');
    const dropzone = document.getElementById('dropzone');
    
    // Store file for later upload
    ocrUploadedFile = file;
    
    // Reset UI
    prompt.style.display = 'none';
    previewContainer.style.display = 'block';
    if (startBtn) startBtn.style.display = 'flex';
    if (changeBtn) changeBtn.style.display = 'flex';
    errorMsg.style.display = 'none';
    statusContainer.style.display = 'none';
    
    // Disable dropzone click to upload listener so clicking / dragging cropper handles does not trigger fileInput click
    if (dropzone) {
        dropzone.removeEventListener('click', triggerFileInputClick);
        dropzone.style.cursor = 'default';
    }
    
    // Destroy previous cropper if any
    if (cropperInstance) {
        cropperInstance.destroy();
        cropperInstance = null;
    }
    
    const reader = new FileReader();
    reader.onload = (e) => {
        previewImage.src = e.target.result;
        
        // Wait for image to load before initializing Cropper
        previewImage.onload = () => {
            cropperInstance = new Cropper(previewImage, {
                aspectRatio: NaN,        // free-form selection
                viewMode: 1,             // restrict crop box to canvas
                guides: true,
                center: true,
                highlight: true,
                background: false,
                autoCropArea: 0.6,       // initial crop covers 60% of image
                responsive: true,
                ready() {
                    // Style the cropper modal/backdrop for dark theme
                    const container = document.querySelector('.cropper-container');
                    if (container) {
                        container.style.borderRadius = '8px';
                    }
                }
            });
        };
    };
    reader.readAsDataURL(file);
}

function triggerServerOcr() {
    if (!ocrUploadedFile) return;
    
    const fill = document.getElementById('ocr-progress-fill');
    const statusText = document.getElementById('ocr-status-text');
    const statusContainer = document.getElementById('ocr-status-container');
    const startBtn = document.getElementById('ocr-start-btn');
    const errorMsg = document.getElementById('ocr-error-msg');
    
    // Show progress, hide button during processing
    statusContainer.style.display = 'block';
    startBtn.disabled = true;
    startBtn.style.opacity = '0.5';
    errorMsg.style.display = 'none';
    
    fill.style.width = '20%';
    statusText.textContent = i18n[currentLang]['ocr_status_preparing'];
    
    // Get bbox from Cropper.js
    let bboxJson = null;
    if (cropperInstance) {
        const cropData = cropperInstance.getData(true); // rounded integer values
        // Cropper returns {x, y, width, height} relative to the original image
        bboxJson = JSON.stringify([cropData.x, cropData.y, cropData.width, cropData.height]);
    }
    
    // Build FormData
    const formData = new FormData();
    formData.append('image', ocrUploadedFile);
    formData.append('reading_type', 'balance_egp');
    if (bboxJson) {
        formData.append('bbox', bboxJson);
    }
    
    fill.style.width = '50%';
    statusText.textContent = i18n[currentLang]['ocr_status_sending'];
    
    fetch('/api/ocr', {
        method: 'POST',
        body: formData
    })
    .then(res => res.json())
    .then(data => {
        fill.style.width = '100%';
        startBtn.disabled = false;
        startBtn.style.opacity = '1';
        
        if (data.success) {
            statusText.textContent = i18n[currentLang]['ocr_status_done'];
            
            const reading = parseFloat(data.meter_reading) || 0;
            document.getElementById('ocr-balance-input').value = reading;
            
            // Show confidence info in status
            const confPct = Math.round((data.confidence || 0) * 100);
            const qualityText = data.image_quality || '';
            statusText.textContent += ` (${currentLang === 'ar' ? 'الثقة' : 'Confidence'}: ${confPct}%, ${currentLang === 'ar' ? 'الجودة' : 'Quality'}: ${qualityText})`;
            
            runPredictionFromOCR();
        } else {
            // Show real error — NEVER fake a number
            statusText.textContent = i18n[currentLang]['ocr_status_error'];
            errorMsg.style.display = 'block';
            errorMsg.textContent = data.error || (currentLang === 'ar' ? 'حدث خطأ غير متوقع' : 'An unexpected error occurred');
        }
    })
    .catch(err => {
        console.error('OCR API Error:', err);
        fill.style.width = '100%';
        startBtn.disabled = false;
        startBtn.style.opacity = '1';
        
        // Show real error — NEVER fake a number
        statusText.textContent = i18n[currentLang]['ocr_status_error'];
        errorMsg.style.display = 'block';
        errorMsg.textContent = currentLang === 'ar' 
            ? 'تعذر الاتصال بالخادم. تأكد من تشغيل السيرفر وحاول مرة أخرى.' 
            : 'Could not connect to server. Make sure the Flask app is running.';
    });
}

function selectPreset(presetId, val) {
    // Highlight selected card
    document.querySelectorAll('.preset-card').forEach(c => c.classList.remove('active'));
    document.getElementById(`preset-card-${presetId}`).classList.add('active');
    
    // Destroy active cropper if loaded
    if (cropperInstance) {
        cropperInstance.destroy();
        cropperInstance = null;
    }
    
    const prompt = document.getElementById('dropzone-prompt');
    const previewContainer = document.getElementById('preview-container');
    const previewImage = document.getElementById('image-preview');
    const startBtn = document.getElementById('ocr-start-btn');
    const changeBtn = document.getElementById('ocr-change-btn');
    const errorMsg = document.getElementById('ocr-error-msg');
    const statusContainer = document.getElementById('ocr-status-container');
    const fill = document.getElementById('ocr-progress-fill');
    const statusText = document.getElementById('ocr-status-text');
    const dropzone = document.getElementById('dropzone');
    
    prompt.style.display = 'none';
    previewContainer.style.display = 'block';
    if (startBtn) startBtn.style.display = 'none';
    if (changeBtn) changeBtn.style.display = 'flex'; // Allow changing/resetting back to dropzone
    if (errorMsg) errorMsg.style.display = 'none';
    statusContainer.style.display = 'block';
    
    if (dropzone) {
        dropzone.removeEventListener('click', triggerFileInputClick);
        dropzone.style.cursor = 'default';
    }
    
    // Draw a simulated meter screen mockup inside image preview
    previewImage.src = 'data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="300" height="200" viewBox="0 0 300 200" style="background:%23161b2d;"><rect x="10" y="10" width="280" height="180" rx="10" fill="%230b0f19" stroke="%2339ff14" stroke-width="2"/><text x="150" y="105" font-family="monospace" font-size="36" font-weight="bold" fill="%2339ff14" text-anchor="middle">' + val.toFixed(2) + ' EGP</text><text x="150" y="150" font-family="sans-serif" font-size="12" fill="%235e6b89" text-anchor="middle">Smart Card Balance</text></svg>';
    
    let progress = 0;
    const interval = setInterval(() => {
        progress += 10;
        fill.style.width = `${progress}%`;
        statusText.textContent = currentLang === 'ar' 
            ? `جاري قراءة الشاشة التجريبية: ${progress}%` 
            : `Reading preset screen: ${progress}%`;
        
        if (progress >= 100) {
            clearInterval(interval);
            statusText.textContent = currentLang === 'ar' ? 'اكتملت القراءة بنجاح!' : 'Preset read successfully!';
            document.getElementById('ocr-balance-input').value = val;
            runPredictionFromOCR();
        }
    }, 120);
}

function resetOcrDropzone() {
    const fileInput = document.getElementById('file-input');
    if (fileInput) fileInput.value = '';
    
    ocrUploadedFile = null;
    
    if (cropperInstance) {
        cropperInstance.destroy();
        cropperInstance = null;
    }
    
    const prompt = document.getElementById('dropzone-prompt');
    const previewContainer = document.getElementById('preview-container');
    const startBtn = document.getElementById('ocr-start-btn');
    const changeBtn = document.getElementById('ocr-change-btn');
    const statusContainer = document.getElementById('ocr-status-container');
    const errorMsg = document.getElementById('ocr-error-msg');
    const dropzone = document.getElementById('dropzone');
    
    if (prompt) prompt.style.display = 'block';
    if (previewContainer) previewContainer.style.display = 'none';
    if (startBtn) startBtn.style.display = 'none';
    if (changeBtn) changeBtn.style.display = 'none';
    if (statusContainer) statusContainer.style.display = 'none';
    if (errorMsg) errorMsg.style.display = 'none';
    
    // Deselect all active preset cards
    document.querySelectorAll('.preset-card').forEach(c => c.classList.remove('active'));
    
    if (dropzone) {
        dropzone.addEventListener('click', triggerFileInputClick);
        dropzone.style.cursor = 'pointer';
    }
}

function runPredictionFromOCR() {
    const val = parseFloat(document.getElementById('ocr-balance-input').value) || 0;
    const daysVal = document.getElementById('ocr-days-val');
    const cutoffVal = document.getElementById('ocr-cutoff-val');
    const badge = document.getElementById('ocr-status-badge');
    const badgeText = document.getElementById('ocr-badge-text');
    
    daysVal.textContent = '--';
    cutoffVal.textContent = '--';
    
    fetch('/api/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            balance_egp: val,
            daily_kwh: 15.0, // Assumed constant daily consumption
            current_tariff_tier: 3, // Standard tier
            balance_egp_original: val,
            daily_kwh_original: 15.0
        })
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            const days = data.prediction;
            daysVal.textContent = days.toFixed(1);
            
            // Expected cutoff date calculation
            const today = new Date();
            today.setDate(today.getDate() + Math.ceil(days));
            cutoffVal.textContent = today.toISOString().split('T')[0];
            
            // Warning badges
            badge.className = 'badge-status';
            if (days < 3) {
                badge.classList.add('status-critical');
                badgeText.textContent = currentLang === 'ar' ? 'حرجة' : 'Critical';
            } else if (days < 7) {
                badge.classList.add('status-warning');
                badgeText.textContent = currentLang === 'ar' ? 'رصيد منخفض' : 'Warning';
            } else {
                badge.classList.add('status-healthy');
                badgeText.textContent = currentLang === 'ar' ? 'آمن' : 'Healthy';
            }
        }
    })
    .catch(err => console.error("Error predicting from OCR:", err));
}

function applyToDashboard() {
    const val = parseFloat(document.getElementById('ocr-balance-input').value) || 0;
    localStorage.setItem('ocr_extracted_balance', val);
    window.location.href = '/dashboard';
}

// ==========================================
// Anomaly Detection Sandbox Logic
// ==========================================
let anomalySelectedRecord = null;
let anomalyTimer = null;

function populateAnomalyMeterDropdown() {
    const select = document.getElementById('anomaly-meter-select');
    if (!select) return;
    
    select.innerHTML = '';
    const defaultOpt = document.createElement('option');
    defaultOpt.value = "";
    defaultOpt.disabled = true;
    defaultOpt.selected = true;
    defaultOpt.textContent = i18n[currentLang]['select_placeholder'];
    select.appendChild(defaultOpt);
    
    Object.keys(metersData).forEach(mId => {
        const opt = document.createElement('option');
        opt.value = mId;
        opt.textContent = (meterFriendlyNames[currentLang] && meterFriendlyNames[currentLang][mId]) 
                           ? meterFriendlyNames[currentLang][mId] 
                           : mId;
        select.appendChild(opt);
    });
}

function initAnomalyPage() {
    const meterSelect = document.getElementById('anomaly-meter-select');
    if (!meterSelect) return;
    
    const dateSelect = document.getElementById('anomaly-date-select');
    const resetBtn = document.getElementById('anomaly-reset-btn');
    
    meterSelect.addEventListener('change', (e) => {
        const mId = e.target.value;
        dateSelect.innerHTML = '';
        dateSelect.disabled = true;
        resetBtn.disabled = true;
        
        const defaultOpt = document.createElement('option');
        defaultOpt.value = "";
        defaultOpt.textContent = currentLang === 'ar' ? 'اختر التاريخ...' : 'Select Date...';
        dateSelect.appendChild(defaultOpt);
        
        if (metersData[mId]) {
            metersData[mId].forEach(record => {
                const opt = document.createElement('option');
                opt.value = record.date;
                opt.textContent = record.date;
                dateSelect.appendChild(opt);
            });
            dateSelect.disabled = false;
        }
    });
    
    dateSelect.addEventListener('change', (e) => {
        const date = e.target.value;
        const mId = meterSelect.value;
        if (metersData[mId]) {
            anomalySelectedRecord = metersData[mId].find(r => r.date === date);
            if (anomalySelectedRecord) {
                resetAnomalySliders();
                resetBtn.disabled = false;
            }
        }
    });
    
    resetBtn.addEventListener('click', () => {
        resetAnomalySliders();
    });
    
    // Sliders event listeners to update value labels
    const sliders = [
        { id: 'leakage', suffix: '', mult: 1 },
        { id: 'mismatch', suffix: ' kW', mult: 1 },
        { id: 'voltage', suffix: 'V', mult: 1 },
        { id: 'power', suffix: ' kW', mult: 1 },
        { id: 'totalkwh', suffix: ' kWh', mult: 1 },
        { id: 'achours', suffix: 'h', mult: 1 },
        { id: 'hour', suffix: ':00', mult: 1 }
    ];
    
    sliders.forEach(s => {
        const slider = document.getElementById(`slider-${s.id}`);
        const display = document.getElementById(`val-${s.id}`);
        if (slider) {
            slider.addEventListener('input', (e) => {
                let val = parseFloat(e.target.value);
                if (!Number.isInteger(val)) {
                    val = parseFloat(val.toFixed(4));
                }
                display.textContent = `${val}${s.suffix}`;
                triggerAnomalyDebounce();
            });
        }
    });
    
    // Model select change event
    const modelSelect = document.getElementById('anomaly-model-select');
    if (modelSelect) {
        modelSelect.addEventListener('change', triggerAnomalyDebounce);
    }
    
    // Initial blank canvas gauge
    drawAnomalyGauge(0);
}

function resetAnomalySliders() {
    if (!anomalySelectedRecord) return;
    
    const slidersVal = {
        'leakage': anomalySelectedRecord.earth_leakage_ratio || 0.003,
        'mismatch': anomalySelectedRecord.power_mismatch || 0.0,
        'voltage': anomalySelectedRecord.current_voltage || 220,
        'power': anomalySelectedRecord.instant_power_kw || 1.5,
        'totalkwh': anomalySelectedRecord.total_kwh_since_installation || 8000,
        'achours': anomalySelectedRecord.ac_avg_hours_per_day || 4.0,
        'hour': anomalySelectedRecord.hour || 12
    };
    
    Object.keys(slidersVal).forEach(id => {
        const slider = document.getElementById(`slider-${id}`);
        const display = document.getElementById(`val-${id}`);
        if (slider) {
            slider.value = slidersVal[id];
            const suffix = id === 'leakage' ? '' : (id === 'mismatch' || id === 'power' ? ' kW' : (id === 'voltage' ? 'V' : (id === 'totalkwh' ? ' kWh' : (id === 'hour' ? ':00' : 'h'))));
            let val = parseFloat(slidersVal[id]);
            if (!Number.isInteger(val)) {
                val = parseFloat(val.toFixed(4));
            }
            display.textContent = `${val}${suffix}`;
        }
    });
    
    runAnomalyPrediction();
}

function triggerAnomalyDebounce() {
    clearTimeout(anomalyTimer);
    anomalyTimer = setTimeout(runAnomalyPrediction, 150);
}

function runAnomalyPrediction() {
    const meterSelect = document.getElementById('anomaly-meter-select');
    const dateSelect = document.getElementById('anomaly-date-select');
    if (!meterSelect.value || !dateSelect.value) return;
    
    const modelSelect = document.getElementById('anomaly-model-select');
    const modelType = modelSelect ? modelSelect.value : 'xgboost';
    
    // Extract year, month, day directly from the selected record date
    const recordYear = anomalySelectedRecord ? (anomalySelectedRecord.year || 2026) : 2026;
    const recordMonth = anomalySelectedRecord ? (anomalySelectedRecord.month || 6) : 6;
    const recordDay = anomalySelectedRecord ? (anomalySelectedRecord.day || 21) : 21;
    
    const bodyData = {
        meter_id: meterSelect.value,
        date: dateSelect.value,
        model_type: modelType,
        earth_leakage_ratio: parseFloat(document.getElementById('slider-leakage').value),
        power_mismatch: parseFloat(document.getElementById('slider-mismatch').value),
        current_voltage: parseFloat(document.getElementById('slider-voltage').value),
        instant_power_kw: parseFloat(document.getElementById('slider-power').value),
        total_kwh_since_installation: parseFloat(document.getElementById('slider-totalkwh').value),
        ac_avg_hours_per_day: parseFloat(document.getElementById('slider-achours').value),
        hour: parseInt(document.getElementById('slider-hour').value),
        year: recordYear,
        month: recordMonth,
        day: recordDay
    };
    
    fetch('/api/anomaly', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(bodyData)
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            updateAnomalyUI(data, bodyData.meter_id);
        }
    })
    .catch(err => console.error("Error predicting anomaly:", err));
}

function updateAnomalyUI(data, meterId) {
    const riskLabel = document.getElementById('anomaly-risk-label');
    const probaLabel = document.getElementById('anomaly-proba-label');
    const xgbDecision = document.getElementById('anomaly-xgb-decision');
    const terminalLogs = document.getElementById('terminal-logs');
    
    probaLabel.textContent = `Model Proba: ${data.probability.toFixed(1)}%`;
    
    // Draw canvas gauge
    drawAnomalyGauge(data.probability);
    
    // Class Decision label
    if (data.prediction === 1) {
        xgbDecision.textContent = currentLang === 'ar' 
            ? `تنبؤ بالتلاعب / عطل (${data.model_name})` 
            : `Tampering/Malfunction Suspect (${data.model_name})`;
        xgbDecision.style.color = '#ff3860';
    } else {
        xgbDecision.textContent = currentLang === 'ar' 
            ? `سليم وآمن (${data.model_name})` 
            : `Safe & Secure (${data.model_name})`;
        xgbDecision.style.color = '#00f2fe';
    }
    
    // Risk Level UI
    riskLabel.className = '';
    if (data.risk_level === 'Critical Anomaly') {
        riskLabel.textContent = currentLang === 'ar' ? 'تلاعب / عطل حرج' : 'Critical Anomaly';
        riskLabel.style.color = '#ff3860';
    } else if (data.risk_level === 'Elevated Risk') {
        riskLabel.textContent = currentLang === 'ar' ? 'خطر مرتفع' : 'Elevated Risk';
        riskLabel.style.color = '#ffb600';
    } else {
        riskLabel.textContent = currentLang === 'ar' ? 'سليم وآمن' : 'Normal';
        riskLabel.style.color = '#00f2fe';
    }
    
    // Terminal diagnostics logger (only if console card exists in DOM)
    if (terminalLogs) {
        terminalLogs.innerHTML = '';
        
        // Print timestamp
        const now = new Date();
        const timeStr = now.toTimeString().split(' ')[0];
        const logHeader = document.createElement('div');
        logHeader.className = 'terminal-line text-muted';
        logHeader.textContent = `[${timeStr}] Diagnostic scan initialized for ${meterId || 'Meter'}.`;
        terminalLogs.appendChild(logHeader);
        
        // Print classifier prediction
        const mlLog = document.createElement('div');
        mlLog.className = data.prediction === 1 ? 'terminal-line critical' : 'terminal-line info';
        mlLog.textContent = `[${data.model_name}] Probability of Anomaly: ${data.probability.toFixed(2)}%.`;
        terminalLogs.appendChild(mlLog);
        
        // Print heuristic diagnostic statements
        data.diagnostics.forEach(diag => {
            const line = document.createElement('div');
            if (diag.startsWith('CRITICAL:')) {
                line.className = 'terminal-line critical';
            } else if (diag.startsWith('WARNING:')) {
                line.className = 'terminal-line warning';
            } else {
                line.className = 'terminal-line info';
            }
            line.textContent = `[Hardware] ${diag}`;
            terminalLogs.appendChild(line);
        });
        
        // Scroll to bottom
        terminalLogs.scrollTop = terminalLogs.scrollHeight;
    }
}

function drawAnomalyGauge(probaVal) {
    const canvas = document.getElementById('anomaly-gauge-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    const cx = canvas.width / 2;
    const cy = canvas.height - 10;
    const r = 70;
    
    // Draw background track
    ctx.beginPath();
    ctx.arc(cx, cy, r, Math.PI, 0, false);
    ctx.lineWidth = 12;
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.05)';
    ctx.stroke();
    
    // Determine color based on probability
    let color = '#00f2fe'; // Cyan (Normal)
    if (probaVal > 50) {
        color = '#ff3860'; // Red (Anomaly)
    } else if (probaVal > 20) {
        color = '#ffb600'; // Yellow (Warning)
    }
    
    // Draw active level arc
    ctx.beginPath();
    ctx.arc(cx, cy, r, Math.PI, Math.PI + (Math.PI * (probaVal / 100)), false);
    ctx.lineWidth = 12;
    ctx.strokeStyle = color;
    ctx.stroke();
    
    // Draw needle
    const angle = Math.PI + (Math.PI * (probaVal / 100));
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(cx + (r - 15) * Math.cos(angle), cy + (r - 15) * Math.sin(angle));
    ctx.lineWidth = 4;
    ctx.strokeStyle = '#ffffff';
    ctx.lineCap = 'round';
    ctx.stroke();
    
    // Draw center pin
    ctx.beginPath();
    ctx.arc(cx, cy, 6, 0, 2 * Math.PI);
    ctx.fillStyle = '#ffffff';
    ctx.fill();
}
