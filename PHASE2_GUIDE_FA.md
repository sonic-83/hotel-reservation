# راهنمای فاز دوم Stayora

## نصب وابستگی‌ها

```bash
python -m pip install -r requirements.txt
```

## اعمال تغییرات دیتابیس

```bash
python manage.py migrate
```

## افزودن داده‌های آزمایشی

```bash
python manage.py seed_demo_hotels
```

این دستور شش هتل نمونه و برای هر هتل دو نوع اتاق ایجاد یا به‌روزرسانی می‌کند. اجرای دوباره آن رکورد تکراری نمی‌سازد. برای حذف داده‌های نمونه:

```bash
python manage.py seed_demo_hotels --clear
```

## اجرای پروژه

```bash
python manage.py runserver
```

## تصاویر

- تصویر Hero: `static/images/hero/main-hero.png`
- تصویر شاخص هر هتل: از صفحه جزئیات هتل و گزینه Edit property بارگذاری شود.
- تصاویر گالری: در همان بخش مدیریت ملک، گزینه Upload gallery image.
- فایل‌های آپلودشده در `media/` ذخیره می‌شوند و این پوشه در Git نادیده گرفته شده است.

## مسیرهای اصلی

- فهرست هتل‌ها: `/hotels/`
- جزئیات هتل: `/hotels/<hotel-id>/`
- جست‌وجوی اتاق: `/rooms/search/`
- رزروهای من: `/bookings/my/`
- پروفایل: `/accounts/profile/`
- املاک تحت مدیریت: `/hotels/my-hotels/`

## نکته درباره تست

تست‌های موجود در `bookings/tests.py` محاسبه ظرفیت شبانه را پوشش می‌دهند. پس از نصب Django، با دستور `python manage.py test` همه تست‌ها را اجرا کنید.
