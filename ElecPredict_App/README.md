# Electricity Depletion Forecaster Web Application / متنبئ رصيد عداد الكهرباء الذكي

This is a clean, packaged version of the **Electricity Depletion Forecaster** web application. It includes the interactive, glassmorphic simulator dashboard, the hybrid Model_Target_Days_Until_Balance_Zero ML / physical math forecasting engine, and a sample dataset.

هذه نسخة كاملة ونظيفة من تطبيق **متنبئ رصيد عداد الكهرباء الذكي**. يحتوي على لوحة تحكم تفاعلية متجاوبة، محرك التوقعات الهجين القائم على نموذج Model_Target_Days_Until_Balance_Zero (تعلم الآلة + الحسابات الفيزيائية)، وقاعدة بيانات تجريبية.

---

## Folder Structure / هيكل المجلد
- `app.py`: Flask Web Server Backend / خادم الويب
- `templates/index.html`: Dashboard Frontend HTML / واجهة المستخدم
- `static/css/style.css`: Custom Glassmorphic CSS / التصاميم الجمالية
- `static/js/main.js`: Interactive Client Logic & Simulation / برمجة التفاعلات والمحاكاة
- `xgboost_model_target_days_until_balance_zero_new.joblib`: Trained Model_Target_Days_Until_Balance_Zero Model / نموذج الذكاء الاصطناعي
- `xgboost_features.joblib`: Model feature names / ميزات النموذج
- `sample_meters.json`: Sample database records / قاعدة بيانات القراءات التجريبية
- `requirements.txt`: Python package dependencies / المكتبات المطلوبة

---

## How to Run / كيفية التشغيل

### 1. Install Dependencies / تثبيت المكتبات
Run this command in your terminal/command prompt to install the required libraries:
قم بتشغيل الأمر التالي في سطر الأوامر لتثبيت المكتبات البرمجية المطلوبة:
```bash
pip install -r requirements.txt
```

### 2. Start the Server / تشغيل الخادم
Run the Flask server:
شغّل خادم الويب:
```bash
python app.py
```

### 3. Open in Browser / الفتح في المتصفح
Open your web browser and go to:
افتح متصفح الويب واذهب للرابط التالي:
```
http://127.0.0.1:5000
```
