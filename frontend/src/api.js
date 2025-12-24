/**
 * API Client - Chamadas ao backend
 */

// Em produção, o frontend roda na 7200 e o backend na 7201
// Em desenvolvimento com Vite, o proxy redireciona /api para 7201
const isDev = import.meta.env.DEV;
const API_BASE = isDev ? '/api' : 'http://localhost:7201/api';

// Helper para fazer requests
async function request(endpoint, options = {}) {
    const url = `${API_BASE}${endpoint}`;

    const config = {
        headers: {
            'Content-Type': 'application/json',
            ...options.headers,
        },
        ...options,
    };

    if (options.body && typeof options.body === 'object') {
        config.body = JSON.stringify(options.body);
    }

    const response = await fetch(url, config);

    if (!response.ok) {
        const error = await response.json().catch(() => ({ detail: 'Erro desconhecido' }));
        throw new Error(error.detail || 'Erro na requisição');
    }

    return response.json();
}

// ============================================
// Temas
// ============================================

export async function getThemes() {
    return request('/themes');
}

export async function getTheme(themeName) {
    return request(`/themes/${encodeURIComponent(themeName)}`);
}

export async function updatePlaylistOrder(themeName, tracks) {
    return request(`/themes/${encodeURIComponent(themeName)}/order`, {
        method: 'PUT',
        body: { tracks },
    });
}

export async function reloadThemes() {
    return request('/themes/reload', { method: 'POST' });
}

export async function getThemeDurations(themeName) {
    return request(`/themes/${encodeURIComponent(themeName)}/durations`);
}

export async function setPreviewTheme(themeName) {
    return request('/preview/theme', {
        method: 'POST',
        body: { theme_name: themeName },
    });
}

// ============================================
// Streaming
// ============================================

export async function getStreamStatus() {
    return request('/stream/status');
}

export async function startStream(themeName) {
    return request('/stream/start', {
        method: 'POST',
        body: { theme_name: themeName },
    });
}

export async function stopStream() {
    return request('/stream/stop', { method: 'POST' });
}

export async function switchTheme(themeName) {
    return request(`/stream/switch/${encodeURIComponent(themeName)}`, {
        method: 'POST',
    });
}

export async function getNowPlaying() {
    return request('/stream/now-playing');
}

// ============================================
// Configurações
// ============================================

export async function getSettings() {
    return request('/settings');
}

export async function updateSettings(settings) {
    return request('/settings', {
        method: 'PUT',
        body: settings,
    });
}

// ============================================
// Health
// ============================================

export async function healthCheck() {
    return request('/health');
}
