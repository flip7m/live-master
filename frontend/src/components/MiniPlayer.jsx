/**
 * MiniPlayer - Mini player mostrando música atual com progresso
 */
import React, { useState, useEffect } from 'react';
import { getNowPlaying } from '../api';

export default function MiniPlayer({ isLive }) {
    const [nowPlaying, setNowPlaying] = useState(null);

    useEffect(() => {
        if (!isLive) {
            setNowPlaying(null);
            return;
        }

        // Buscar imediatamente
        fetchNowPlaying();

        // Polling a cada 1 segundo quando ao vivo
        const interval = setInterval(fetchNowPlaying, 1000);
        return () => clearInterval(interval);
    }, [isLive]);

    async function fetchNowPlaying() {
        try {
            const data = await getNowPlaying();
            setNowPlaying(data);
        } catch (error) {
            // Silenciar erros
        }
    }

    // Não mostrar se não está ao vivo ou não tem dados
    if (!isLive || !nowPlaying || !nowPlaying.playing) {
        return null;
    }

    return (
        <div className="mini-player glass-card p-4 mt-4">
            {/* Header */}
            <div className="flex items-center gap-3 mb-3">
                <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-primary-500 to-primary-700 flex items-center justify-center">
                    <span className="text-lg">🎵</span>
                </div>
                <div className="flex-1 min-w-0">
                    <p className="text-xs text-dark-400 mb-0.5">Tocando Agora</p>
                    <p className="text-sm font-medium text-white truncate" title={nowPlaying.track_name}>
                        {nowPlaying.track_name}
                    </p>
                </div>
                <div className="text-xs text-dark-400">
                    {nowPlaying.track_index}/{nowPlaying.total_tracks}
                </div>
            </div>

            {/* Progress Bar */}
            <div className="mb-2">
                <div className="h-1.5 bg-dark-700 rounded-full overflow-hidden">
                    <div
                        className="h-full bg-gradient-to-r from-primary-500 to-primary-400 rounded-full transition-all duration-1000 ease-linear"
                        style={{ width: `${nowPlaying.progress_percent}%` }}
                    />
                </div>
            </div>

            {/* Time */}
            <div className="flex justify-between text-xs text-dark-400">
                <span>{nowPlaying.current_time_formatted}</span>
                <span>{nowPlaying.duration_formatted}</span>
            </div>

            {/* Visual Equalizer Effect */}
            <div className="flex items-end gap-0.5 justify-center mt-3 h-4">
                {[1, 2, 3, 4, 5, 6, 7].map((i) => (
                    <div
                        key={i}
                        className="w-1 bg-primary-500 rounded-full animate-equalizer"
                        style={{
                            height: `${20 + Math.random() * 80}%`,
                            animationDelay: `${i * 0.1}s`,
                        }}
                    />
                ))}
            </div>

            {/* CSS for equalizer animation */}
            <style>{`
        @keyframes equalizer {
          0%, 100% { height: 20%; }
          50% { height: 100%; }
        }
        .animate-equalizer {
          animation: equalizer 0.8s ease-in-out infinite;
        }
      `}</style>
        </div>
    );
}
