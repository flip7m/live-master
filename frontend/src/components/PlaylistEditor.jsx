/**
 * PlaylistEditor - Lista de músicas com drag-and-drop e durações
 */
import React from 'react';
import {
    DndContext,
    closestCenter,
    KeyboardSensor,
    PointerSensor,
    useSensor,
    useSensors,
} from '@dnd-kit/core';
import {
    arrayMove,
    SortableContext,
    sortableKeyboardCoordinates,
    useSortable,
    verticalListSortingStrategy,
} from '@dnd-kit/sortable';
import { CSS } from '@dnd-kit/utilities';

// Item individual da playlist
function SortableTrack({ track, index, isPlaying, duration }) {
    const {
        attributes,
        listeners,
        setNodeRef,
        transform,
        transition,
        isDragging,
    } = useSortable({ id: track });

    const style = {
        transform: CSS.Transform.toString(transform),
        transition,
        opacity: isDragging ? 0.5 : 1,
    };

    return (
        <div
            ref={setNodeRef}
            style={style}
            className={`playlist-item ${isPlaying ? 'playing' : ''} ${isDragging ? 'dragging' : ''}`}
        >
            {/* Drag handle */}
            <button
                {...attributes}
                {...listeners}
                className="drag-handle text-dark-400 hover:text-dark-300 focus:outline-none"
            >
                <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                    <path d="M7 2a2 2 0 1 0 .001 4.001A2 2 0 0 0 7 2zm0 6a2 2 0 1 0 .001 4.001A2 2 0 0 0 7 8zm0 6a2 2 0 1 0 .001 4.001A2 2 0 0 0 7 14zm6-8a2 2 0 1 0-.001-4.001A2 2 0 0 0 13 6zm0 2a2 2 0 1 0 .001 4.001A2 2 0 0 0 13 8zm0 6a2 2 0 1 0 .001 4.001A2 2 0 0 0 13 14z" />
                </svg>
            </button>

            {/* Número */}
            <span className="text-dark-400 text-sm w-6">{String(index + 1).padStart(2, '0')}</span>

            {/* Ícone de música / playing */}
            {isPlaying ? (
                <span className="text-primary-400 animate-pulse">▶</span>
            ) : (
                <span className="text-dark-500">♪</span>
            )}

            {/* Nome da música */}
            <span className="flex-1 truncate text-sm">
                {track.replace('.mp3', '')}
            </span>

            {/* Duração - alinhado à direita */}
            {duration && (
                <span className="text-dark-500 text-xs ml-2">
                    {duration}
                </span>
            )}
        </div>
    );
}

export default function PlaylistEditor({ tracks, onReorder, currentTrack, durations }) {
    const sensors = useSensors(
        useSensor(PointerSensor),
        useSensor(KeyboardSensor, {
            coordinateGetter: sortableKeyboardCoordinates,
        })
    );

    function handleDragEnd(event) {
        const { active, over } = event;

        if (active.id !== over.id) {
            const oldIndex = tracks.indexOf(active.id);
            const newIndex = tracks.indexOf(over.id);
            const newOrder = arrayMove(tracks, oldIndex, newIndex);
            onReorder(newOrder);
        }
    }

    if (!tracks || tracks.length === 0) {
        return (
            <div className="text-center py-8 text-dark-400">
                <div className="text-4xl mb-2">🎵</div>
                <p>Nenhuma música encontrada</p>
            </div>
        );
    }

    return (
        <DndContext
            sensors={sensors}
            collisionDetection={closestCenter}
            onDragEnd={handleDragEnd}
        >
            <SortableContext items={tracks} strategy={verticalListSortingStrategy}>
                <div className="space-y-2 h-full overflow-y-auto pr-2">
                    {tracks.map((track, index) => (
                        <SortableTrack
                            key={track}
                            track={track}
                            index={index}
                            isPlaying={currentTrack === track}
                            duration={durations?.[track]?.formatted}
                        />
                    ))}
                </div>
            </SortableContext>
        </DndContext>
    );
}
