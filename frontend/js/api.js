/**
 * API Service for LitTrend AI
 * Handles REST calls and WebSocket streaming.
 */

let socket = null;
let _pendingEvents = [];  // Buffer events received before WS is open

/**
 * Initiates novel analysis.
 * @param {string} url - The novel URL to analyze.
 * @param {Object} llmParams - Optional parameters (temperature, etc.)
 * @returns {Promise<Object>} {run_id, thread_id}
 */
export async function startAnalysis(url, llmParams = {}) {
    const response = await fetch('/api/v1/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url, llm_params: llmParams }),
    });

    if (!response.ok) {
        let detail = 'Failed to start analysis';
        try { detail = (await response.json()).detail || detail; } catch {}
        throw new Error(detail);
    }

    return response.json();
}

/**
 * Connects to the WebSocket for live updates.
 * Buffers any events that arrive before the socket is open.
 * @param {string} threadId - The thread ID for the run.
 * @param {Function} onEvent - Callback for each event received.
 * @returns {WebSocket}
 */
export function connectWebSocket(threadId, onEvent) {
    if (socket) {
        socket.close();
        socket = null;
    }

    _pendingEvents = [];

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/api/v1/ws/${threadId}`;

    socket = new WebSocket(wsUrl);

    socket.onopen = () => {
        console.log(`[WS] Connected: ${threadId}`);
        // Flush any events that arrived before onopen
        _pendingEvents.forEach(ev => onEvent(ev));
        _pendingEvents = [];
    };

    socket.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            if (socket.readyState === WebSocket.OPEN) {
                onEvent(data);
            } else {
                _pendingEvents.push(data);
            }
        } catch (e) {
            console.error('[WS] Parse error:', e);
        }
    };

    socket.onclose = (ev) => console.log(`[WS] Disconnected (code=${ev.code})`);
    socket.onerror = (err) => console.error('[WS] Error:', err);

    return socket;
}

/**
 * Explicitly disconnects the current WebSocket.
 */
export function disconnectWebSocket() {
    if (socket) {
        socket.close();
        socket = null;
    }
    _pendingEvents = [];
}

/**
 * Checks the status of the Qdrant connection.
 */
export async function fetchHealthQdrant() {
    try {
        const response = await fetch('/api/v1/health/qdrant');
        if (!response.ok) return { status: 'disconnected' };
        return response.json();
    } catch {
        return { status: 'disconnected' };
    }
}

export async function fetchRuns() {
    const response = await fetch('/api/v1/runs');
    if (!response.ok) throw new Error('Failed to fetch runs');
    return response.json();
}

export async function fetchRun(runId) {
    const response = await fetch(`/api/v1/runs/${runId}`);
    if (!response.ok) throw new Error('Failed to fetch run detail');
    return response.json();
}

export async function fetchCheckpoints(threadId) {
    const response = await fetch(`/api/v1/checkpoints/${threadId}`);
    if (!response.ok) throw new Error('Failed to fetch checkpoints');
    return response.json();
}

export async function postReplay(payload) {
    const response = await fetch('/api/v1/checkpoints/replay', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    });
    if (!response.ok) throw new Error('Replay failed');
    return response.json();
}
