/**
 * Dashboard - Tela principal unificada
 * Preview + Playlist + Controles
 */
import React, { useState, useEffect, useCallback } from 'react';
import StatusBadge from './components/StatusBadge';
import VideoPreview from './components/VideoPreview';
import PlaylistEditor from './components/PlaylistEditor';
import SettingsModal from './components/SettingsModal';
import MiniPlayer from './components/MiniPlayer';
import {
    getThemes,
    getStreamStatus,
    startStream,
    stopStream,
    switchTheme,
    updatePlaylistOrder,
    reloadThemes,
    getThemeDurations,
    setPreviewTheme,
} from './api';

export default function Dashboard() {
    // Estados
    const [themes, setThemes] = useState([]);
    const [selectedTheme, setSelectedTheme] = useState(null);
    const [streamStatus, setStreamStatus] = useState({
        is_live: false,
        status: 'offline',
        theme_name: null,
        current_track: null,
        uptime: null,
        error_message: null,
    });
    const [loading, setLoading] = useState(true);
    const [actionLoading, setActionLoading] = useState(false);
    const [showSettings, setShowSettings] = useState(false);
    const [message, setMessage] = useState(null);
    const [playlistChanged, setPlaylistChanged] = useState(false);
    const [durations, setDurations] = useState(null);
    const [totalDuration, setTotalDuration] = useState(null);

    // Carregar dados iniciais
    useEffect(() => {
        loadInitialData();
    }, []);

    // Polling do status a cada 2 segundos quando live
    useEffect(() => {
        const interval = setInterval(() => {
            fetchStatus();
        }, 2000);

        return () => clearInterval(interval);
    }, []);

    // Carregar durações quando tema muda e sincronizar com preview
    useEffect(() => {
        if (selectedTheme?.name) {
            loadDurations(selectedTheme.name);
            // Sincronizar com o preview (porta 7205)
            setPreviewTheme(selectedTheme.name).catch(() => { });
        } else {
            setDurations(null);
            setTotalDuration(null);
        }
    }, [selectedTheme?.name]);

    async function loadDurations(themeName) {
        try {
            const data = await getThemeDurations(themeName);
            setDurations(data.tracks);
            setTotalDuration(data.total_formatted);
        } catch (error) {
            // Silenciar erro
        }
    }

    async function loadInitialData() {
        setLoading(true);
        try {
            const [themesData, statusData] = await Promise.all([
                getThemes(),
                getStreamStatus(),
            ]);

            setThemes(themesData);
            setStreamStatus(statusData);

            // Selecionar primeiro tema ou o tema atual da live
            if (statusData.theme_name) {
                const currentTheme = themesData.find(t => t.name === statusData.theme_name);
                setSelectedTheme(currentTheme || themesData[0] || null);
            } else if (themesData.length > 0) {
                setSelectedTheme(themesData[0]);
            }
        } catch (error) {
            showMessage('error', error.message);
        } finally {
            setLoading(false);
        }
    }

    async function fetchStatus() {
        try {
            const status = await getStreamStatus();
            setStreamStatus(status);
        } catch (error) {
            // Silenciar erros de polling
        }
    }

    function showMessage(type, text) {
        setMessage({ type, text });
        setTimeout(() => setMessage(null), 4000);
    }

    // Handlers
    async function handleStartStream() {
        if (!selectedTheme) {
            showMessage('error', 'Selecione um tema primeiro');
            return;
        }

        // Salvar ordem da playlist se foi modificada
        if (playlistChanged) {
            await handleSaveOrder();
        }

        setActionLoading(true);
        try {
            await startStream(selectedTheme.name);
            showMessage('success', `Transmissão iniciada com tema "${selectedTheme.name}"`);
            await fetchStatus();
        } catch (error) {
            showMessage('error', error.message);
        } finally {
            setActionLoading(false);
        }
    }

    async function handleStopStream() {
        setActionLoading(true);
        try {
            await stopStream();
            showMessage('success', 'Transmissão encerrada');
            await fetchStatus();
        } catch (error) {
            showMessage('error', error.message);
        } finally {
            setActionLoading(false);
        }
    }

    async function handleSwitchTheme(theme) {
        if (!streamStatus.is_live) {
            setSelectedTheme(theme);
            setPlaylistChanged(false);
            return;
        }

        setActionLoading(true);
        try {
            await switchTheme(theme.name);
            setSelectedTheme(theme);
            showMessage('success', `Tema trocado para "${theme.name}"`);
            await fetchStatus();
        } catch (error) {
            showMessage('error', error.message);
        } finally {
            setActionLoading(false);
        }
    }

    function handleReorderPlaylist(newOrder) {
        if (!selectedTheme) return;

        setSelectedTheme({
            ...selectedTheme,
            tracks: newOrder,
        });
        setPlaylistChanged(true);
    }

    async function handleSaveOrder() {
        if (!selectedTheme || !playlistChanged) return;

        try {
            await updatePlaylistOrder(selectedTheme.name, selectedTheme.tracks);
            showMessage('success', 'Ordem da playlist salva!');
            setPlaylistChanged(false);
        } catch (error) {
            showMessage('error', error.message);
        }
    }

    async function handleReloadThemes() {
        try {
            const result = await reloadThemes();
            showMessage('success', result.message);
            await loadInitialData();
        } catch (error) {
            showMessage('error', error.message);
        }
    }

    // Loading state
    if (loading) {
        return (
            <div className="min-h-screen flex items-center justify-center">
                <div className="text-center">
                    <div className="text-6xl animate-bounce">🎬</div>
                    <p className="text-dark-400 mt-4">Carregando Live Streamer...</p>
                </div>
            </div>
        );
    }

    return (
        <div className="min-h-screen p-4 md:p-8">
            {/* Header */}
            <header className="flex items-center justify-between mb-8">
                <div className="flex items-center gap-3">
                    <span className="text-3xl">🎬</span>
                    <h1 className="text-2xl font-bold">Live Streamer</h1>
                </div>

                <button
                    onClick={() => setShowSettings(true)}
                    className="p-3 rounded-lg bg-dark-700 hover:bg-dark-600 transition-colors"
                    title="Configurações"
                >
                    ⚙️
                </button>
            </header>

            {/* Message Toast */}
            {message && (
                <div className={`fixed top-4 right-4 z-50 p-4 rounded-lg shadow-lg animate-slide-in ${message.type === 'success'
                    ? 'bg-green-500/90 text-white'
                    : 'bg-red-500/90 text-white'
                    }`}>
                    {message.text}
                </div>
            )}

            {/* Main Content */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Left Column - Video Preview & Status */}
                <div className="space-y-6">
                    {/* Video Preview */}
                    <div className="glass-card p-4">
                        <VideoPreview
                            themeName={selectedTheme?.name}
                            tracks={selectedTheme?.tracks}
                            durations={durations}
                        />
                    </div>

                    {/* Status Card */}
                    <div className="glass-card p-6">
                        <div className="flex items-center justify-between mb-4">
                            <StatusBadge status={streamStatus.status} />
                            {streamStatus.uptime && (
                                <span className="text-dark-400 text-sm">
                                    ⏱️ {streamStatus.uptime}
                                </span>
                            )}
                        </div>

                        {streamStatus.is_live && (
                            <div className="space-y-2 text-sm">
                                <p className="text-dark-300">
                                    <span className="text-dark-500">Tema:</span>{' '}
                                    <span className="text-white font-medium">{streamStatus.theme_name}</span>
                                </p>
                                {streamStatus.current_track && (
                                    <p className="text-dark-300">
                                        <span className="text-dark-500">Música:</span>{' '}
                                        <span className="text-primary-400">{streamStatus.current_track}</span>
                                    </p>
                                )}
                            </div>
                        )}

                        {streamStatus.error_message && (
                            <p className="text-red-400 text-sm mt-2">
                                ⚠️ {streamStatus.error_message}
                            </p>
                        )}
                    </div>

                    {/* Control Buttons */}
                    <div className="flex gap-4">
                        {!streamStatus.is_live ? (
                            <button
                                onClick={handleStartStream}
                                disabled={actionLoading || !selectedTheme}
                                className="flex-1 py-4 px-6 rounded-xl btn-success text-white font-semibold text-lg disabled:opacity-50 flex items-center justify-center gap-2"
                            >
                                {actionLoading ? (
                                    <>
                                        <span className="animate-spin">⏳</span>
                                        Conectando...
                                    </>
                                ) : (
                                    <>
                                        <span>🟢</span>
                                        INICIAR LIVE
                                    </>
                                )}
                            </button>
                        ) : (
                            <button
                                onClick={handleStopStream}
                                disabled={actionLoading}
                                className="flex-1 py-4 px-6 rounded-xl btn-danger text-white font-semibold text-lg disabled:opacity-50 flex items-center justify-center gap-2"
                            >
                                {actionLoading ? (
                                    <>
                                        <span className="animate-spin">⏳</span>
                                        Parando...
                                    </>
                                ) : (
                                    <>
                                        <span>🔴</span>
                                        PARAR LIVE
                                    </>
                                )}
                            </button>
                        )}
                    </div>

                    {/* Mini Player - mostra quando está ao vivo */}
                    <MiniPlayer isLive={streamStatus.is_live} />
                </div>

                {/* Right Column - Theme & Playlist */}
                <div className="glass-card p-6 flex flex-col h-full min-h-[500px]">
                    {/* Theme Selector */}
                    <div className="flex items-center gap-3 mb-6">
                        <label className="text-dark-400 text-sm">Tema:</label>
                        <select
                            value={selectedTheme?.name || ''}
                            onChange={(e) => {
                                const theme = themes.find(t => t.name === e.target.value);
                                handleSwitchTheme(theme);
                            }}
                            className="input-field flex-1"
                            disabled={actionLoading}
                        >
                            {themes.length === 0 && (
                                <option value="">Nenhum tema encontrado</option>
                            )}
                            {themes.map((theme) => (
                                <option key={theme.name} value={theme.name}>
                                    🎤 {theme.name} ({theme.track_count} músicas)
                                </option>
                            ))}
                        </select>

                        <button
                            onClick={handleReloadThemes}
                            className="p-2 rounded-lg bg-dark-700 hover:bg-dark-600 transition-colors"
                            title="Recarregar temas"
                        >
                            🔄
                        </button>
                    </div>

                    {/* Playlist Header */}
                    <div className="flex items-center justify-between mb-4">
                        <h3 className="font-medium flex items-center gap-2">
                            <span>📋</span>
                            Playlist
                            {totalDuration && (
                                <span className="text-dark-500 text-sm font-normal">
                                    • {totalDuration}
                                </span>
                            )}
                        </h3>

                        {playlistChanged && (
                            <button
                                onClick={handleSaveOrder}
                                className="text-sm px-3 py-1 rounded-lg bg-primary-500/20 text-primary-400 hover:bg-primary-500/30 transition-colors"
                            >
                                💾 Salvar Ordem
                            </button>
                        )}
                    </div>

                    {/* Playlist Editor - expande para preencher */}
                    <div className="flex-1 overflow-hidden">
                        <PlaylistEditor
                            tracks={selectedTheme?.tracks || []}
                            onReorder={handleReorderPlaylist}
                            currentTrack={streamStatus.current_track}
                            durations={durations}
                        />
                    </div>
                </div>
            </div>

            {/* Settings Modal */}
            <SettingsModal
                isOpen={showSettings}
                onClose={() => setShowSettings(false)}
            />

            {/* CSS for animations */}
            <style>{`
        @keyframes slide-in {
          from {
            transform: translateX(100%);
            opacity: 0;
          }
          to {
            transform: translateX(0);
            opacity: 1;
          }
        }
        .animate-slide-in {
          animation: slide-in 0.3s ease-out;
        }
        @keyframes fade-in {
          from { opacity: 0; transform: scale(0.95); }
          to { opacity: 1; transform: scale(1); }
        }
        .animate-fade-in {
          animation: fade-in 0.2s ease-out;
        }
      `}</style>
        </div>
    );
}
