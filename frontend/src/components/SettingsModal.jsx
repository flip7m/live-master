/**
 * SettingsModal - Modal de configurações RTMP
 */
import React, { useState, useEffect } from 'react';
import { getSettings, updateSettings } from '../api';

export default function SettingsModal({ isOpen, onClose }) {
    const [settings, setSettings] = useState({
        rtmp_url: 'rtmp://a.rtmp.youtube.com/live2',
        stream_key: '',
        quality: '720p',
    });
    const [loading, setLoading] = useState(false);
    const [saving, setSaving] = useState(false);
    const [message, setMessage] = useState(null);
    const [showKey, setShowKey] = useState(false);

    useEffect(() => {
        if (isOpen) {
            loadSettings();
        }
    }, [isOpen]);

    async function loadSettings() {
        setLoading(true);
        try {
            const data = await getSettings();
            setSettings(data);
        } catch (error) {
            setMessage({ type: 'error', text: error.message });
        } finally {
            setLoading(false);
        }
    }

    async function handleSave() {
        setSaving(true);
        setMessage(null);
        try {
            await updateSettings(settings);
            setMessage({ type: 'success', text: 'Configurações salvas!' });
            setTimeout(() => {
                onClose();
            }, 1500);
        } catch (error) {
            setMessage({ type: 'error', text: error.message });
        } finally {
            setSaving(false);
        }
    }

    if (!isOpen) return null;

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 modal-overlay">
            <div
                className="absolute inset-0"
                onClick={onClose}
            />

            <div className="glass-card relative w-full max-w-lg p-6 animate-fade-in">
                {/* Header */}
                <div className="flex items-center justify-between mb-6">
                    <h2 className="text-xl font-semibold flex items-center gap-2">
                        <span>⚙️</span>
                        Configurações de Stream
                    </h2>
                    <button
                        onClick={onClose}
                        className="text-dark-400 hover:text-white transition-colors"
                    >
                        <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                        </svg>
                    </button>
                </div>

                {loading ? (
                    <div className="text-center py-8">
                        <div className="animate-spin text-4xl">⚙️</div>
                        <p className="text-dark-400 mt-2">Carregando...</p>
                    </div>
                ) : (
                    <>
                        {/* Form */}
                        <div className="space-y-4">
                            {/* URL RTMP */}
                            <div>
                                <label className="block text-sm font-medium text-dark-300 mb-2">
                                    URL RTMP
                                </label>
                                <input
                                    type="text"
                                    value={settings.rtmp_url}
                                    onChange={(e) => setSettings({ ...settings, rtmp_url: e.target.value })}
                                    className="input-field w-full"
                                    placeholder="rtmp://a.rtmp.youtube.com/live2"
                                />
                            </div>

                            {/* Stream Key */}
                            <div>
                                <label className="block text-sm font-medium text-dark-300 mb-2">
                                    Stream Key
                                </label>
                                <div className="relative">
                                    <input
                                        type={showKey ? 'text' : 'password'}
                                        value={settings.stream_key}
                                        onChange={(e) => setSettings({ ...settings, stream_key: e.target.value })}
                                        className="input-field w-full pr-12"
                                        placeholder="xxxx-xxxx-xxxx-xxxx"
                                    />
                                    <button
                                        type="button"
                                        onClick={() => setShowKey(!showKey)}
                                        className="absolute right-3 top-1/2 -translate-y-1/2 text-dark-400 hover:text-white"
                                    >
                                        {showKey ? '🙈' : '👁️'}
                                    </button>
                                </div>
                                <p className="text-xs text-dark-500 mt-1">
                                    Obtenha no YouTube Studio → Transmitir ao vivo → Configurações de transmissão
                                </p>
                            </div>

                            {/* Qualidade */}
                            <div>
                                <label className="block text-sm font-medium text-dark-300 mb-2">
                                    Qualidade
                                </label>
                                <div className="space-y-2">
                                    <label className="flex items-center gap-3 cursor-pointer">
                                        <input
                                            type="radio"
                                            name="quality"
                                            value="720p"
                                            checked={settings.quality === '720p'}
                                            onChange={(e) => setSettings({ ...settings, quality: e.target.value })}
                                            className="w-4 h-4 text-primary-500"
                                        />
                                        <span>720p 30fps</span>
                                        <span className="text-xs text-green-400 bg-green-400/10 px-2 py-0.5 rounded">
                                            Recomendado
                                        </span>
                                    </label>
                                    <label className="flex items-center gap-3 cursor-pointer">
                                        <input
                                            type="radio"
                                            name="quality"
                                            value="1080p"
                                            checked={settings.quality === '1080p'}
                                            onChange={(e) => setSettings({ ...settings, quality: e.target.value })}
                                            className="w-4 h-4 text-primary-500"
                                        />
                                        <span>1080p 30fps</span>
                                        <span className="text-xs text-dark-400">Requer mais CPU</span>
                                    </label>
                                </div>
                            </div>
                        </div>

                        {/* Message */}
                        {message && (
                            <div className={`mt-4 p-3 rounded-lg text-sm ${message.type === 'success'
                                    ? 'bg-green-500/10 text-green-400 border border-green-500/20'
                                    : 'bg-red-500/10 text-red-400 border border-red-500/20'
                                }`}>
                                {message.text}
                            </div>
                        )}

                        {/* Actions */}
                        <div className="flex gap-3 mt-6">
                            <button
                                onClick={onClose}
                                className="flex-1 py-3 px-4 rounded-lg bg-dark-700 hover:bg-dark-600 transition-colors"
                            >
                                Cancelar
                            </button>
                            <button
                                onClick={handleSave}
                                disabled={saving}
                                className="flex-1 py-3 px-4 rounded-lg btn-primary text-white font-medium disabled:opacity-50"
                            >
                                {saving ? 'Salvando...' : '💾 Salvar'}
                            </button>
                        </div>
                    </>
                )}
            </div>
        </div>
    );
}
