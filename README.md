<div dir="rtl">

# داشبورد پایش سرعت و پایداری شبکه (NetPulse Dashboard)

یک داشبورد تحت وب سبک سریع و دوزبانه ساخته شده با **Python** **FastAPI** و **Chart.js** برای پایش ۲۴ ساعته پایداری اتصال شبکه (Ping Jitter و Packet Loss به مودم و سرورهای DNS) و اندازهگیری سرعت دانلود و آپلود اینترنت با ذخیرهسازی تاریخچه در دیتابیس محلی SQLite.

### امکانات کلیدی
- **پایش خودکار و لحظهای پایداری شبکه:** بررسی دورهای تاخیر (Latency) نوسان (Jitter) و تلفات بسته (Packet Loss) برای مودم/روتر (Gateway) کلودفلر (`1.1.1.1`) و گوگل (`8.8.8.8`).
- **تست سرعت اینترنت (Speedtest):** اندازهگیری واقعی سرعت دانلود آپلود پینگ سرور تست و نمایش سرویسدهنده (ISP) همراه با ثبت تاریخچه.
- **نمودارهای تعاملی زنده:** نمایش روند تغییرات پینگ و تاریخچه سرعت دانلود/آپلود با کتابخانه `Chart.js`.
- **رابط کاربری دوزبانه (فارسی و انگلیسی):** تغییر آنی زبان و جهت چیدمان (`RTL / LTR`) همراه با فونت **وزیرمتن (Vazirmatn)** و تم تیره.
- **خروجی گزارشها:** دریافت خروجی کامل از لاگهای پینگ و تست سرعت در قالبهای **CSV** و **JSON**.

### نصب و راهاندازی
1. کلون کردن مخزن و نصب پیشنیازها:
```powershell
git clone [https://github.com/5adra/netpulse-dashboard.git](https://github.com/5adra/netpulse-dashboard.git)
cd netpulse-dashboard
pip install -r requirements.txt
```
2. اجرای سرور:
```powershell
python main.py
```
3. باز کردن آدرس `http://127.0.0.1:8000` در مرورگر.

</div>

---

# NetPulse Network Speed & Stability Dashboard

A lightweight, self-hosted, bilingual web dashboard built with **Python**, **FastAPI**, and **Chart.js** for continuous monitoring of LAN/WAN connection stability (Ping Latency, Jitter, and Packet Loss to the default gateway and DNS servers) alongside internet speed testing and local SQLite history logging.

## Key Features
- **Automated Latency, Jitter & Packet Loss Monitoring:** Periodically probes the default gateway, Cloudflare DNS (`1.1.1.1`), and Google DNS (`8.8.8.8`).
- **Integrated Internet Speedtest:** Measures download/upload bandwidth (Mbps), ping latency, test server, and ISP details with SQLite persistence.
- **Live Interactive Charts:** Real-time line and bar charts powered by `Chart.js`.
- **Bilingual Interface (Persian & English):** Instant runtime switching between Persian (`RTL`) and English (`LTR`) with bundled **Vazirmatn** typography.
- **Data Export:** One-click export of recorded logs to **CSV** and **JSON**.

## Installation & Usage
1. Clone the repository and install dependencies:
```powershell
git clone [https://github.com/5adra/netpulse-dashboard.git](https://github.com/5adra/netpulse-dashboard.git)
cd netpulse-dashboard
pip install -r requirements.txt
```
2. Start the server:
```powershell
python main.py
```
3. Open `http://127.0.0.1:8000` in your browser.
