const TRANSLATIONS = {
    fa: {
        appTitle: "داشبورد پایش سرعت و پایداری شبکه (NetPulse)",
        appSubtitle: "رصد لحظه‌ای پینگ مودم، DNS، نوسان (Jitter) و سرعت دانلود/آپلود اینترنت",
        autoMonitor: "پایش خودکار",
        sec5: "هر ۵ ثانیه",
        sec10: "هر ۱۰ ثانیه",
        sec30: "هر ۳۰ ثانیه",
        sec60: "هر ۱ دقیقه",
        probeNow: "تست پینگ فوری",
        probing: "در حال پینگ...",
        runSpeedtest: "اجرای تست سرعت",
        speedtesting: "در حال تست سرعت (حدود ۱۵ ثانیه)...",
        exportCsv: "خروجی CSV",
        exportJson: "خروجی JSON",
        clearLogs: "پاک کردن تاریخچه",
        langBtn: "🌐 English",
        cardGateway: "مودم / روتر (Gateway)",
        cardCloudflare: "سرور کلودفلر (1.1.1.1)",
        cardGoogle: "سرور گوگل (8.8.8.8)",
        cardSpeed: "آخرین تست سرعت اینترنت",
        noSpeedData: "هنوز تست سرعتی ثبت نشده است",
        online: "متصل",
        offline: "قطع",
        latencyChartTitle: "نمودار زنده تاخیر اتصال (Ping Latency - ms)",
        speedChartTitle: "تاریخچه سرعت دانلود و آپلود (Mbps)",
        speedTableTitle: "گزارش تست‌های سرعت انجام‌شده",
        colTime: "زمان ثبت",
        colDownload: "دانلود (Download)",
        colUpload: "آپلود (Upload)",
        colPing: "پینگ (Ping)",
        colServer: "سرور تست",
        colIsp: "سرویس‌دهنده (ISP)",
        dsGateway: "مودم (Gateway)",
        dsCloudflare: "کلودفلر (1.1.1.1)",
        dsGoogle: "گوگل (8.8.8.8)",
        dsDownload: "دانلود (Mbps)",
        dsUpload: "آپلود (Mbps)",
        emptyTable: "هنوز رکوردی برای تست سرعت ثبت نشده است.",
        confirmClear: "آیا از پاک کردن تمام تاریخچه پینگ و تست سرعت مطمئن هستید؟",
        speedtestRunningBanner: "⏳ تست سرعت اینترنت در حال اجرا است؛ لطفاً تا پایان اندازه‌گیری دانلود و آپلود صبر کنید...",
        speedtestDoneBanner: "✅ تست سرعت با موفقیت انجام و در دیتابیس ثبت شد.",
        speedtestErrBanner: "❌ خطا در اجرای تست سرعت: "
    },
    en: {
        appTitle: "NetPulse Network Speed & Stability Dashboard",
        appSubtitle: "Real-time Gateway & DNS Latency, Jitter, Packet Loss, and Bandwidth Monitor",
        autoMonitor: "Auto Monitor",
        sec5: "Every 5s",
        sec10: "Every 10s",
        sec30: "Every 30s",
        sec60: "Every 1m",
        probeNow: "Probe Now",
        probing: "Probing...",
        runSpeedtest: "Run Speedtest",
        speedtesting: "Testing Speed (~15s)...",
        exportCsv: "Export CSV",
        exportJson: "Export JSON",
        clearLogs: "Clear History",
        langBtn: "🌐 فارسی",
        cardGateway: "Modem / Gateway",
        cardCloudflare: "Cloudflare DNS (1.1.1.1)",
        cardGoogle: "Google DNS (8.8.8.8)",
        cardSpeed: "Latest Internet Speedtest",
        noSpeedData: "No speedtest recorded yet",
        online: "Online",
        offline: "Offline",
        latencyChartTitle: "Live Connection Latency (Ping - ms)",
        speedChartTitle: "Download & Upload Speed History (Mbps)",
        speedTableTitle: "Recorded Speedtest History",
        colTime: "Timestamp",
        colDownload: "Download",
        colUpload: "Upload",
        colPing: "Ping",
        colServer: "Test Server",
        colIsp: "ISP",
        dsGateway: "Gateway",
        dsCloudflare: "Cloudflare (1.1.1.1)",
        dsGoogle: "Google (8.8.8.8)",
        dsDownload: "Download (Mbps)",
        dsUpload: "Upload (Mbps)",
        emptyTable: "No speedtest records yet.",
        confirmClear: "Are you sure you want to delete all ping and speedtest logs?",
        speedtestRunningBanner: "⏳ Internet speedtest is running; please wait ~15 seconds...",
        speedtestDoneBanner: "✅ Speedtest completed and saved to database.",
        speedtestErrBanner: "❌ Speedtest failed: "
    }
};

let currentLang = localStorage.getItem("netpulse_lang") || "fa";
let latencyChart = null;
let speedChart = null;
let lastOverviewData = null;

function t(key) {
    return (TRANSLATIONS[currentLang] && TRANSLATIONS[currentLang][key]) || key;
}

function applyLanguage() {
    document.documentElement.lang = currentLang;
    document.documentElement.dir = currentLang === "fa" ? "rtl" : "ltr";

    document.querySelectorAll("[data-i18n]").forEach(el => {
        const key = el.getAttribute("data-i18n");
        el.textContent = t(key);
    });

    document.getElementById("langBtn").textContent = t("langBtn");

    if (latencyChart) {
        latencyChart.data.datasets[0].label = t("dsGateway");
        latencyChart.data.datasets[1].label = t("dsCloudflare");
        latencyChart.data.datasets[2].label = t("dsGoogle");
        latencyChart.update("none");
    }

    if (speedChart) {
        speedChart.data.datasets[0].label = t("dsDownload");
        speedChart.data.datasets[1].label = t("dsUpload");
        speedChart.update("none");
    }

    if (lastOverviewData) {
        renderDashboard(lastOverviewData);
    }
}

function initCharts() {
    Chart.defaults.color = "#94a3b8";
    Chart.defaults.font.family = '"Vazirmatn", Tahoma, sans-serif';

    const latCtx = document.getElementById("latencyChart").getContext("2d");
    latencyChart = new Chart(latCtx, {
        type: "line",
        data: {
            labels: [],
            datasets: [
                {
                    label: t("dsGateway"),
                    data: [],
                    borderColor: "#22c55e",
                    backgroundColor: "rgba(34, 197, 94, 0.12)",
                    borderWidth: 2,
                    tension: 0.3,
                    pointRadius: 2
                },
                {
                    label: t("dsCloudflare"),
                    data: [],
                    borderColor: "#38bdf8",
                    backgroundColor: "rgba(56, 189, 248, 0.12)",
                    borderWidth: 2,
                    tension: 0.3,
                    pointRadius: 2
                },
                {
                    label: t("dsGoogle"),
                    data: [],
                    borderColor: "#f59e0b",
                    backgroundColor: "rgba(245, 158, 11, 0.12)",
                    borderWidth: 2,
                    tension: 0.3,
                    pointRadius: 2
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: "index", intersect: false },
            scales: {
                x: { grid: { color: "#1e293b" } },
                y: { beginAtZero: true, grid: { color: "#1e293b" } }
            }
        }
    });

    const spdCtx = document.getElementById("speedChart").getContext("2d");
    speedChart = new Chart(spdCtx, {
        type: "bar",
        data: {
            labels: [],
            datasets: [
                {
                    label: t("dsDownload"),
                    data: [],
                    backgroundColor: "#38bdf8",
                    borderRadius: 6
                },
                {
                    label: t("dsUpload"),
                    data: [],
                    backgroundColor: "#22c55e",
                    borderRadius: 6
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { grid: { color: "#1e293b" } },
                y: { beginAtZero: true, grid: { color: "#1e293b" } }
            }
        }
    });
}

function updateTargetCard(record, badgeId, mainId, subId, includeIp = false) {
    const badgeEl = document.getElementById(badgeId);
    const mainEl = document.getElementById(mainId);
    const subEl = document.getElementById(subId);

    if (!record) {
        badgeEl.textContent = "--";
        badgeEl.className = "badge";
        mainEl.textContent = "-- ms";
        return;
    }

    if (record.is_up) {
        badgeEl.textContent = t("online");
        badgeEl.className = "badge badge-up";
        mainEl.textContent = `${record.latency_ms} ms`;
    } else {
        badgeEl.textContent = t("offline");
        badgeEl.className = "badge badge-down";
        mainEl.textContent = "Timeout";
    }

    const jitter = record.jitter_ms !== null ? record.jitter_ms : "--";
    if (includeIp) {
        subEl.textContent = `IP: ${record.target_ip} | Jitter: ${jitter} ms | Loss: ${record.packet_loss}%`;
    } else {
        subEl.textContent = `Jitter: ${jitter} ms | Packet Loss: ${record.packet_loss}%`;
    }
}

function renderDashboard(data) {
    lastOverviewData = data;
    const latest = data.latest || {};

    updateTargetCard(latest.gateway, "gwBadge", "gwLatency", "gwSub", true);
    updateTargetCard(latest.cloudflare, "cfBadge", "cfLatency", "cfSub", false);
    updateTargetCard(latest.google, "ggBadge", "ggLatency", "ggSub", false);

    const hist = data.history || {};
    const refList = hist.cloudflare || hist.gateway || [];
    const labels = refList.map(r => r.timestamp.split(" ")[1]);

    latencyChart.data.labels = labels;
    latencyChart.data.datasets[0].data = (hist.gateway || []).map(r => r.latency_ms);
    latencyChart.data.datasets[1].data = (hist.cloudflare || []).map(r => r.latency_ms);
    latencyChart.data.datasets[2].data = (hist.google || []).map(r => r.latency_ms);
    latencyChart.update("none");

    const speeds = data.speed_tests || [];
    const tbody = document.getElementById("speedTableBody");
    tbody.innerHTML = "";

    if (speeds.length > 0) {
        const lastSpd = speeds[speeds.length - 1];
        document.getElementById("speedPingBadge").textContent = `${lastSpd.ping_ms} ms`;
        document.getElementById("speedMain").textContent = `↓ ${lastSpd.download_mbps} / ↑ ${lastSpd.upload_mbps} Mbps`;
        document.getElementById("speedSub").textContent = `${lastSpd.isp} • ${lastSpd.server_name}`;

        speedChart.data.labels = speeds.map(s => s.timestamp.split(" ")[1]);
        speedChart.data.datasets[0].data = speeds.map(s => s.download_mbps);
        speedChart.data.datasets[1].data = speeds.map(s => s.upload_mbps);
        speedChart.update("none");

        [...speeds].reverse().forEach(s => {
            const tr = document.createElement("tr");
            tr.innerHTML = `
                <td>${s.timestamp}</td>
                <td style="color:#38bdf8;font-weight:bold;">↓ ${s.download_mbps} Mbps</td>
                <td style="color:#22c55e;font-weight:bold;">↑ ${s.upload_mbps} Mbps</td>
                <td>${s.ping_ms} ms</td>
                <td>${s.server_name}</td>
                <td>${s.isp}</td>
            `;
            tbody.appendChild(tr);
        });
    } else {
        document.getElementById("speedPingBadge").textContent = "-- ms";
        document.getElementById("speedMain").textContent = "-- / -- Mbps";
        document.getElementById("speedSub").textContent = t("noSpeedData");
        speedChart.data.labels = [];
        speedChart.data.datasets[0].data = [];
        speedChart.data.datasets[1].data = [];
        speedChart.update("none");

        tbody.innerHTML = `<tr><td colspan="6" style="text-align:center;color:#64748b;">${t("emptyTable")}</td></tr>`;
    }
}

async function fetchOverview() {
    try {
        const res = await fetch("/api/overview");
        if (!res.ok) return;
        const data = await res.json();
        renderDashboard(data);
    } catch (err) {
        console.error(err);
    }
}

function showBanner(msg, autoHideMs = 0) {
    const banner = document.getElementById("statusBanner");
    banner.textContent = msg;
    banner.style.display = "block";
    if (autoHideMs > 0) {
        setTimeout(() => {
            banner.style.display = "none";
        }, autoHideMs);
    }
}

document.addEventListener("DOMContentLoaded", () => {
    initCharts();
    applyLanguage();
    fetchOverview();
    setInterval(fetchOverview, 5000);

    document.getElementById("langBtn").addEventListener("click", () => {
        currentLang = currentLang === "fa" ? "en" : "fa";
        localStorage.setItem("netpulse_lang", currentLang);
        applyLanguage();
    });

    document.getElementById("probeBtn").addEventListener("click", async (e) => {
        const btn = e.currentTarget;
        btn.disabled = true;
        btn.textContent = t("probing");
        try {
            await fetch("/api/probe-now", { method: "POST" });
            await fetchOverview();
        } finally {
            btn.disabled = false;
            btn.textContent = t("probeNow");
        }
    });

    document.getElementById("speedtestBtn").addEventListener("click", async (e) => {
        const btn = e.currentTarget;
        btn.disabled = true;
        btn.textContent = t("speedtesting");
        showBanner(t("speedtestRunningBanner"));
        try {
            const res = await fetch("/api/speedtest", { method: "POST" });
            if (!res.ok) {
                const errData = await res.json();
                throw new Error(errData.detail || "Request failed");
            }
            await fetchOverview();
            showBanner(t("speedtestDoneBanner"), 5000);
        } catch (err) {
            showBanner(t("speedtestErrBanner") + err.message, 6000);
        } finally {
            btn.disabled = false;
            btn.textContent = t("runSpeedtest");
        }
    });

    const syncSettings = async () => {
        const auto_enabled = document.getElementById("autoToggle").checked;
        const interval_seconds = parseInt(document.getElementById("intervalSelect").value, 10);
        await fetch("/api/settings", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ auto_enabled, interval_seconds })
        });
    };

    document.getElementById("autoToggle").addEventListener("change", syncSettings);
    document.getElementById("intervalSelect").addEventListener("change", syncSettings);

    document.getElementById("clearBtn").addEventListener("click", async () => {
        if (!confirm(t("confirmClear"))) return;
        await fetch("/api/logs", { method: "DELETE" });
        await fetchOverview();
    });
});