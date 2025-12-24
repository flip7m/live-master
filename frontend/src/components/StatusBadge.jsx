/**
 * StatusBadge - Indicador visual do status da transmissão
 */
import React from 'react';

export default function StatusBadge({ status }) {
    const statusConfig = {
        offline: {
            label: '🔴 Offline',
            className: 'status-offline',
            dot: 'bg-red-500',
        },
        connecting: {
            label: '🟡 Conectando...',
            className: 'status-connecting',
            dot: 'bg-yellow-500 animate-pulse',
        },
        live: {
            label: '🟢 Ao Vivo',
            className: 'status-live',
            dot: 'bg-green-500 live-pulse',
        },
        error: {
            label: '⚠️ Erro',
            className: 'status-offline',
            dot: 'bg-red-500',
        },
    };

    const config = statusConfig[status] || statusConfig.offline;

    return (
        <div className={`status-badge ${config.className}`}>
            <span className={`w-3 h-3 rounded-full ${config.dot}`}></span>
            <span>{config.label}</span>
        </div>
    );
}
