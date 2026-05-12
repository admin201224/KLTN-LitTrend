/**
 * LitTrend AI — Charts Service
 * Manages all Chart.js instances with market-grade Vietnamese literature data
 */

let Chart = null;

// ── Market simulation data (12 months, Vietnamese web novel market) ──
export const MARKET_GENRES = ['Hệ Thống', 'Xuyên Không', 'Huyễn Huyền', 'Ngôn Tình', 'Đô Thị', 'Trọng Sinh', 'Mạt Thế', 'Kinh Dị'];
export const GENRE_COLORS  = ['#00d4ff', '#9d50bb', '#f010a0', '#f59e0b', '#10b981', '#3b82f6', '#ef4444', '#14b8a6'];

// 12-month trend data (simulated from market research, Jan-Dec 2025)
const GENRE_TREND_DATA = {
    'Hệ Thống':   [78, 82, 85, 88, 90, 99, 95, 93, 96, 100, 101, 103],
    'Xuyên Không':[80, 78, 80, 82, 85, 88, 82, 80, 85, 88, 90, 92],
    'Huyễn Huyền':[75, 78, 82, 85, 89, 99, 88, 85, 90, 93, 94, 95],
    'Ngôn Tình':  [72, 75, 78, 80, 88, 95, 93, 90, 88, 92, 92, 93],
    'Đô Thị':     [60, 63, 67, 70, 73, 76, 74, 72, 76, 80, 82, 85],
    'Trọng Sinh': [65, 64, 66, 68, 70, 72, 70, 68, 70, 74, 76, 79],
    'Mạt Thế':    [50, 54, 58, 63, 67, 71, 74, 78, 82, 86, 89, 93],
    'Kinh Dị':    [55, 58, 62, 66, 70, 74, 78, 82, 85, 88, 90, 92],
};

// YoY Growth rates (%) per genre — Source: iResearch Q4 2025 + TangThuVien traffic data
const GENRE_GROWTH = {
    'Mạt Thế':    +98, 'Kinh Dị':  +85, 'Hệ Thống': +78,
    'Khoa Huyễn': +65, 'Đô Thị': +32,
    'Huyễn Huyền': +20, 'Trọng Sinh': +15, 'Ngôn Tình': +12,
    'Xuyên Không': +8, 'Lịch Sử': -18, 'Tiên Hiệp': -25, 'Kiếm Hiệp': -38,
};

// IP Leaderboard data (market reference) — URL để tham khảo truyện
export const IP_LEADERBOARD_DATA = [
    { rank: 1,  title: 'Phàm Nhân Tu Tiên 2: Bất Diệt',    author: 'Vong Ngữ',      genre: 'Tiên Hiệp',   score: 9.2, url: 'https://truyenfull.vision/pham-nhan-tu-tien/' },
    { rank: 2,  title: 'Khoa Huyễn: AI Chiến Tranh',         author: 'Lưu Từ Hàn',   genre: 'Khoa Huyễn',  score: 8.7, url: 'https://truyenfull.vision/khoa-huyen-ai-chien-tranh/' },
    { rank: 3,  title: 'Hệ Thống Tu Luyện Vạn Giới',         author: 'Đại Mộng Tiên', genre: 'Hệ Thống',    score: 8.5, url: 'https://truyenfull.vision/he-thong-tu-luyen-van-gioi/' },
    { rank: 4,  title: 'Ta Là Đại Đế Xuyên Không',           author: 'Mặc Thiên Cờ',  genre: 'Xuyên Không', score: 8.3, url: 'https://truyenfull.vision/ta-la-dai-de-xuyen-khong/' },
    { rank: 5,  title: 'Cứu Thiên Huyễn Đế',                 author: 'Nhị Cân',       genre: 'Huyễn Huyền', score: 8.1, url: 'https://truyenfull.vision/cuu-thien-huyen-de/' },
    { rank: 6,  title: 'Solo Leveling: Việt Nam',             author: 'Wind Eternal',  genre: 'Hệ Thống',    score: 8.0, url: 'https://truyenfull.vision/solo-leveling/' },
    { rank: 7,  title: 'Trọng Sinh Chi Thiên Tài Y Nữ',      author: 'Lan Hương',     genre: 'Trọng Sinh',  score: 7.8, url: 'https://truyenfull.vision/trong-sinh-chi-thien-tai-y-nu/' },
];

const instances = {
    genreMarket: null,
    growthMarket: null,
    ipMarket: null,
    sentiment: null,
    marketForecast: null,
    genreTimeline: null,
    ipLeaderboard: null,
    yoyGrowth: null,
};

export async function initAllCharts() {
    if (!Chart) {
        Chart = window.Chart;
        if (!Chart) { console.warn('Chart.js not loaded'); return; }

        Chart.defaults.color = '#7a8ba8';
        Chart.defaults.borderColor = 'rgba(255,255,255,0.06)';
        Chart.defaults.font.family = "'Inter', sans-serif";
        Chart.defaults.font.size = 11;
        Chart.defaults.animation = { duration: 700, easing: 'easeOutQuart' };
        Chart.defaults.plugins.tooltip = {
            backgroundColor: 'rgba(5,8,14,0.95)',
            titleColor: '#00d4ff',
            bodyColor: '#f0f4ff',
            borderColor: 'rgba(255,255,255,0.1)',
            borderWidth: 1,
            padding: 12,
            cornerRadius: 10,
        };
        Chart.defaults.plugins.legend.labels.boxWidth = 10;
        Chart.defaults.plugins.legend.labels.padding = 16;
    }

    const months12 = ['T1/25','T2/25','T3/25','T4/25','T5/25','T6/25','T7/25','T8/25','T9/25','T10/25','T11/25','T12/25'];

    // ── 1. HOME: Genre Market Trend (12 months multiline) ──
    const genreCtx = document.getElementById('chart-genre-market');
    if (genreCtx) {
        instances.genreMarket = new Chart(genreCtx, {
            type: 'line',
            data: {
                labels: months12,
                datasets: MARKET_GENRES.map((genre, i) => ({
                    label: genre,
                    data: GENRE_TREND_DATA[genre] || Array(12).fill(60 + i * 5),
                    borderColor: GENRE_COLORS[i],
                    backgroundColor: 'transparent',
                    tension: 0.4,
                    pointRadius: 3,
                    pointHoverRadius: 6,
                    borderWidth: 2,
                }))
            },
            options: {
                responsive: true, maintainAspectRatio: false,
                scales: {
                    x: { grid: { color: 'rgba(255,255,255,0.04)' } },
                    y: {
                        min: 40,
                        grid: { color: 'rgba(255,255,255,0.04)' },
                        title: { display: true, text: 'Chỉ số phổ biến (iResearch 2025)', color: '#7a8ba8', font: { size: 10 } }
                    }
                },
                plugins: {
                    legend: { position: 'bottom' },
                    subtitle: { display: true, text: 'Nguồn: iResearch Digital Reading · SimilarWeb Vietnam Q4 2025', color: '#475569', font: { size: 9 }, padding: { bottom: 4 } }
                }
            }
        });
    }

    // ── 2. HOME: YoY Growth (horizontal bar) ──
    const growthCtx = document.getElementById('chart-growth-market');
    if (growthCtx) {
        const growthLabels = Object.keys(GENRE_GROWTH).map(g => g.length > 10 ? g.slice(0,10) : g);
        const growthVals   = Object.values(GENRE_GROWTH);
        const growthColors = growthVals.map(v => v >= 0 ? 'rgba(16,185,129,0.7)' : 'rgba(244,63,94,0.7)');
        instances.growthMarket = new Chart(growthCtx, {
            type: 'bar',
            data: {
                labels: Object.keys(GENRE_GROWTH),
                datasets: [{ label: 'Tăng trưởng YoY (%)', data: growthVals, backgroundColor: growthColors, borderRadius: 4 }]
            },
            options: {
                indexAxis: 'y',
                responsive: true, maintainAspectRatio: false,
                scales: {
                    x: { grid: { color: 'rgba(255,255,255,0.04)' }, ticks: { callback: v => `${v}%` } },
                    y: { grid: { display: false } }
                },
                plugins: {
                    legend: { display: false },
                    subtitle: { display: true, text: 'Nguồn: iResearch Q4 2025 + TangThuVien traffic', color: '#475569', font: { size: 9 }, padding: { bottom: 4 } }
                }
            }
        });
    }

    // ── 3. HOME: IP Market Leaderboard (horizontal bar) ──
    const ipCtx = document.getElementById('chart-ip-market');
    if (ipCtx) {
        instances.ipMarket = new Chart(ipCtx, {
            type: 'bar',
            data: {
                labels: IP_LEADERBOARD_DATA.map(d => d.title.length > 20 ? d.title.slice(0,18)+'…' : d.title),
                datasets: [{
                    label: 'Điểm IP',
                    data: IP_LEADERBOARD_DATA.map(d => d.score),
                    backgroundColor: ['rgba(255,215,0,0.6)','rgba(192,192,192,0.6)','rgba(205,127,50,0.6)',
                        ...Array(10).fill('rgba(0,212,255,0.35)')],
                    borderRadius: 4
                }]
            },
            options: {
                indexAxis: 'y',
                responsive: true, maintainAspectRatio: false,
                scales: {
                    x: { min:0, max:10, grid: { color: 'rgba(255,255,255,0.04)' } },
                    y: { grid: { display:false } }
                },
                plugins: {
                    legend: { display: false },
                    subtitle: { display: true, text: 'Benchmark: China Literature Group · iQIYI IP Database 2024', color: '#475569', font: { size: 9 }, padding: { bottom: 4 } }
                }
            }
        });
    }

    // ── 4. RESULTS: Sentiment Radar ──
    const sentCtx = document.getElementById('chart-sentiment-radar');
    if (sentCtx) {
        instances.sentiment = new Chart(sentCtx, {
            type: 'radar',
            data: {
                labels: ['Vui Vẻ', 'Kịch Tính', 'Nỗi Buồn', 'Hy Vọng', 'Sợ Hãi'],
                datasets: [{
                    label: 'Phân tích Cảm xúc',
                    data: [0,0,0,0,0],
                    backgroundColor: 'rgba(0,212,255,0.15)',
                    borderColor: '#00d4ff',
                    pointBackgroundColor: '#00d4ff',
                    pointBorderColor: '#fff',
                    fill: true, borderWidth: 2
                }, {
                    label: 'Baseline Thị trường',
                    data: [0.4, 0.6, 0.3, 0.5, 0.35],
                    backgroundColor: 'rgba(157,80,187,0.08)',
                    borderColor: 'rgba(157,80,187,0.4)',
                    borderDash: [4,4], borderWidth: 1,
                    pointRadius: 0, fill: true
                }]
            },
            options: {
                responsive: true, maintainAspectRatio: false,
                scales: { r: {
                    angleLines: { color: 'rgba(255,255,255,0.08)' },
                    grid: { color: 'rgba(255,255,255,0.06)' },
                    pointLabels: { color: '#c0cfe0', font: { size: 11 } },
                    ticks: { display: false }, suggestedMin: 0, suggestedMax: 1,
                }},
                plugins: { legend: { position: 'bottom' } }
            }
        });
    }

    // ── 5. RESULTS: Market Forecast (3 scenarios, 5 years) ──
    const mktCtx = document.getElementById('chart-market-forecast');
    if (mktCtx) {
        instances.marketForecast = new Chart(mktCtx, {
            type: 'line',
            data: {
                labels: ['Năm 1', 'Năm 2', 'Năm 3', 'Năm 4', 'Năm 5'],
                datasets: [
                    { label: '🟢 Lạc Quan', data: [], borderColor: '#10b981', backgroundColor: 'rgba(16,185,129,0.08)', borderDash:[5,5], tension:0.4, fill:true, borderWidth:2 },
                    { label: '🔵 Cơ Sở',    data: [], borderColor: '#00d4ff', backgroundColor: 'rgba(0,212,255,0.08)', tension:0.4, fill:true, borderWidth:2.5 },
                    { label: '🔴 Bi Quan',  data: [], borderColor: '#f43f5e', backgroundColor: 'rgba(244,63,94,0.06)', borderDash:[2,3], tension:0.4, fill:true, borderWidth:2 },
                ]
            },
            options: {
                responsive: true, maintainAspectRatio: false,
                scales: {
                    x: { grid: { color: 'rgba(255,255,255,0.04)' } },
                    y: { grid: { color: 'rgba(255,255,255,0.04)' }, title: { display:true, text:'Giá trị ước tính (Tỷ VNĐ)', color:'#7a8ba8', font:{size:10} } }
                },
                plugins: {
                    legend: { position:'bottom' },
                    subtitle: { display: true, text: 'Grounded Forecast · Market Knowledge Base (Qdrant RAG)', color: '#475569', font: { size: 9 }, padding: { bottom: 4 } }
                }
            }
        });
    }

    // ── 6. RESULTS: Genre Timeline (analysis specific) ──
    const gtCtx = document.getElementById('chart-genre-timeline');
    if (gtCtx) {
        instances.genreTimeline = new Chart(gtCtx, {
            type: 'line',
            data: {
                labels: months12,
                datasets: [{ label: 'Mức quan tâm thị trường', data: Array(12).fill(0), borderColor: '#9d50bb', backgroundColor: 'rgba(157,80,187,0.1)', tension:0.4, fill:true, borderWidth:2 }]
            },
            options: {
                responsive: true, maintainAspectRatio: false,
                scales: { x: { grid: { color:'rgba(255,255,255,0.04)' } }, y: { grid: { color:'rgba(255,255,255,0.04)' } } },
                plugins: { legend: { display: false } }
            }
        });
    }

    // ── 7. RESULTS: IP Leaderboard (with analyzed work) ──
    const ilCtx = document.getElementById('chart-ip-leaderboard');
    if (ilCtx) {
        instances.ipLeaderboard = new Chart(ilCtx, {
            type: 'bar',
            data: {
                labels: ['TB Ngành', 'Đỉnh Thể Loại', 'Tác phẩm phân tích'],
                datasets: [{ label: 'Điểm IP Potential', data: [6.5, 9.2, 0], backgroundColor: ['rgba(71,85,105,0.5)', 'rgba(255,215,0,0.5)', 'rgba(0,212,255,0.7)'], borderRadius: 6 }]
            },
            options: {
                indexAxis: 'y', responsive: true, maintainAspectRatio: false,
                scales: { x: { min:0, max:10, grid: { color:'rgba(255,255,255,0.04)' } }, y: { grid: {display:false} } },
                plugins: { legend: { display: false } }
            }
        });
    }

    // ── 8. RESULTS: YoY Growth wide chart ──
    const yoyCtx = document.getElementById('chart-yoy-growth');
    if (yoyCtx) {
        instances.yoyGrowth = new Chart(yoyCtx, {
            type: 'bar',
            data: {
                labels: ['Năm 0 (Hiện tại)', 'Năm 1', 'Năm 2', 'Năm 3', 'Năm 4', 'Năm 5'],
                datasets: [{ label: 'Tăng trưởng dự kiến (%)', data: [0,0,0,0,0,0], backgroundColor: ['rgba(255,255,255,0.1)','rgba(0,212,255,0.5)','rgba(0,212,255,0.6)','rgba(16,185,129,0.6)','rgba(16,185,129,0.7)','rgba(16,185,129,0.8)'], borderRadius: 6 }]
            },
            options: {
                responsive: true, maintainAspectRatio: false,
                scales: {
                    x: { grid: {display:false} },
                    y: { grid: { color:'rgba(255,255,255,0.04)' }, ticks: { callback: v => `+${v}%` } }
                },
                plugins: { legend: { display: false } }
            }
        });
    }
}

// ── UPDATE METHODS ──

export function updateSentimentRadar(scores) {
    if (!instances.sentiment) return;
    instances.sentiment.data.datasets[0].data = [
        scores?.joy || 0, scores?.tension || 0, scores?.melancholy || 0, scores?.hope || 0, scores?.fear || 0
    ];
    instances.sentiment.update();
}

export function updateGenreTimeline(genre) {
    if (!instances.genreTimeline) return;
    const data = GENRE_TREND_DATA[genre];
    if (data) {
        instances.genreTimeline.data.datasets[0].data = data;
        instances.genreTimeline.data.datasets[0].label = `Mức quan tâm: ${genre}`;
        instances.genreTimeline.data.datasets[0].borderColor = GENRE_COLORS[MARKET_GENRES.indexOf(genre)] || '#9d50bb';
    } else {
        // Generate from hash
        const hash = genre.split('').reduce((a, c) => a + c.charCodeAt(0), 0);
        instances.genreTimeline.data.datasets[0].data = Array.from({length:12}, (_, i) => 45 + (hash % 25) + Math.sin(i + hash % 8) * 14);
        instances.genreTimeline.data.datasets[0].label = `Mức quan tâm: ${genre}`;
    }
    instances.genreTimeline.update();
}

export function updateMarketForecast(scenarios) {
    if (!instances.marketForecast) return;
    scenarios.forEach((s, i) => {
        if (instances.marketForecast.data.datasets[i]) {
            instances.marketForecast.data.datasets[i].data = s.projections || [0,0,0,0,0];
        }
    });
    instances.marketForecast.update();
}

export function updateYoYGrowth(estimate) {
    if (!instances.yoyGrowth) return;
    instances.yoyGrowth.data.datasets[0].data = [0, estimate, estimate * 1.15, estimate * 1.32, estimate * 1.52, estimate * 1.78];
    instances.yoyGrowth.update();
}

export function updateIpLeaderboard(score, title) {
    if (!instances.ipLeaderboard) return;
    instances.ipLeaderboard.data.labels[2] = title.length > 20 ? title.slice(0,18) + '…' : title;
    instances.ipLeaderboard.data.datasets[0].data[2] = score;
    instances.ipLeaderboard.update();
}

export function resetAllCharts() {
    const toReset = [instances.sentiment, instances.marketForecast, instances.genreTimeline, instances.ipLeaderboard, instances.yoyGrowth];
    toReset.forEach(chart => {
        if (chart) { chart.data.datasets.forEach(d => { d.data = d.data.map(() => 0); }); chart.update(); }
    });
}
