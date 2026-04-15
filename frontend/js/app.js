/**
 * Main Application Logic
 * Orchestrates the analysis flow and UI updates.
 */

import * as api from './api.js';
import * as charts from './charts.js';

document.addEventListener('DOMContentLoaded', () => {
    // DOM Cache
    const runBtn = document.getElementById('run-analysis-btn');
    const urlInput = document.getElementById('url-input');
    const progressBarFill = document.querySelector('.progress-bar-fill');
    const qdrantBadge = document.getElementById('qdrant-status-badge');
    const resultsSection = document.getElementById('results-section');
    const exportBtn = document.querySelector('.btn-export');
    const debugToggle = document.getElementById('debug-mode-toggle');
    
    // UI State
    const state = {
        currentRunId: null,
        currentThreadId: null,
        analysisComplete: false,
        debugMode: false,
        selectedCheckpointId: null
    };

    // Initialize Charts
    charts.initAllCharts();

    // Tab Navigation
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const targetId = btn.getAttribute('data-tab');
            
            // Toggle buttons
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            // Toggle sections
            document.querySelectorAll('section[id]').forEach(sec => {
                if (sec.id === 'results-section' || sec.id === 'debate-history-section' || sec.id === 'time-travel-section') {
                    sec.classList.add('hidden');
                }
            });
            document.getElementById(targetId).classList.remove('hidden');
        });
    });
    
    // Initial health check + auto-retry every 5s until connected
    function pollQdrantStatus() {
        api.fetchHealthQdrant().then(data => {
            const isConnected = data.status === 'connected';
            updateQdrantStatus(isConnected);
            if (!isConnected) {
                setTimeout(pollQdrantStatus, 5000);
            }
        }).catch(() => {
            updateQdrantStatus(false);
            setTimeout(pollQdrantStatus, 5000);
        });
    }
    pollQdrantStatus();

    // Debug Mode Toggle
    debugToggle.addEventListener('click', () => {
        state.debugMode = !state.debugMode;
        localStorage.setItem('debugMode', state.debugMode);
        applyDebugMode();
    });

    function applyDebugMode() {
        if (state.debugMode) {
            document.body.classList.add('debug-mode');
            debugToggle.classList.add('active');
            debugToggle.innerText = 'Exit Debug Mode';
        } else {
            document.body.classList.remove('debug-mode');
            debugToggle.classList.remove('active');
            debugToggle.innerText = 'Debug Mode';
        }
    }

    // Load Debug Mode from persistence
    if (localStorage.getItem('debugMode') === 'true') {
        state.debugMode = true;
        applyDebugMode();
    }

    // Run Analysis Button Click
    runBtn.addEventListener('click', async () => {
        if (state.analysisComplete) {
            resetFullUI();
            return;
        }

        const url = urlInput.value.trim();
        if (!url) {
            showError('Please enter a valid URL');
            return;
        }

        try {
            hideError();
            runBtn.disabled = true;
            runBtn.innerText = 'Initializing Pipeline...';

            // 1. Start Analysis REST call
            const { run_id, thread_id } = await api.startAnalysis(url);
            state.currentRunId = run_id;
            state.currentThreadId = thread_id;
            
            // 2. Connect WebSocket for live events
            api.connectWebSocket(thread_id, handleEvent);

        } catch (e) {
            showError(e.message);
            runBtn.disabled = false;
            runBtn.innerText = 'Run Analysis';
        }
    });

    // Export PDF Button Click
    exportBtn.addEventListener('click', async () => {
        try {
            exportBtn.disabled = true;
            exportBtn.innerText = 'Generating PDF...';
            await exportReport();
        } catch (e) {
            console.error('Export failed:', e);
            alert('PDF Export failed. Please try again.');
        } finally {
            exportBtn.disabled = false;
            exportBtn.innerText = 'Export PDF';
        }
    });

    /**
     * Generates a PDF report of the analysis.
     */
    async function exportReport() {
        const element = document.getElementById('results-section');
        const opt = {
            margin:       0.5,
            filename:     `littrend-report-${state.currentRunId || 'latest'}.pdf`,
            image:        { type: 'jpeg', quality: 0.98 },
            html2canvas:  { scale: 2, backgroundColor: '#0d0f14', logging: false, useCORS: true },
            jsPDF:        { unit: 'in', format: 'letter', orientation: 'portrait' }
        };

        // Ensure all animations are complete before capture
        await new Promise(resolve => setTimeout(resolve, 500));
        
        return html2pdf().set(opt).from(element).save();
    }

    /**
     * Central Event Dispatcher
     * @param {Object} event - Event data from WebSocket
     */
    function handleEvent(event) {
        console.debug('WS Event:', event);
        const { type, agent, content } = event;

        switch (type) {
            case 'node_start':
                updateAgentCard(agent, 'Working...', 'working');
                break;

            case 'agent_message':
                appendAgentLog(agent, content);
                if (content.includes('Cross-checking')) {
                    triggerCrossCheckVisual();
                }
                break;

            case 'node_complete':
                updateAgentCard(agent, 'Complete ✓', 'complete');
                advanceProgressBar(agent);
                // Clear cross-check visual if forecaster is done
                if (agent === 'forecaster') {
                    document.querySelectorAll('.agent-card').forEach(c => c.classList.remove('cross-checking'));
                }
                break;

            case 'pipeline_done':
                state.analysisComplete = true;
                finalizePipeline(content);
                break;

            case 'error':
                showError(content);
                runBtn.disabled = false;
                runBtn.innerText = 'Run Analysis';
                api.disconnectWebSocket();
                break;
        }
    }

    /**
     * Populates charts and shows results with staggered animation.
     */
    function finalizePipeline(data) {
        advanceProgressBar('final');
        runBtn.disabled = false;
        runBtn.innerText = 'New Analysis';
        resultsSection.classList.remove('hidden');
        
        const { analysis_result, forecast_result } = data;
        const panels = document.querySelectorAll('.chart-panel');

        // Staggered Chart Updates (UX-DR7)
        const updateWithAnim = (index, updateFn, arg) => {
            setTimeout(() => {
                updateFn(arg);
                panels[index].classList.add('animate-in');
            }, index * 150);
        };

        updateWithAnim(0, charts.updateSentimentRadar, analysis_result.sentiment_scores);
        updateWithAnim(1, charts.updateGenreTimeline, analysis_result.genre);
        updateWithAnim(2, charts.updateMarketForecast, forecast_result.scenarios);
        updateWithAnim(3, charts.updateYoYGrowth, forecast_result.yoy_growth_estimate);
        
        // Final chart needs two arguments
        setTimeout(() => {
            charts.updateIpLeaderboard(forecast_result.ip_score, 'Analyzed Novel');
            panels[4].classList.add('animate-in');
        }, 600);

        renderSummary(forecast_result, data.sources_processed || 0);
        renderDebateHistory(forecast_result.debate_messages || []);
        
        const exportBtn = document.querySelector('.btn-export');
        exportBtn.classList.add('pulse-glow');

        api.disconnectWebSocket();
    }

    /**
     * Renders the debate messages in the Chat UI.
     */
    function renderDebateHistory(messages) {
        const container = document.getElementById('debate-chat-container');
        container.innerHTML = '';

        if (messages.length === 0) {
            container.innerHTML = '<div class="debate-initial-message">Agents reached consensus on first pass — no debate required.</div>';
            return;
        }

        let currentRound = -1;

        messages.forEach(msg => {
            // Check for round transition to add dividers
            if (msg.round !== undefined && msg.round > currentRound) {
                currentRound = msg.round;
                const divider = document.createElement('div');
                divider.className = 'debate-divider';
                divider.innerHTML = `<span>Cross-check Round ${currentRound}</span>`;
                container.appendChild(divider);
            }

            const bubble = document.createElement('div');
            bubble.className = `chat-bubble ${msg.agent.toLowerCase().replace(' ', '-')}`;
            
            const time = new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

            bubble.innerHTML = `
                <div class="bubble-meta">
                    <span>${msg.agent}</span>
                    <span class="bubble-model">${msg.model_used || ''}</span>
                </div>
                <div class="bubble-content">${msg.content}</div>
                <span class="bubble-time">${time}</span>
            `;
            container.appendChild(bubble);
        });

        // Scroll to bottom
        container.scrollTop = container.scrollHeight;
    }

    /**
     * Renders Findings and Recommendations cards.
     */
    function renderSummary(result, sourceCount) {
        const findingsList = document.getElementById('key-findings-list');
        const recommendationsList = document.getElementById('recommendations-list');
        const statsBanner = document.getElementById('pipeline-stats-banner');

        findingsList.innerHTML = '';
        recommendationsList.innerHTML = '';

        const findings = result.findings || ["No specific findings generated."];
        const recs = result.recommendations || ["No specific strategic recommendations."];

        findings.forEach(f => {
            const li = document.createElement('li');
            li.innerText = f;
            findingsList.appendChild(li);
        });

        recs.forEach(r => {
            const li = document.createElement('li');
            li.innerText = r;
            recommendationsList.appendChild(li);
        });

        statsBanner.innerText = `Analysis Complete — 3 agents, ${sourceCount} sources processed.`;
        statsBanner.classList.remove('hidden');
    }

    // UI Utilities

    function resetFullUI() {
        state.analysisComplete = false;
        state.currentRunId = null;
        state.currentThreadId = null;
        
        runBtn.innerText = 'Run Analysis';
        urlInput.value = '';
        progressBarFill.style.width = '0%';
        resultsSection.classList.add('hidden');
        document.getElementById('pipeline-stats-banner').classList.add('hidden');
        document.getElementById('key-findings-list').innerHTML = '';
        document.getElementById('recommendations-list').innerHTML = '';
        document.querySelector('.btn-export').classList.remove('pulse-glow');
        
        // Reset Tabs
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        document.querySelector('[data-tab="results-section"]').classList.add('active');
        document.getElementById('results-section').classList.add('hidden');
        document.getElementById('debate-history-section').classList.add('hidden');
        
        const cards = ['scraper', 'analyzer', 'forecaster'];
        cards.forEach(c => {
            const card = document.getElementById(`agent-card-${c}`);
            card.classList.remove('working', 'complete', 'cross-checking');
            card.querySelector('.agent-log').innerText = 'Awaiting input...';
        });

        document.querySelectorAll('.chart-panel').forEach(p => p.classList.remove('animate-in'));
        
        charts.resetAllCharts();
        hideError();
    }

    function updateAgentCard(agent, status, className) {
        const card = document.getElementById(`agent-card-${agent}`);
        if (!card) return;
        card.classList.add(className);
        if (className === 'working') {
            card.querySelector('.agent-log').innerText = status;
        }
    }

    function appendAgentLog(agent, text) {
        const card = document.getElementById(`agent-card-${agent}`);
        if (!card) return;
        const log = card.querySelector('.agent-log');
        const p = document.createElement('p');
        p.innerText = `> ${text}`;
        log.appendChild(p);
        log.scrollTop = log.scrollHeight;
    }

    function advanceProgressBar(node) {
        let width = '0%';
        if (node === 'scraper') width = '33%';
        if (node === 'analyzer') width = '66%';
        if (node === 'forecaster' || node === 'final') width = '100%';
        progressBarFill.style.width = width;
    }

    function triggerCrossCheckVisual() {
        document.getElementById('agent-card-analyzer').classList.add('cross-checking');
        document.getElementById('agent-card-forecaster').classList.add('cross-checking');
    }

    function updateQdrantStatus(isConnected) {
        if (!qdrantBadge) return;
        qdrantBadge.className = `status-pill ${isConnected ? 'status-green' : 'status-red'}`;
        qdrantBadge.querySelector('.icon').innerText = isConnected ? '✓' : '×';
        qdrantBadge.querySelector('.text').innerText = `Qdrant: ${isConnected ? 'Connected' : 'Disconnected'}`;
    }

    function showError(msg) {
        let banner = document.getElementById('error-banner');
        if (!banner) {
            banner = document.createElement('div');
            banner.id = 'error-banner';
            banner.className = 'error-banner glass-card';
            document.querySelector('.hero-section').appendChild(banner);
        }
        banner.innerText = `Error: ${msg}`;
        banner.style.display = 'block';
    }

    function hideError() {
        const banner = document.getElementById('error-banner');
        if (banner) banner.style.display = 'none';
    }

    /**
     * Renders the checkpoint timeline.
     */
    async function renderTimeTravel() {
        if (!state.currentThreadId) return;

        const container = document.getElementById('checkpoint-timeline');
        const savingsBadge = document.getElementById('replay-savings');
        
        try {
            const checkpoints = await api.fetchCheckpoints(state.currentThreadId);
            container.innerHTML = '';

            if (checkpoints.length === 0) {
                container.innerHTML = '<div class="debate-initial-message">No checkpoints found for this thread.</div>';
                return;
            }

            checkpoints.forEach(cp => {
                const item = document.createElement('div');
                item.className = 'checkpoint-item';
                item.innerHTML = `
                    <div>
                        <span class="checkpoint-node">${cp.node_name}</span>
                        <span class="checkpoint-time">${cp.created_at || ''}</span>
                    </div>
                `;
                item.addEventListener('click', () => {
                    document.querySelectorAll('.checkpoint-item').forEach(i => i.classList.remove('selected'));
                    item.classList.add('selected');
                    state.selectedCheckpointId = cp.checkpoint_id;
                    document.getElementById('replay-controls').classList.remove('hidden');
                });
                container.appendChild(item);
            });

        } catch (e) {
            console.error('Fetch checkpoints failed:', e);
            container.innerHTML = `<div class="error-text">Failed to load checkpoints: ${e.message}</div>`;
        }
    }

    // Slider value updates
    document.getElementById('replay-temp').addEventListener('input', (e) => {
        document.getElementById('temp-val').innerText = e.target.value;
    });
    document.getElementById('replay-top-p').addEventListener('input', (e) => {
        document.getElementById('top-p-val').innerText = e.target.value;
    });

    // Replay Trigger
    document.getElementById('trigger-replay-btn').addEventListener('click', async () => {
        if (!state.selectedCheckpointId) return;

        try {
            const btn = document.getElementById('trigger-replay-btn');
            btn.disabled = true;
            btn.innerText = 'Initializing Replay...';

            const payload = {
                checkpoint_id: state.selectedCheckpointId,
                thread_id: state.currentThreadId,
                run_id: state.currentRunId,
                llm_params: {
                    temperature: parseFloat(document.getElementById('replay-temp').value),
                    top_p: parseFloat(document.getElementById('replay-top-p').value),
                    prompt_version: document.getElementById('replay-prompt-version').value
                }
            };

            const { replay_run_id } = await api.postReplay(payload);
            
            // Add visual banner
            let banner = document.getElementById('replay-banner');
            if (!banner) {
                banner = document.createElement('div');
                banner.id = 'replay-banner';
                banner.className = 'replay-banner';
                document.body.prepend(banner);
            }
            banner.innerText = `REPLAY MODE ACTIVE: RESUMING FROM ${state.selectedCheckpointId.substring(0,8)}...`;
            banner.style.display = 'block';

            // Reset UI for results
            resultsSection.classList.add('hidden');
            document.querySelectorAll('.chart-panel').forEach(p => p.classList.remove('animate-in'));
            
            // Listen for new events
            api.connectWebSocket(state.currentThreadId, handleEvent);

        } catch (e) {
            showError(`Replay failed: ${e.message}`);
        } finally {
            document.getElementById('trigger-replay-btn').disabled = false;
            document.getElementById('trigger-replay-btn').innerText = 'Replay from Here';
        }
    });

    // Add Tab Click listener for Time Travel to refresh checkpoints
    document.querySelector('[data-tab="time-travel-section"]').addEventListener('click', renderTimeTravel);

});
