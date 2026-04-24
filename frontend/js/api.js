

















/**
 * API Service for LitTrend AI
 * Handles REST calls and WebSocket streaming.
 */

let socket = null;

/**
 * Initiates novel analysis.
 * @param {string} url - The novel URL to analyze.
 * @param {Object} llmParams - Optional parameters (temperature, etc.)
 * @returns {Promise<Object>} {run_id, thread_id}
 */
export async function startAnalysis(url, llmParams = {}) {
    const response = await fetch('/api/v1/analyze', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            url: url,
            llm_params: llmParams
        }),
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to start analysis');
    }

    return await response.json();
}

/**
 * Connects to the WebSocket for live updates.
 * @param {string} threadId - The thread ID for the run.
 * @param {Function} onEvent - Callback for each event received.
 */
export function connectWebSocket(threadId, onEvent) {
    if (socket) {
        socket.close();
    }

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/api/v1/ws/${threadId}`;

    socket = new WebSocket(wsUrl);

    socket.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            onEvent(data);
        } catch (e) {
            console.error('Error parsing WebSocket message:', e);
        }
    };

    socket.onopen = () => console.log(`WebSocket connected: ${threadId}`);
    socket.onclose = () => console.log('WebSocket disconnected');
    socket.onerror = (error) => console.error('WebSocket error:', error);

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
}

/**
 * Checks the status of the Qdrant connection.
 */
export async function fetchHealthQdrant() {
    try {
        const response = await fetch('/api/v1/health/qdrant');
        if (!response.ok) return { status: 'disconnected' };
        return await response.json();
    } catch (e) {
        return { status: 'disconnected' };
    }
}

// Stubs for future stories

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
