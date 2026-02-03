# 🚀 رفع سريع إلى GitHub

## ✅ تم إنشاء Git Repository بنجاح!

الموقع: `C:\Users\alaqe\AppData\Local\Temp\PDFEditor_Git`

## 📋 خطوات سريعة:

### الطريقة 1: استخدام السكريبت (الأسهل)

1. **أنشئ Repository على GitHub:**
   - اذهب إلى: https://github.com/new
   - اسم المشروع: `pdf-section-remover` (أو أي اسم تريده)
   - اختر Public أو Private
   - **لا** تضع علامة على "Initialize with README"
   - اضغط "Create repository"

2. **شغّل السكريبت:**
   ```powershell
   cd c:\Users\alaqe\OneDrive\Desktop\PDFEditor
   .\push_to_github.ps1 -GitHubUsername "YOUR_USERNAME" -RepoName "pdf-section-remover"
   ```

### الطريقة 2: يدوياً

```powershell
cd $env:TEMP\PDFEditor_Git

# استبدل YOUR_USERNAME و YOUR_REPO_NAME
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```

## 🔐 إذا طُلب منك Authentication:

استخدم **Personal Access Token** بدلاً من كلمة المرور:
1. اذهب إلى: https://github.com/settings/tokens
2. اضغط "Generate new token (classic)"
3. اختر scope: `repo`
4. انسخ الـ token واستخدمه ككلمة مرور

## ✅ بعد الرفع الناجح:

ستجد المشروع على: `https://github.com/YOUR_USERNAME/YOUR_REPO_NAME`

---

**ملاحظة:** إذا أردت نسخ `.git` إلى المشروع الأصلي، السكريبت سيسألك تلقائياً.
