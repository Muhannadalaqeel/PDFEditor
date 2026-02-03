# شرح كيفية عمل تطبيق PDF Section Remover

## نظرة عامة
التطبيق يسمح لك برفع ملف PDF، اكتشاف جميع الأقسام/النقاط تلقائياً، اختيار الأقسام المراد حذفها، ثم توليد PDF جديد بدون الأقسام المحددة.

---

## الخطوات التفصيلية

### 1. رفع الملف (File Upload)
```python
uploaded_file = st.file_uploader("📤 Choose a PDF file", type="pdf")
```
- المستخدم يرفع ملف PDF
- الملف يُقرأ كـ bytes ويُخزن في الذاكرة
- يتم عرض معاينة للملف الأصلي فوراً

---

### 2. استخراج الأقسام (Section Extraction)
الدالة: `extract_sections(pdf_bytes)`

**كيف تعمل:**
1. **فتح PDF باستخدام PyMuPDF (fitz)**
   ```python
   doc = fitz.open(stream=BytesIO(pdf_bytes), filetype="pdf")
   ```

2. **استخراج كل النصوص مع مواقعها**
   - يمر على كل صفحة
   - يستخرج كل كتلة نصية (text block)
   - يحصل على موقع كل سطر (bbox = bounding box)

3. **اكتشاف الأقسام باستخدام 3 أنماط:**

   **النمط 1: التنسيق ثنائي اللغة**
   ```python
   if '/' in line_text and len(line_text.split('/')) == 2:
       # مثال: "Item / البند"
   ```

   **النمط 2: الكلمات المفتاحية**
   ```python
   section_keywords = ['item', 'observations', 'structural integrity', ...]
   if any(keyword in line_lower for keyword in section_keywords):
       # يتحقق أن النص قصير (أقل من 120 حرف)
   ```

   **النمط 3: البداية بكلمات محددة**
   ```python
   if line_text.startswith(('Item', 'Observations', 'Structural', ...)):
   ```

4. **ترتيب الأقسام**
   - ترتيب حسب الصفحة ثم الموقع العمودي (من الأعلى للأسفل)

**النتيجة:** قائمة بجميع الأقسام المكتشفة مع:
- النص الكامل
- رقم الصفحة
- الموقع (bbox)
- الموقع العمودي (y_position)

---

### 3. عرض الأقسام للمستخدم
```python
for i, section in enumerate(sections):
    if st.checkbox(f"{i+1}. {section_text}", key=f"section_{i}"):
        selected_to_remove.append(i)
```
- يعرض كل قسم مع checkbox
- المستخدم يختار الأقسام المراد حذفها
- يتم حفظ الفهرس (index) للأقسام المختارة

---

### 4. حذف الأقسام (Section Removal)
الدالة: `remove_sections_from_pdf(pdf_bytes, sections, indices_to_remove)`

**كيف تعمل:**

1. **فتح PDF الأصلي**
   ```python
   doc = fitz.open(stream=BytesIO(pdf_bytes), filetype="pdf")
   ```

2. **الحصول على الأقسام المحددة للحذف**
   ```python
   sections_to_remove = [sections[i] for i in indices_to_remove]
   ```

3. **لكل صفحة:**
   - استخراج كل النصوص مع مواقعها
   - البحث عن السطور التي تطابق الأقسام المحددة

4. **مطابقة دقيقة (Strict Matching):**
   
   **الطريقة 1: مطابقة الموقع (الأكثر دقة)**
   ```python
   if abs(line_bbox[1] - section_bbox[1]) < 3:
       # إذا كان الفرق في الموقع العمودي أقل من 3 pixels
       # يعني نفس السطر - احذفه
   ```
   
   **الطريقة 2: مطابقة النص بالضبط**
   ```python
   if line_text_normalized == section_text_normalized:
       # إذا النص مطابق تماماً
   ```
   
   **الطريقة 3: مطابقة النص بعد إزالة المسافات**
   ```python
   line_clean = ''.join(c for c in line_text_normalized if c.isalnum())
   section_clean = ''.join(c for c in section_text_normalized if c.isalnum())
   if line_clean == section_clean:
       # مطابقة بعد تنظيف النص
   ```

5. **تطبيق الحذف (Redaction)**
   ```python
   page.add_redact_annot(rect, fill=(1, 1, 1))  # أبيض
   page.apply_redactions()
   ```
   - يرسم مستطيل أبيض مكان النص المحذوف
   - يطبق الحذف على الصفحة

6. **حفظ PDF الجديد**
   ```python
   doc.save(output_bytes)
   ```

---

## المميزات الرئيسية

### ✅ الدقة في الحذف
- يعتمد على الموقع (bbox) بدقة
- tolerance صغير جداً (3 pixels فقط)
- لا يحذف إلا السطر المحدد بالضبط

### ✅ الحفاظ على التنسيق
- لا يعيد ترتيب المحتوى
- يحافظ على التنسيق الأصلي
- فقط يحذف الأقسام المحددة

### ✅ سهولة الاستخدام
- اكتشاف تلقائي للأقسام
- واجهة بسيطة مع checkboxes
- معاينة قبل وبعد التعديل

---

## مثال عملي

**الملف الأصلي يحتوي على:**
1. Item / البند
2. Observations / الملاحظات
3. Structural Integrity / سلامة الهيكل المعدني
4. Poles & Bolts / ثبات الأعمدة والبراغي

**المستخدم يختار:**
- Item
- Observations

**النتيجة:**
- PDF جديد بدون "Item" و "Observations"
- باقي الأقسام موجودة كما هي

---

## التقنيات المستخدمة

1. **Streamlit**: واجهة المستخدم
2. **PyMuPDF (fitz)**: معالجة PDF
3. **pdfplumber**: استخراج النصوص (احتياطي)
4. **BytesIO**: التعامل مع الملفات في الذاكرة

---

## ملاحظات مهمة

⚠️ **المسافات الفارغة:**
- بعد الحذف قد تبقى مسافات فارغة
- هذا طبيعي لأن PDFs تستخدم مواقع ثابتة
- لإزالة المسافات نحتاج إعادة إنشاء PDF من الصفر (معقد)

✅ **الدقة:**
- التطبيق دقيق جداً في الحذف
- يعتمد على الموقع أكثر من النص
- يقلل الأخطاء في الحذف
