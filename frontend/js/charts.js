/**
 * Chart Management Service
 * Handles Chart.js instances and thematic styling.
 */

import Chart from 'https://cdn.jsdelivr.net/npm/chart.js@4/+esm';

export const BRAND_COLORS = ['#00d4ff', '#8b5cf6', '#10b981', '#f59e0b', '#ef4444'];

// Global configuration
Chart.defaults.color = '#e2e8f0';
Chart.defaults.borderColor = 'rgba(255,255,255,0.08)';
Chart.defaults.font.family = "'Inter', sans-serif";
Chart.defaults.animation = {
    duration: 400,
    easing: 'easeInQuad'
};
Chart.defaults.plugins.tooltip = {
    backgroundColor: 'rgba(13, 15, 20, 0.9)',
    titleColor: '#00d4ff',
    bodyColor: '#ffffff',
    borderColor: 'rgba(255, 255, 255, 0.1)',
    borderWidth: 1,
    padding: 10,
    callbacks: {
        afterBody: (items) => {
            const chartIdx = items[0].chart.id;
            // Map chart ID back to attribution
            const attributionMap = {
                0: 'Data provided by Literary Analyzer', // sentiment
                1: 'Data provided by Literary Analyzer', // genre
                2: 'Forecast by Market Forecaster',    // market
                3: 'Forecast by Market Forecaster',    // growth
                4: 'Forecast by Market Forecaster'     // leaderboard
            };
            return `\n${attributionMap[chartIdx] || ''}`;
        }
    }
};

const instances = {
    sentiment: null,
    genre: null,
    market: null,
    growth: null,
    leaderboard: null
};

/**
 * Initialize all charts with empty/placeholder data.
 */
export function initAllCharts() {
    // 1. Sentiment Radar
    instances.sentiment = new Chart(document.getElementById('chart-sentiment-radar'), {
        type: 'radar',
        data: {
            labels: ['Joy', 'Tension', 'Melancholy', 'Hope', 'Fear'],
            datasets: [{
                label: 'Sentiment Profile',
                data: [0, 0, 0, 0, 0],
                backgroundColor: 'rgba(0, 212, 255, 0.2)',
                borderColor: '#00d4ff',
                pointBackgroundColor: '#00d4ff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                r: {
                    angleLines: { color: 'rgba(255,255,255,0.1)' },
                    grid: { color: 'rgba(255,255,255,0.1)' },
                    pointLabels: { color: '#cbd5e1', font: { size: 12 } },
                    suggestedMin: 0,
                    suggestedMax: 1
                }
            }
        }
    });

    // 2. Genre Timeline (Line Chart)
    instances.genre = new Chart(document.getElementById('chart-genre-timeline'), {
        type: 'line',
        data: {
            labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
            datasets: [{
                label: 'Trend Score',
                data: [0, 0, 0, 0, 0, 0],
                borderColor: '#8b5cf6',
                tension: 0.4,
                fill: true,
                backgroundColor: 'rgba(139, 92, 246, 0.1)'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: { beginAtZero: true }
            }
        }
    });

    // 3. Market Forecast (3 scenarios)
    instances.market = new Chart(document.getElementById('chart-market-forecast'), {
        type: 'line',
        data: {
            labels: ['Year 1', 'Year 2', 'Year 3', 'Year 4', 'Year 5'],
            datasets: [
                { label: 'Optimistic', data: [], borderColor: '#10b981', borderDash: [5, 5] },
                { label: 'Base', data: [], borderColor: '#00d4ff' },
                { label: 'Pessimistic', data: [], borderColor: '#ef4444', borderDash: [2, 2] }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false
        }
    });

    // 4. YoY Growth (Bar Chart)
    instances.growth = new Chart(document.getElementById('chart-yoy-growth'), {
        type: 'bar',
        data: {
            labels: ['Current', 'Year 1', 'Year 2', 'Year 3'],
            datasets: [{
                label: 'Growth Estimate (%)',
                data: [0, 0, 0, 0],
                backgroundColor: BRAND_COLORS
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: { ticks: { callback: value => `${value}%` } }
            }
        }
    });

    // 5. IP Leaderboard (Horizontal Bar)
    instances.leaderboard = new Chart(document.getElementById('chart-ip-leaderboard'), {
        type: 'bar',
        data: {
            labels: ['Catalog Avg', 'Genre Peak', 'Current IP'],
            datasets: [{
                label: 'IP Potential Score',
                data: [6.5, 9.0, 0],
                backgroundColor: ['#475569', '#64748b', '#8b5cf6']
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { min: 0, max: 10 }
            }
        }
    });
}

/**
 * Reset all charts to empty state.
 */
export function resetAllCharts() {
    Object.values(instances).forEach(chart => {
        if (chart) {
            chart.data.datasets.forEach(dataset => {
                dataset.data = dataset.data.map(() => 0);
            });
            chart.update();
        }
    });
}

// Update Methods

export function updateSentimentRadar(scores) {
    if (!instances.sentiment) return;
    instances.sentiment.data.datasets[0].data = [
        scores.joy, scores.tension, scores.melancholy, scores.hope, scores.fear
    ];
    instances.sentiment.data.datasets[0].label = 'Data provided by Literary Analyzer';
    instances.sentiment.update();
}

export function updateGenreTimeline(genre) {
    if (!instances.genre) return;
    
    // Generate last 6 months labels
    const monthNames = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    const labels = [];
    const now = new Date();
    for (let i = 5; i >= 0; i--) {
        const d = new Date(now.getFullYear(), now.getMonth() - i, 1);
        labels.push(monthNames[d.getMonth()]);
    }
    
    instances.genre.data.labels = labels;
    // Map genre hash to a somewhat stable trend
    const hash = genre.split('').reduce((acc, char) => acc + char.charCodeAt(0), 0);
    instances.genre.data.datasets[0].data = labels.map((_, i) => {
        return 40 + (hash % 20) + Math.sin(i + (hash % 10)) * 15;
    });
    instances.genre.data.datasets[0].label = `Market Interest: ${genre}`;
    instances.genre.update();
}

export function updateMarketForecast(scenarios) {
    if (!instances.market) return;
    // scenarios is expect to be list of 3 ScenarioForecast objects
    // For demo, we just populate some points
    scenarios.forEach((s, i) => {
        instances.market.data.datasets[i].data = [s.confidence * 50, s.confidence * 60, s.confidence * 80];
        instances.market.data.datasets[i].label = `${s.label} (Forecast by Market Forecaster)`;
    });
    instances.market.update();
}

export function updateYoYGrowth(estimate) {
    if (!instances.growth) return;
    instances.growth.data.datasets[0].data = [0, estimate, estimate * 1.2, estimate * 1.5];
    instances.growth.update();
}

export function updateIpLeaderboard(score, title) {
    if (!instances.leaderboard) return;
    instances.leaderboard.data.labels[2] = title;
    instances.leaderboard.data.datasets[0].data[2] = score;
    instances.leaderboard.update();
}
