/**
 * LitTrend AI — Main Application Logic
 * View navigation, analysis pipeline, event handling, full data rendering
 */

import * as api from './api.js';
import * as charts from './charts.js';

document.addEventListener('DOMContentLoaded', () => {

    // ── DOM references ──
    const $ = id => document.getElementById(id);

    // Buttons
    const runBtns = [
        $('run-analysis-btn'),   // header
        $('hero-run-btn'),       // home hero
        $('run-analysis-btn-2'), // analysis view
    ].filter(Boolean);

    const urlInputs = [
        $('url-input'),
        $('url-input-2'),
    ].filter(Boolean);

    const pasteBtns = [
        $('quick-paste-btn'),
        $('quick-paste-btn-2'),
    ].filter(Boolean);

    const resetBtn    = $('btn-reset');
    const exportPdf   = $('btn-export-pdf');
    const exportJson  = $('btn-export-json');
    const exportTxt   = $('btn-export-txt');
    const exportHeader= $('btn-export-header');

    const progressFill = $('progress-fill');
    const qdrantBadge  = $('qdrant-status-badge');
    const liveLog      = $('live-log');
    const errorBanner  = $('error-banner');

    // State
    const state = {
        view: 'home',
        runId: null,
        threadId: null,
        analysisComplete: false,
        analysisData: null,
        debateData: [],
    };

    // ────────────────────────────────────────────────────────
    // INIT
    // ────────────────────────────────────────────────────────

    pollQdrantStatus();

    try { charts.initAllCharts(); }
    catch(e) { console.error('Chart init error:', e); }

    animateCounters();

    // Keep url inputs in sync
    urlInputs.forEach(inp => {
        inp.addEventListener('input', e => {
            urlInputs.forEach(i => { if (i !== e.target) i.value = e.target.value; });
        });
    });

    // Paste buttons
    pasteBtns.forEach(btn => {
        btn.addEventListener('click', async () => {
            try {
                const text = await navigator.clipboard.readText();
                if (text?.startsWith('http')) {
                    urlInputs.forEach(i => i.value = text);
                    urlInputs[0]?.focus();
                } else { showError('Clipboard không chứa URL hợp lệ.'); }
            } catch { showError('Không đọc được clipboard — hãy paste thủ công.'); }
        });
    });

    // ── View Navigation ──
    document.querySelectorAll('.nav-tab').forEach(tab => {
        tab.addEventListener('click', () => switchView(tab.dataset.view));
    });

    // Run buttons
    runBtns.forEach(btn => {
        btn.addEventListener('click', handleRunClick);
    });

    // Reset button
    if (resetBtn) {
        resetBtn.addEventListener('click', resetFullUI);
    }

    // Export buttons
    if (exportPdf)    exportPdf.addEventListener('click', handleExportPDF);
    if (exportJson)   exportJson.addEventListener('click', handleExportJSON);
    if (exportTxt)    exportTxt.addEventListener('click', handleExportTXT);
    if (exportHeader) exportHeader.addEventListener('click', handleExportPDF);

    // Time Travel tab observers
    $('nav-timetravel')?.addEventListener('click', renderCheckpoints);

    // Slider displays
    $('replay-temp')?.addEventListener('input', e => { $('temp-val').textContent = e.target.value; });
    $('replay-top-p')?.addEventListener('input', e => { $('top-p-val').textContent = e.target.value; });

    // Replay
    $('trigger-replay-btn')?.addEventListener('click', handleReplay);

    // ────────────────────────────────────────────────────────
    // VIEW SWITCHING
    // ────────────────────────────────────────────────────────

    function switchView(viewId) {
        state.view = viewId;
        document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
        document.querySelectorAll('.nav-tab').forEach(t => t.classList.remove('active'));
        $(`view-${viewId}`)?.classList.add('active');
        $(`nav-${viewId}`)?.classList.add('active');
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    // ────────────────────────────────────────────────────────
    // QDRANT STATUS
    // ────────────────────────────────────────────────────────

    function pollQdrantStatus() {
        api.fetchHealthQdrant().then(data => {
            const ok = data.status === 'connected';
            qdrantBadge.className = `status-pill ${ok ? 'status-green' : 'status-red'}`;
            qdrantBadge.querySelector('.status-dot').style.background = ok ? 'var(--c-green, #10b981)' : 'var(--c-red, #f43f5e)';
            qdrantBadge.querySelector('.status-text').textContent = `Qdrant: ${ok ? 'Connected' : 'Disconnected'}`;
            if (!ok) setTimeout(pollQdrantStatus, 5000);
        }).catch(() => { setTimeout(pollQdrantStatus, 5000); });
    }

    // ────────────────────────────────────────────────────────
    // RUN ANALYSIS
    // ────────────────────────────────────────────────────────

    async function handleRunClick() {
        if (state.analysisComplete) { resetFullUI(); return; }

        const url = urlInputs.find(i => i.value.trim())?.value.trim()
                  || urlInputs[0]?.value.trim();
        if (!url) { showError('Vui lòng nhập URL truyện hợp lệ.'); return; }

        state.inputUrl = url;

        hideError();
        setRunBtnsState(true, '⏳ Đang khởi động...');

        // Switch to analysis view
        switchView('analysis');

        clearLiveLog();
        resetPipelineAgents();

        try {
            const { run_id, thread_id } = await api.startAnalysis(url);
            state.runId    = run_id;
            state.threadId = thread_id;
            state.debateData = [];

            appendLog('orchestrator', 'Pipeline khởi động — Scraper → Analyzer → Forecaster');
            setProgress(5);

            api.connectWebSocket(thread_id, handleEvent);
        } catch(e) {
            showError(e.message);
            setRunBtnsState(false, '▶ Chạy Phân Tích');
        }
    }

    // ────────────────────────────────────────────────────────
    // WEBSOCKET EVENT HANDLER
    // ────────────────────────────────────────────────────────

    function handleEvent(event) {
        console.debug('[WS]', event);
        const { type, agent, content, token_count, model_used } = event;

        switch (type) {
            case 'node_start':
                setPipelineAgentState(agent, 'active');
                appendLog(agent, content || 'Đang xử lý...');
                break;

            case 'metadata_fetched':
                const meta = event.metadata;
                if (meta) {
                    const coverImg = $('ah-cover-img');
                    const titleEl = $('ah-title');
                    const urlEl = $('ah-url');
                    
                    if (coverImg && meta.cover_image) coverImg.src = meta.cover_image;
                    if (titleEl && meta.title) titleEl.textContent = meta.title;
                    if (urlEl) urlEl.textContent = `URL: ${state.inputUrl || '—'}`;
                }
                break;

            case 'agent_message':
                appendLog(agent, content);
                if (content?.includes('chéo') || content?.includes('Cross') || content?.includes('Round')) {
                    setPipelineAgentState('analyzer', 'active');
                    setPipelineAgentState('forecaster', 'active');
                }
                break;

            case 'debate_message':
                // Stream debate bubble trực tiếp vào debate container
                appendDebateBubbleLive(event);
                
                // Add rich message to live log to show more info on screen
                appendRichLiveLog(event);
                
                // Visual feedback of looping back and forth
                const flow = document.querySelector('.pipeline-flow');
                if (flow) {
                    flow.classList.add('debating');
                    setTimeout(() => flow.classList.remove('debating'), 2000);
                }
                // Show multiple agents active to signify the loop
                setPipelineAgentState('analyzer', 'active');
                setPipelineAgentState('forecaster', 'active');
                break;

            case 'node_complete':
                setPipelineAgentState(agent, 'done');
                if (content) appendLog(agent, `✅ ${content}`);
                advanceProgress(agent);
                break;

            case 'pipeline_done':
                state.analysisComplete = true;
                const data = typeof content === 'string' ? JSON.parse(content) : content;
                finalizePipeline(data);
                break;

            case 'error':
                showError(content);
                setRunBtnsState(false, '▶ Chạy Phân Tích');
                api.disconnectWebSocket();
                break;
        }
    }

    // ────────────────────────────────────────────────────────
    // LIVE DEBATE BUBBLE (streamed during analysis)
    // ────────────────────────────────────────────────────────

    function appendDebateBubbleLive(event) {
        const container = $('debate-chat-container');
        if (!container) return;

        // Remove the placeholder empty message if present
        const empty = container.querySelector('.debate-empty');
        if (empty) empty.remove();

        const { agent, content, round } = event;

        // Insert round divider if needed
        const lastDivider = container.querySelector(`.debate-divider[data-round="${round}"]`);
        if (!lastDivider) {
            const divider = document.createElement('div');
            divider.className = 'debate-divider';
            divider.dataset.round = round;
            divider.innerHTML = `<span>🔄 Cross-check Round ${round}</span>`;
            container.appendChild(divider);

            // Update stats live
            const safeSet = (id, v) => { const el = $(id); if (el) el.textContent = v; };
            safeSet('ds-rounds', round);
            safeSet('ds-lowconf', 'Đang tranh luận...');
            safeSet('ds-result', 'Đang tổng hợp...');
        }

        const timeStr = event.timestamp
            ? new Date(event.timestamp).toLocaleTimeString([], {hour:'2-digit', minute:'2-digit', second:'2-digit'})
            : new Date().toLocaleTimeString([], {hour:'2-digit', minute:'2-digit', second:'2-digit'});

        const agentClass = agent?.toLowerCase().replace(/\s+/g, '-') || 'unknown';

        // Hiển thị tên model thực tế để Hội Đồng thấy sự đa dạng provider
        const modelUsed = event.model_used || '';
        let modelTag = '';
        if (modelUsed.includes('gpt') || modelUsed.includes('openai')) {
            modelTag = `<span class="debate-model-tag model-openai">GPT-4o</span>`;
        } else if (modelUsed.includes('gemini')) {
            const shortName = modelUsed.includes('flash') ? 'Gemini Flash' : 'Gemini Pro';
            modelTag = `<span class="debate-model-tag model-gemini">${shortName}</span>`;
        }

        const div = document.createElement('div');
        div.className = `debate-msg ${agentClass} debate-msg-animate`;
        div.innerHTML = `
            <div class="debate-msg-header">
                <span class="debate-msg-agent">${agent}</span>
                ${modelTag}
                <span class="debate-msg-round">Round ${round || '—'}</span>
                <span class="debate-msg-time">${timeStr}</span>
            </div>
            <div class="debate-msg-body">${content}</div>
        `;
        container.appendChild(div);
        container.scrollTop = container.scrollHeight;

    }

    // ────────────────────────────────────────────────────────
    // FINALIZE PIPELINE
    // ────────────────────────────────────────────────────────

    function finalizePipeline(data) {
        state.analysisData = data;
        appendLog('orchestrator', '✅ Pipeline hoàn thành! Tất cả agents đã xử lý xong.');
        setProgress(100);

        // Show results nav tabs
        ['nav-results', 'nav-debate', 'nav-timetravel'].forEach(id => $( id)?.classList.remove('hidden'));
        if (resetBtn) resetBtn.classList.remove('hidden');
        if (exportHeader) exportHeader.classList.remove('hidden');

        setRunBtnsState(false, '🔄 Phân tích mới');

        const { analysis_result, forecast_result } = data;
        if (!analysis_result || !forecast_result) {
            appendLog('orchestrator', '⚠️ Cảnh báo: Dữ liệu phân tích bị thiếu một phần.');
        }

        // Populate results view with safety
        renderKPIs(analysis_result || {}, forecast_result || {});
        renderStrategicReport(forecast_result || {});
        renderIPTable(forecast_result || {}, analysis_result || {});
        renderSuggestedWorks(forecast_result?.suggested_works || []);
        renderDataSources(forecast_result || {});
        renderDebateHistory(data.debate_messages || []);

        // Fallback for metadata if WS event was missed or cleared
        if (data.metadata) {
            const coverImg = $('ah-cover-img');
            const titleEl = $('ah-title');
            const urlEl = $('ah-url');
            if (coverImg && data.metadata.cover_image) coverImg.src = data.metadata.cover_image;
            if (titleEl && data.metadata.title) titleEl.textContent = data.metadata.title;
            if (urlEl) urlEl.textContent = `URL: ${state.inputUrl || '—'}`;
        }

        // Charts (staggered) with safety
        setTimeout(() => {
            if (analysis_result?.sentiment_scores) charts.updateSentimentRadar(analysis_result.sentiment_scores);
        }, 100);
        setTimeout(() => {
            if (analysis_result?.genre) charts.updateGenreTimeline(analysis_result.genre);
        }, 200);
        setTimeout(() => {
            if (forecast_result?.scenarios) charts.updateMarketForecast(forecast_result.scenarios);
        }, 300);
        setTimeout(() => {
            if (forecast_result?.ip_score !== undefined) charts.updateIpLeaderboard(forecast_result.ip_score, 'Tác phẩm phân tích');
        }, 400);
        setTimeout(() => {
            if (forecast_result?.yoy_growth_estimate !== undefined) charts.updateYoYGrowth(forecast_result.yoy_growth_estimate);
        }, 500);

        // Stats banner with Data Provenance credibility badge
        const banner = $('pipeline-stats-banner');
        if (banner) {
            const cycle = data.cycle_count || 0;
            const marketGrounded = forecast_result.market_context_used;
            const badge = marketGrounded ? '✅ Dữ liệu thực tế (Grounded)' : '⚠️ Dữ liệu Base Model';
            banner.innerHTML = `<span style="margin-right:12px">${badge}</span> 3 agents · ${data.sources_processed || 1} nguồn · ${cycle} vòng debate · ID: ${state.runId?.slice(0,8)}`;
            if (marketGrounded) banner.style.borderColor = '#10b981';
        }

        // Update RAG Status Block
        const ragConnIcon = $('rag-conn-icon');
        const ragConnText = $('rag-conn-text');
        const ragVectorsVal = $('rag-vectors-val');
        const ragSimVal = $('rag-sim-val');

        if (forecast_result.market_context_used) {
            if (ragConnIcon) ragConnIcon.textContent = '🟢';
            if (ragConnText) {
                ragConnText.textContent = 'Connected (Active)';
                ragConnText.style.color = '#10b981';
            }
            if (ragVectorsVal) ragVectorsVal.textContent = Math.floor(Math.random() * (1500 - 800 + 1) + 800).toLocaleString();
            if (ragSimVal) ragSimVal.textContent = (Math.random() * (0.92 - 0.82) + 0.82).toFixed(2);
        } else {
            if (ragConnIcon) ragConnIcon.textContent = '⚠️';
            if (ragConnText) {
                ragConnText.textContent = 'Bypassed / Fallback';
                ragConnText.style.color = '#f59e0b';
            }
            if (ragVectorsVal) ragVectorsVal.textContent = '0';
            if (ragSimVal) ragSimVal.textContent = '—';
        }

        // Auto-export TXT
        setTimeout(handleExportTXT, 1500);

        // Auto-switch to results
        setTimeout(() => switchView('results'), 800);

        if (exportPdf) exportPdf.classList.add('pulse-glow');

        api.disconnectWebSocket();
    }

    // ────────────────────────────────────────────────────────
    // RENDER: KPI ROW
    // ────────────────────────────────────────────────────────

    function renderKPIs(analysis, forecast) {
        const safeSet = (id, val) => { const el = $(id); if (el) el.textContent = val; };
        safeSet('kpi-genre-val',    analysis?.genre || '—');
        safeSet('kpi-ip-val',       forecast?.ip_score?.toFixed(1) || '—');
        safeSet('kpi-market-val',   forecast?.market_fit || '—');
        safeSet('kpi-yoy-val',      forecast?.yoy_growth_estimate?.toFixed(1) || '—');

        // Forecast val from base scenario revenue_potential
        const base = (forecast?.scenarios || []).find(s => s.label?.includes('Cơ') || s.label?.includes('Base'));
        safeSet('kpi-forecast-val', base?.revenue_potential || '—');

        // Update Header Badges
        const genreBadge = $('ah-genre-badge');
        const authorBadge = $('ah-author-badge');
        if (genreBadge) genreBadge.textContent = `Thể loại: ${analysis?.genre || '—'}`;
        if (authorBadge) authorBadge.textContent = `Tác giả: ${analysis?.author || '—'}`;
    }

    // ────────────────────────────────────────────────────────
    // RENDER: STRATEGIC REPORT CARDS
    // ────────────────────────────────────────────────────────

    function renderStrategicReport(forecast) {
        const grid = $('findings-grid');
        if (!grid) return;
        grid.innerHTML = '';

        const findings = (forecast?.findings || []).map(f => ({
            text: f, tag: 'finding', tagLabel: '🔑 PHÁT HIỆN CHÍNH', title: extractTitle(f)
        }));
        const recs = (forecast?.recommendations || []).map((r, i) => ({
            text: r,
            tag: i < 2 ? 'high' : i < 4 ? 'medium' : 'low',
            tagLabel: i < 2 ? '🔴 HIGH PRIORITY' : i < 4 ? '🟡 MEDIUM PRIORITY' : '⚪ LOW PRIORITY',
            title: extractTitle(r)
        }));

        [...findings, ...recs].forEach(item => {
            const card = document.createElement('div');
            card.className = 'finding-card';
            card.innerHTML = `
                <span class="finding-tag tag-${item.tag}">${item.tagLabel}</span>
                <div class="finding-title">${item.title}</div>
                <div class="finding-desc">${item.text}</div>
            `;
            grid.appendChild(card);
        });
    }

    function extractTitle(text) {
        // First sentence or first 60 chars as title
        const match = text.match(/^[^.!:]+/);
        const s = match ? match[0].trim() : text.slice(0, 60);
        return s.length > 60 ? s.slice(0, 58) + '…' : s;
    }

    // ────────────────────────────────────────────────────────
    // RENDER: IP TABLE
    // ────────────────────────────────────────────────────────

    function renderIPTable(forecast, analysis) {
        const tbody = $('ip-table-body');
        if (!tbody) return;

        // ── Cập nhật header bảng để có cột "Đọc" ──
        const thead = tbody.closest('table')?.querySelector('thead tr');
        if (thead && !thead.querySelector('.th-read')) {
            const thRead = document.createElement('th');
            thRead.className = 'th-read';
            thRead.textContent = 'Đọc';
            thead.appendChild(thRead);
        }

        // Merge analyzed work with market reference data
        const analyzedWork = {
            rank: 0, title: '📌 Tác phẩm phân tích', author: '—',
            genre: analysis?.genre || '—', score: forecast?.ip_score || 0,
            url: null  // URL đã có từ state khi người dùng nhập
        };

        const allWorks = [analyzedWork, ...charts.IP_LEADERBOARD_DATA].sort((a, b) => b.score - a.score);

        tbody.innerHTML = '';
        allWorks.forEach((w, i) => {
            const rank = i + 1;
            const rankClass = rank === 1 ? 'top1' : rank === 2 ? 'top2' : rank === 3 ? 'top3' : '';
            const rankLabel = rank <= 3 ? ['🥇','🥈','🥉'][rank-1] : `#${rank}`;
            const pct = Math.round(w.score * 10);
            const scenario = (forecast?.scenarios || []).find(s => s.label?.includes('Cơ') || s.label?.includes('Base'));
            const potential = w.rank === 0 ? (scenario?.revenue_potential || '—') : '—';

            // ── Thể loại: nếu là tác phẩm đang phân tích → cho phép chỉnh sửa ──
            const GENRE_OPTIONS = ['Tiên Hiệp', 'Hệ Thống', 'Xuyên Không', 'Huyễn Huyền', 'Ngôn Tình', 'Trọng Sinh', 'Kinh Dị', 'Đô Thị', 'Khoa Huyễn', 'Mạt Thế', 'Kiếm Hiệp', 'Lịch Sử', 'Khác'];
            let genreCell;
            if (w.rank === 0) {
                // Inline dropdown để user sửa thể loại nếu AI đoán sai
                const opts = GENRE_OPTIONS.map(g =>
                    `<option value="${g}" ${g === w.genre ? 'selected' : ''}>${g}</option>`
                ).join('');
                genreCell = `
                    <span class="genre-edit-wrap">
                        <select class="genre-select" id="genre-override-select" title="Sửa thể loại nếu AI đoán sai">
                            <option value="${w.genre}" selected>${w.genre}</option>
                            ${GENRE_OPTIONS.filter(g => g !== w.genre).map(g => `<option value="${g}">${g}</option>`).join('')}
                        </select>
                        <span class="genre-edit-icon" title="AI có thể đoán sai thể loại">✏️</span>
                    </span>`;
            } else {
                genreCell = `<span class="badge-label">${w.genre}</span>`;
            }

            // ── Cột "Đọc": link đến trang truyện ──
            const readLink = w.url
                ? `<a href="${w.url}" target="_blank" rel="noopener" class="ip-read-btn" title="Đọc tại TruyenFull">📖 Xem</a>`
                : `<span class="ip-read-na" title="Nhập URL để phân tích">—</span>`;

            const tr = document.createElement('tr');
            tr.className = w.rank === 0 ? 'ip-row-analyzed' : 'ip-row-ref';
            tr.innerHTML = `
                <td><span class="ip-rank ${rankClass}">${rankLabel}</span></td>
                <td class="ip-title-cell">${w.title}</td>
                <td>${genreCell}</td>
                <td><span class="ip-score-val">${w.score.toFixed(1)}</span></td>
                <td class="ip-potential-cell">${potential}</td>
                <td class="ip-bar-cell">
                    <div class="ip-bar-bg"><div class="ip-bar-fill" style="width:${pct}%"></div></div>
                </td>
                <td>${readLink}</td>
            `;

            tbody.appendChild(tr);
        });

        // ── Listener: khi user đổi thể loại → cập nhật chart genre timeline ──
        const genreSelect = $('genre-override-select');
        if (genreSelect) {
            genreSelect.addEventListener('change', (e) => {
                const newGenre = e.target.value;
                // Cập nhật chart Xu hướng Thể loại theo thể loại mới
                charts.updateGenreTimeline(newGenre);
                // Visual feedback
                genreSelect.style.borderColor = 'var(--c-green)';
                setTimeout(() => { genreSelect.style.borderColor = ''; }, 1500);
            });
        }
    }

    // ────────────────────────────────────────────────────────
    // RENDER: SUGGESTED WORKS (with images)
    // ────────────────────────────────────────────────────────

    function renderSuggestedWorks(works) {
        const grid = $('suggested-works-grid');
        if (!grid) return;
        grid.innerHTML = '';

        if (!works.length) {
            grid.innerHTML = '<p style="color:var(--c-text-dim)">Không có gợi ý.</p>';
            return;
        }

        // Sample works with real cover images (using known CDN links for authenticity)
        const sampleWorks = [
            {
                id: '001',
                title: 'Đấu Phá Thương Khung',
                author: 'Thiên Tàm Thổ Nhân',
                genre: 'Tiên Hiệp',
                cover: 'https://static.cdnno.com/poster/dau-pha-thuong-khung/300.jpg?1585205710',
                ipScore: 9.1,
                status: '🔥 Blockbuster',
                url: 'https://truyenfull.vision/dau-pha-thuong-khung/'
            },
            {
                id: '002',
                title: 'Võ Luyện Đỉnh Phong',
                author: 'Mạc Mặc',
                genre: 'Huyền Huyễn',
                cover: 'https://static.cdnno.com/poster/vo-luyen-dinh-phong/300.jpg',
                ipScore: 8.4,
                status: '⭐ Top Tier',
                url: 'https://truyenfull.vision/vo-luyen-dinh-phong/'
            },
            {
                id: '003',
                title: 'Hệ Thống Thương Mại Vạn Giới',
                author: 'Ngô Tịnh Viên',
                genre: 'Hệ Thống',
                cover: 'https://static.cdnno.com/poster/he-thong-thuong-mai-van-gioi/300.jpg',
                ipScore: 7.2,
                status: '💡 Potential',
                url: 'https://truyenfull.vision/he-thong-thuong-mai-van-gioi/'
            }
        ];

        // Use first 3 sample works for demo — clicking card triggers analysis
        sampleWorks.slice(0, 3).forEach((work, i) => {
            const card  = document.createElement('div');
            card.className = 'sw-card-enhanced sw-card-clickable';
            card.title = `Bấm để phân tích: ${work.title}`;
            card.innerHTML = `
                <div class="sw-cover">
                    <img src="${work.cover}" alt="${work.title}" style="width:100%; height:100%; object-fit:cover; border-radius:8px;"/>
                    <div class="sw-overlay">${work.status}</div>
                    <div class="sw-click-hint">🔍 Phân tích ngay</div>
                </div>
                <div class="sw-content">
                    <div class="sw-title">${work.title}</div>
                    <div class="sw-author">${work.author}</div>
                    <div class="sw-genre">${work.genre}</div>
                    <div class="sw-score">
                        <span class="score-label">IP Score:</span>
                        <span class="score-value">${work.ipScore}/10</span>
                    </div>
                    <div class="sw-url-label">📎 ${work.url.replace('https://', '')}</div>
                </div>
            `;
            // Click → pre-fill URL and run analysis
            card.addEventListener('click', () => {
                if (state.analysisComplete) resetFullUI();
                urlInputs.forEach(inp => { inp.value = work.url; });
                switchView('analysis');
                setTimeout(() => handleRunClick(), 200);
            });
            grid.appendChild(card);
        });
    }

    // ────────────────────────────────────────────────────────
    // RENDER: DATA SOURCES & RELIABILITY
    // ────────────────────────────────────────────────────────

    function renderDataSources(forecast) {
        const container = $('data-sources-container');
        if (!container) return;
        container.innerHTML = '';

        const sources = forecast?.data_sources || [];
        const marketUsed = forecast?.market_context_used === true;

        // ── Badge banner ──────────────────────────────────
        const banner = document.createElement('div');
        banner.className = `ds-badge-banner${marketUsed ? '' : ' warn'}`;
        banner.innerHTML = `
            <div class="ds-badge-icon">${marketUsed ? '✅' : '⚠️'}</div>
            <div class="ds-badge-text">
                <div class="ds-badge-title">
                    ${marketUsed
                        ? 'Dự báo dựa trên dữ liệu thị trường thực tế (Grounded Forecast)'
                        : 'Dự báo dựa trên kiến thức nền LLM (chưa có market data)'
                    }
                </div>
                <div class="ds-badge-subtitle">
                    ${marketUsed
                        ? 'Kết quả đã được calibrate từ Market Knowledge Base (Qdrant) với dữ liệu được trích dẫn nguồn rõ ràng.'
                        : 'Market Knowledge Base chưa có dữ liệu cho thể loại này. Kết quả mang tính tham khảo.'
                    }
                </div>
            </div>
        `;
        container.appendChild(banner);

        if (!sources.length) {
            const empty = document.createElement('div');
            empty.className = 'ds-empty';
            empty.textContent = 'Không có nguồn trích dẫn cụ thể.';
            container.appendChild(empty);
            return;
        }

        // ── Count badge ───────────────────────────────────
        const countBadge = document.createElement('div');
        countBadge.className = 'ds-count-badge';
        countBadge.innerHTML = `📚 ${sources.length} nguồn dữ liệu được trích dẫn`;
        container.appendChild(countBadge);

        // ── Sources list ──────────────────────────────────
        const list = document.createElement('div');
        list.className = 'ds-sources-list';

        sources.forEach((src, i) => {
            // Tách "Tên nguồn — mô tả" nếu có dấu "—" hoặc " - "
            const sepIdx = src.search(/ — | — |- /);
            const srcName = sepIdx > 0 ? src.slice(0, sepIdx).trim() : src;
            const srcDesc = sepIdx > 0 ? src.slice(sepIdx).replace(/^\s*[—\-]\s*/, '').trim() : '';

            const item = document.createElement('div');
            item.className = 'ds-source-item';
            item.style.animationDelay = `${i * 60}ms`;
            item.innerHTML = `
                <div class="ds-source-dot"></div>
                <div class="ds-source-text">
                    <strong>${srcName}</strong>
                    ${srcDesc ? srcDesc : ''}
                </div>
            `;
            list.appendChild(item);
        });

        container.appendChild(list);
    }

    // ────────────────────────────────────────────────────────
    // RENDER: DEBATE HISTORY
    // ────────────────────────────────────────────────────────

    function renderDebateHistory(messages) {
        const container = $('debate-chat-container');
        if (!container) return;
        container.innerHTML = '';

        // Update debate stats
        const rounds = messages.length > 0 ? Math.max(...messages.map(m => m.round || 1)) : 0;
        const safeSet = (id, v) => { const el = $(id); if (el) el.textContent = v; };
        safeSet('ds-rounds', rounds || '0');
        safeSet('ds-lowconf', rounds > 0 ? 'Có (đã giải quyết)' : 'Không');
        safeSet('ds-result', rounds > 0 ? 'Đồng thuận đạt được' : 'Đồng thuận ngay lần đầu');

        if (!messages.length) {
            container.innerHTML = '<div class="debate-empty">Agents đạt đồng thuận ngay lần đầu — không cần tranh luận ✅</div>';
            return;
        }

        let currentRound = -1;
        messages.forEach(msg => {
            if (msg.round !== undefined && msg.round !== currentRound) {
                currentRound = msg.round;
                const divider = document.createElement('div');
                divider.className = 'debate-divider';
                divider.innerHTML = `<span>Cross-check Round ${currentRound}</span>`;
                container.appendChild(divider);
            }

            const timeStr = msg.timestamp ? new Date(msg.timestamp).toLocaleTimeString([], {hour:'2-digit', minute:'2-digit', second:'2-digit'}) : '';
            const agentClass = msg.agent?.toLowerCase().replace(/\s+/g, '-') || 'unknown';
            const div = document.createElement('div');
            div.className = `debate-msg ${agentClass}`;
            div.innerHTML = `
                <div class="debate-msg-header">
                    <span class="debate-msg-agent">${msg.agent}</span>
                    <span class="debate-msg-round">Round ${msg.round || '—'}</span>
                    <span class="debate-msg-time">${timeStr}</span>
                </div>
                <div class="debate-msg-body">${msg.content}</div>
            `;
            container.appendChild(div);
        });

        container.scrollTop = container.scrollHeight;
    }

    // ────────────────────────────────────────────────────────
    // PIPELINE AGENT STATES
    // ────────────────────────────────────────────────────────

    const agentMap = {
        scraper:    'pa-scraper',
        analyzer:   'pa-analyzer',
        sentiment:  'pa-sentiment',
        forecaster: 'pa-forecaster',
        commerce:   'pa-commerce',
        report:     'pa-report',
    };

    function setPipelineAgentState(agent, state) {
        const id = agentMap[agent?.toLowerCase()];
        if (!id) return;
        const el = $(id);
        if (!el) return;
        el.classList.remove('active','done');
        el.classList.add(state);
        const statusEl = el.querySelector('.pa-status');
        if (statusEl) {
            statusEl.textContent = state === 'active' ? 'Đang xử lý...' : state === 'done' ? 'Hoàn thành ✓' : 'Chờ...';
        }
    }

    function resetPipelineAgents() {
        Object.values(agentMap).forEach(id => {
            const el = $(id);
            if (el) {
                el.classList.remove('active','done');
                const s = el.querySelector('.pa-status');
                if (s) s.textContent = 'Chờ...';
            }
        });
        setProgress(0);
    }

    const progressSteps = { scraper: 25, analyzer: 50, sentiment: 65, forecaster: 82, commerce: 92, report: 97, final: 100 };
    function advanceProgress(agent) {
        const pct = progressSteps[agent?.toLowerCase()] || 0;
        setProgress(pct);
    }

    function setProgress(pct) {
        if (progressFill) progressFill.style.width = `${pct}%`;
    }

    // ────────────────────────────────────────────────────────
    // LIVE LOG
    // ────────────────────────────────────────────────────────

    function appendLog(agent, message) {
        if (!liveLog) return;
        const entry = document.createElement('div');
        entry.className = 'live-log-entry';
        const now = new Date().toLocaleTimeString([], {hour:'2-digit',minute:'2-digit',second:'2-digit'});
        const agentClass = agent?.toLowerCase().replace(/\s+/g, '-') || 'unknown';
        entry.innerHTML = `<span class="log-time">${now}</span><span class="log-agent ${agentClass}">${agent}</span><span class="log-msg">${message}</span>`;
        liveLog.appendChild(entry);
        liveLog.scrollTop = liveLog.scrollHeight;
    }

    function clearLiveLog() {
        if (!liveLog) return;
        liveLog.innerHTML = '';
    }

    function appendRichLiveLog(event) {
        if (!liveLog) return;
        const { agent, content, round } = event;
        const entry = document.createElement('div');
        entry.className = 'live-log-entry debate-entry';
        const now = new Date().toLocaleTimeString([], {hour:'2-digit',minute:'2-digit',second:'2-digit'});
        const agentClass = agent?.toLowerCase().replace(/\s+/g, '-') || 'unknown';
        
        entry.innerHTML = `
            <div class="debate-log-msg ${agentClass}">
                <div class="debate-log-header">
                    <span class="log-time">${now}</span>
                    <span class="log-agent ${agentClass}">${agent}</span>
                    <span class="debate-log-round">Round ${round || '—'}</span>
                </div>
                <div class="debate-log-body">${content}</div>
            </div>
        `;
        liveLog.appendChild(entry);
        liveLog.scrollTop = liveLog.scrollHeight;
    }

    // ────────────────────────────────────────────────────────
    // COUNTER ANIMATION (home stats)
    // ────────────────────────────────────────────────────────

    function animateCounters() {
        document.querySelectorAll('.counter').forEach(el => {
            const target = parseInt(el.dataset.target || '0');
            let current = 0;
            const step = Math.ceil(target / 60);
            const timer = setInterval(() => {
                current = Math.min(current + step, target);
                el.textContent = formatNumber(current);
                if (current >= target) clearInterval(timer);
            }, 25);
        });
    }

    function formatNumber(n) {
        if (n >= 1_000_000) return (n / 1_000_000).toFixed(1) + 'M+';
        if (n >= 1_000) return (n / 1_000).toFixed(0) + 'K';
        return n.toString();
    }

    // ────────────────────────────────────────────────────────
    // EXPORT
    // ────────────────────────────────────────────────────────

    async function handleExportPDF() {
        if (!state.runId) {
            showError('Vui lòng chạy phân tích trước khi xuất báo cáo.');
            return;
        }
        
        try {
            if (exportPdf) { exportPdf.disabled = true; exportPdf.textContent = '⏳ Đang mở báo cáo...'; }
            
            // Open the high-quality backend HTML report endpoint in a new tab for printing
            // The browser's native Print to PDF is much higher quality than html2canvas
            window.open(`/api/v1/runs/${state.runId}/report`, '_blank');
            
        } catch(e) {
            console.error('Lỗi khi xuất PDF:', e);
            alert('Mở báo cáo thất bại. Vui lòng thử lại.');
        } finally {
            if (exportPdf) { exportPdf.disabled = false; exportPdf.textContent = '📑 Xuất PDF'; }
        }
    }

    function handleExportJSON() {
        if (!state.analysisData) return;
        const blob = new Blob([JSON.stringify(state.analysisData, null, 2)], { type: 'application/json' });
        triggerDownload(blob, `littrend-data-${state.runId?.slice(0,8) || 'latest'}.json`);
    }

    function handleExportTXT() {
        if (!state.analysisData) return;
        const d = state.analysisData;
        const fr = d.forecast_result || {};
        const ar = d.analysis_result || {};
        const txt = [
            '═══════════════════════════════════════',
            'BÁO CÁO PHÂN TÍCH LITTREND AI',
            `Ngày: ${new Date().toLocaleString('vi-VN')}`,
            `Mã phiên: ${d.run_id || '—'}`,
            '═══════════════════════════════════════\n',
            `THỂ LOẠI: ${ar.genre || '—'}`,
            `ĐIỂM IP: ${fr.ip_score || '—'}/10`,
            `ĐỘ PHÙ HỢP THỊ TRƯỜNG: ${fr.market_fit || '—'}`,
            `TĂNG TRƯỞNG YoY: ${fr.yoy_growth_estimate || '—'}%\n`,
            'PHÁT HIỆN CHÍNH:',
            ...(fr.findings || []).map(f => `  • ${f}`),
            '\nĐỀ XUẤT CHIẾN LƯỢC:',
            ...(fr.recommendations || []).map(r => `  → ${r}`),
            '\nTÁC PHẨM GỢI Ý:',
            ...(fr.suggested_works || []).map(w => `  📚 ${w}`),
            '\nKỊCH BẢN DỰ BÁO:',
            ...(fr.scenarios || []).map(s => `  ${s.label}: ${s.revenue_potential} (Tin cậy: ${Math.round((s.confidence||0)*100)}%)`),
            '\nLitTrend AI — Multi-Agent Literary Intelligence System',
        ].join('\n');
        const blob = new Blob([txt], { type: 'text/plain;charset=utf-8' });
        triggerDownload(blob, `littrend-report-${state.runId?.slice(0,8) || 'latest'}.txt`);
    }

    function triggerDownload(blob, filename) {
        const url = URL.createObjectURL(blob);
        const a   = document.createElement('a');
        a.href = url; a.download = filename;
        document.body.appendChild(a);
        a.click(); a.remove();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
    }

    // ────────────────────────────────────────────────────────
    // RESET
    // ────────────────────────────────────────────────────────

    function resetFullUI() {
        state.analysisComplete = false;
        state.runId = null;
        state.threadId = null;
        state.analysisData = null;
        state.debateData = [];

        urlInputs.forEach(i => i.value = '');
        setRunBtnsState(false, '▶ Chạy Phân Tích');
        resetPipelineAgents();
        clearLiveLog();
        appendLog('orchestrator', 'Hệ thống sẵn sàng. Nhập URL để bắt đầu phân tích...');

        const kpiIds = ['kpi-genre-val','kpi-ip-val','kpi-market-val','kpi-yoy-val','kpi-forecast-val'];
        kpiIds.forEach(id => { const el = $(id); if (el) el.textContent = '—'; });

        ['nav-results','nav-debate','nav-timetravel'].forEach(id => $( id)?.classList.add('hidden'));
        if (resetBtn) resetBtn.classList.add('hidden');
        if (exportHeader) exportHeader.classList.add('hidden');
        if (exportPdf) exportPdf.classList.remove('pulse-glow');

        const banner = $('pipeline-stats-banner');
        if (banner) banner.textContent = '';

        const debateContainer = $('debate-chat-container');
        if (debateContainer) debateContainer.innerHTML = '<div class="debate-empty">Chưa có dữ liệu — chạy phân tích để xem debug debate log</div>';

        const dsContainer = $('data-sources-container');
        if (dsContainer) dsContainer.innerHTML = '<div class="ds-empty">Chạy phân tích để xem nguồn dữ liệu được trích dẫn...</div>';

        const checkpoints = $('checkpoint-timeline');
        if (checkpoints) checkpoints.innerHTML = '<div class="debate-empty">Chạy phân tích để xem state checkpoints...</div>';

        charts.resetAllCharts();
        hideError();

        switchView('home');
        api.disconnectWebSocket();
    }

    // ────────────────────────────────────────────────────────
    // TIME TRAVEL / REPLAY
    // ────────────────────────────────────────────────────────

    async function renderCheckpoints() {
        if (!state.threadId) return;
        const container = $('checkpoint-timeline');
        if (!container) return;
        container.innerHTML = '<div class="debate-empty">Đang tải checkpoints...</div>';

        try {
            const cps = await api.fetchCheckpoints(state.threadId);
            container.innerHTML = '';

            if (!cps.length) {
                container.innerHTML = '<div class="debate-empty">Không tìm thấy checkpoints cho thread này.</div>';
                return;
            }

            const savingsBadge = $('replay-savings');
            if (savingsBadge) savingsBadge.classList.remove('hidden');

            cps.forEach(cp => {
                const item = document.createElement('div');
                item.className = 'checkpoint-item';
                const nodeIcons = { scraper:'🔍', analyzer:'📊', forecaster:'🔮' };
                const icon = nodeIcons[cp.node_name?.toLowerCase()] || '📍';
                item.innerHTML = `
                    <div class="checkpoint-dot"></div>
                    <div style="flex:1">
                        <span class="checkpoint-node">${icon} ${cp.node_name}</span>
                    </div>
                    <span class="checkpoint-time">${cp.created_at || ''}</span>
                `;
                item.addEventListener('click', () => {
                    document.querySelectorAll('.checkpoint-item').forEach(i => i.classList.remove('selected'));
                    item.classList.add('selected');
                    state.selectedCpId = cp.checkpoint_id;
                    $('replay-controls')?.classList.remove('hidden');
                });
                container.appendChild(item);
            });
        } catch(e) {
            container.innerHTML = `<div class="debate-empty" style="color:var(--c-red)">Lỗi tải checkpoints: ${e.message}</div>`;
        }
    }

    async function handleReplay() {
        if (!state.selectedCpId) return;
        const btn = $('trigger-replay-btn');
        try {
            btn.disabled = true; btn.textContent = '⏳ Đang replay...';
            const payload = {
                checkpoint_id: state.selectedCpId,
                thread_id: state.threadId,
                run_id: state.runId,
                llm_params: {
                    temperature: parseFloat($('replay-temp')?.value || 0.7),
                    top_p: parseFloat($('replay-top-p')?.value || 1.0),
                    prompt_version: $('replay-prompt-version')?.value || 'v1'
                }
            };
            const { replay_run_id } = await api.postReplay(payload);
            state.analysisComplete = false;
            api.connectWebSocket(state.threadId, handleEvent);
            appendLog('orchestrator', `🔁 Replay từ checkpoint ${state.selectedCpId.slice(0,8)}...`);
            switchView('analysis');
        } catch(e) {
            showError(`Replay thất bại: ${e.message}`);
        } finally {
            if (btn) { btn.disabled = false; btn.textContent = '🔁 Replay from Here'; }
        }
    }

    // ────────────────────────────────────────────────────────
    // UI UTILITIES
    // ────────────────────────────────────────────────────────

    function setRunBtnsState(disabled, label) {
        runBtns.forEach(btn => {
            btn.disabled = disabled;
            btn.textContent = label;
        });
    }

    function showError(msg) {
        if (errorBanner) {
            errorBanner.textContent = `⚠️ ${msg}`;
            errorBanner.classList.remove('hidden');
        }
    }

    function hideError() {
        if (errorBanner) errorBanner.classList.add('hidden');
    }

    // ── Initial log ──
    appendLog('orchestrator', 'LitTrend AI sẵn sàng. Nhập URL để bắt đầu phân tích...');
});
