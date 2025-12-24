/**
 * VideoPreview - Player de preview com mini player
 */
import React, { useRef, useEffect, useState } from 'react';

const API_BASE = import.meta.env.DEV ? '' : 'http://localhost:7201';

export default function VideoPreview({ themeName, tracks, durations }) {
    const videoRef = useRef(null);
    const [isLoading, setIsLoading] = useState(true);
    const [hasError, setHasError] = useState(false);
    const [previewTime, setPreviewTime] = useState(0);
    const [currentTrackIndex, setCurrentTrackIndex] = useState(0);

    const videoUrl = React.useMemo(() => {
        return themeName
            ? `${API_BASE}/api/themes/${encodeURIComponent(themeName)}/video?t=${Date.now()}`
            : null;
    }, [themeName]);

    useEffect(() => {
        setIsLoading(true);
        setHasError(false);
        setPreviewTime(0);
        setCurrentTrackIndex(0);
    }, [themeName]);

    // Simular progresso
    useEffect(() => {
        if (!tracks || tracks.length === 0) return;

        const interval = setInterval(() => {
            setPreviewTime(prev => {
                // Usar duração real se disponível, senão 180s
                const currentTrack = tracks[currentTrackIndex];
                const trackDuration = durations?.[currentTrack]?.seconds || 180;

                const newTime = prev + 1;
                if (newTime >= trackDuration) {
                    setCurrentTrackIndex(i => (i + 1) % tracks.length);
                    return 0;
                }
                return newTime;
            });
        }, 1000);

        return () => clearInterval(interval);
    }, [tracks, currentTrackIndex, durations]);

    const handleLoadedData = () => {
        setIsLoading(false);
        setHasError(false);
    };

    const handleError = () => {
        setIsLoading(false);
        setHasError(true);
    };

    const formatTime = (seconds) => {
        const mins = Math.floor(seconds / 60);
        const secs = Math.floor(seconds % 60);
        return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
    };

    const currentTrack = tracks && tracks.length > 0
        ? tracks[currentTrackIndex]?.replace('.mp3', '') || ''
        : '';

    const currentTrackDuration = tracks && durations
        ? durations[tracks[currentTrackIndex]]?.seconds || 180
        : 180;

    const progress = (previewTime / currentTrackDuration) * 100;

    if (!themeName) {
        return (
            <div className="video-preview">
                <div className="absolute inset-0 flex flex-col items-center justify-center text-center p-4">
                    <div className="text-6xl mb-4 opacity-50">🎬</div>
                    <h3 className="text-lg font-semibold text-dark-400">Selecione um tema</h3>
                </div>
            </div>
        );
    }

    return (
        <div className="video-preview relative">
            {/* Video */}
            <video
                ref={videoRef}
                key={videoUrl}
                src={videoUrl}
                autoPlay
                loop
                muted
                playsInline
                onLoadedData={handleLoadedData}
                onError={handleError}
                className={`w-full h-full object-cover transition-opacity duration-300 ${isLoading || hasError ? 'opacity-0' : 'opacity-100'
                    }`}
            />

            {/* Loading */}
            {isLoading && !hasError && (
                <div className="absolute inset-0 flex flex-col items-center justify-center bg-dark-900/80">
                    <div className="text-4xl animate-spin mb-3">⏳</div>
                    <p className="text-dark-400 text-sm">Carregando...</p>
                </div>
            )}

            {/* Error */}
            {hasError && (
                <div className="absolute inset-0 flex flex-col items-center justify-center bg-dark-900/80">
                    <div className="text-4xl mb-3">⚠️</div>
                    <p className="text-dark-400 text-sm">Erro ao carregar</p>
                </div>
            )}

            {/* Mini Player - Minimalista igual ao preview */}
            {!isLoading && !hasError && currentTrack && (
                <div className="absolute top-2 left-1/2 -translate-x-1/2 w-[260px]">
                    <div className="bg-white/85 rounded-lg px-3 py-2 flex items-center gap-2">
                        {/* Ícone Play */}
                        <span className="text-gray-800 text-sm">▶</span>

                        {/* Info */}
                        <div className="flex-1 min-w-0">
                            <p className="text-[11px] text-gray-900 truncate font-medium">
                                {currentTrack.length > 28 ? currentTrack.slice(0, 28) + '…' : currentTrack}
                            </p>
                            {/* Barra + Tempo em linha */}
                            <div className="flex items-center gap-2 mt-1">
                                <div className="flex-1 h-[3px] bg-black/15 rounded-full overflow-hidden">
                                    <div
                                        className="h-full bg-gray-700 rounded-full transition-all duration-1000"
                                        style={{ width: `${Math.min(progress, 100)}%` }}
                                    />
                                </div>
                                <span className="text-[9px] text-gray-600 whitespace-nowrap font-medium">
                                    {formatTime(previewTime)} / {formatTime(currentTrackDuration)}
                                </span>
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
