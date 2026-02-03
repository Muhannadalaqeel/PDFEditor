# تعليمات رفع المشروع إلى GitHub

## المشكلة الحالية
يوجد مجلد `.git` محمي من OneDrive. يجب تنفيذ الأوامر يدوياً.

## الحل - خطوات يدوية:

### 1. افتح Terminal/PowerShell في مجلد المشروع

### 2. احذف مجلد .git يدوياً (إذا كان موجوداً)
```powershell
# أغلق أي برامج تستخدم git (مثل VS Code, Cursor)
# ثم احذف المجلد:
Remove-Item -Recurse -Force .git -ErrorAction SilentlyContinue
```

### 3. تهيئة Git
```bash
git init
git config user.name "Your Name"
git config user.email "your.email@example.com"
```

### 4. إضافة الملفات
```bash
git add .gitignore app.py requirements.txt README.md EXPLANATION.md run.bat GITHUB_SETUP.md
```

### 5. عمل Commit
```bash
git commit -m "Initial commit: PDF Section Remover with Streamlit"
```

### 6. إنشاء Repository على GitHub
1. اذهب إلى: https://github.com/new
2. اختر اسم للمشروع (مثلاً: `pdf-section-remover`)
3. اختر Public أو Private
4. **لا** تضع علامة على "Initialize with README"
5. اضغط "Create repository"

### 7. ربط المشروع بـ GitHub
```bash
# استبدل YOUR_USERNAME و YOUR_REPO_NAME بالقيم الصحيحة
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```

**أو إذا كنت تستخدم SSH:**
```bash
git remote add origin git@github.com:YOUR_USERNAME/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```

## ملاحظات مهمة:

✅ **ما سيتم رفعه:**
- `app.py` - الكود الرئيسي
- `requirements.txt` - المكتبات المطلوبة
- `README.md` - الوثائق
- `EXPLANATION.md` - الشرح التفصيلي
- `run.bat` - ملف التشغيل
- `.gitignore` - قائمة الملفات المستثناة

❌ **ما لن يتم رفعه (موجود في .gitignore):**
- ملفات PDF (كبيرة جداً)
- ملفات Python المؤقتة (`__pycache__`)
- ملفات البيئة (`.env`)
- ملفات IDE (`.vscode`, `.idea`)
- ملفات JSON التي قد تحتوي على بيانات حساسة

## إذا واجهت مشاكل:

1. **مشكلة الصلاحيات:** أغلق Cursor/VS Code وافتح PowerShell كـ Administrator
2. **مشكلة OneDrive:** انقل المشروع خارج OneDrive مؤقتاً
3. **مشكلة Authentication:** استخدم Personal Access Token بدلاً من كلمة المرور
