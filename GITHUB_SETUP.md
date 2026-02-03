# إرشادات رفع المشروع إلى GitHub

## الخطوات:

### 1. إنشاء Repository على GitHub
1. اذهب إلى https://github.com/new
2. اختر اسم للمشروع (مثلاً: `pdf-section-remover`)
3. اختر Public أو Private
4. **لا** تضع علامة على "Initialize with README"
5. اضغط "Create repository"

### 2. ربط المشروع المحلي بـ GitHub

بعد إنشاء الـ repository، ستجد تعليمات. استخدم الأوامر التالية:

```bash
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

### 3. التحقق من الرفع

بعد الرفع، اذهب إلى صفحة الـ repository على GitHub وتأكد أن الملفات موجودة.

## ملاحظات:

- ملفات PDF كبيرة لم يتم رفعها (موجودة في .gitignore)
- ملفات حساسة مثل API keys محمية
- فقط ملفات الكود والوثائق تم رفعها
