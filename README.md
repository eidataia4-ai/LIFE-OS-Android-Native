# LIFE OS — Android Native v3

مشروع تطبيق تنظيم الوقت والمهام لنظام Android، مبني باستخدام Kotlin وJetpack Compose.

## محتويات المصدر
ملف `LIFE-OS-Android-Native-v3-source.zip` يحتوي على ملفات المشروع الأصلية:
- شاشة التطبيق وإدارة المهام والمواعيد.
- حفظ البيانات محليًا.
- إعدادات الوقت 12 ساعة AM/PM و24 ساعة.
- التذكيرات المجدولة قبل الموعد بعشر دقائق.
- إعدادات Android وGradle.

## إنشاء APK
يبدأ GitHub Actions البناء تلقائيًا عند رفع تغييرات إلى `main`، ويمكن تشغيله يدويًا من تبويب Actions باختيار **Build LIFE OS APK** ثم **Run workflow**.

عند نجاح البناء، افتح تشغيل الـ workflow ونزّل Artifact باسم `LIFE-OS-Android15-debug-apk`.

> هذا Debug APK للتجربة والتثبيت اليدوي، وليس إصدارًا موقّعًا للنشر على Google Play. لم يُعتبر التطبيق مختبرًا على جهاز حقيقي قبل تجربة الـ APK.
