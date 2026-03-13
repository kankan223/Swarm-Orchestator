'use client';

import React, { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface Session {
  id: string;
  title: string;
  speaker?: string;
  room: string;
  startTime: Date;
  endTime: Date;
  track: string;
  color: string;
  hasConflict?: boolean;
  conflictReason?: string;
}

interface Room {
  id: string;
  name: string;
  capacity: number;
}

interface GanttChartProps {
  sessions: Session[];
  rooms: Room[];
  onSessionClick?: (session: Session) => void;
  onSessionMove?: (sessionId: string, newRoomId: string, newStartTime: Date) => void;
  onConflictResolve?: (sessionId: string) => void;
  className?: string;
}

export default function GanttChart({
  sessions,
  rooms,
  onSessionClick,
  onSessionMove,
  onConflictResolve,
  className = ''
}: GanttChartProps) {
  const [draggedSession, setDraggedSession] = useState<Session | null>(null);
  const [hoveredSession, setHoveredSession] = useState<string | null>(null);
  const [selectedSession, setSelectedSession] = useState<string | null>(null);
  const [timeRange, setTimeRange] = useState({ start: 9, end: 18 }); // 9 AM to 6 PM
  const [currentTime, setCurrentTime] = useState(new Date());
  const chartRef = useRef<HTMLDivElement>(null);

  // Calculate time slots
  const timeSlots = [];
  for (let hour = timeRange.start; hour <= timeRange.end; hour++) {
    timeSlots.push(hour);
  }

  // Calculate session position and width
  const calculateSessionPosition = (session: Session) => {
    const startHour = session.startTime.getHours();
    const startMinute = session.startTime.getMinutes();
    const endHour = session.endTime.getHours();
    const endMinute = session.endTime.getMinutes();
    
    const startOffset = (startHour - timeRange.start) * 60 + startMinute;
    const duration = (endHour - startHour) * 60 + endMinute - startMinute;
    
    const totalMinutes = (timeRange.end - timeRange.start) * 60;
    const leftPercent = (startOffset / totalMinutes) * 100;
    const widthPercent = (duration / totalMinutes) * 100;
    
    return { left: leftPercent, width: widthPercent };
  };

  // Handle drag start
  const handleDragStart = (session: Session) => {
    setDraggedSession(session);
  };

  // Handle drag over
  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
  };

  // Handle drop
  const handleDrop = (e: React.DragEvent, roomId: string, targetTime: number) => {
    e.preventDefault();
    if (!draggedSession) return;

    const newStartTime = new Date();
    newStartTime.setHours(targetTime, 0, 0, 0);
    
    const duration = draggedSession.endTime.getTime() - draggedSession.startTime.getTime();
    const newEndTime = new Date(newStartTime.getTime() + duration);

    onSessionMove?.(draggedSession.id, roomId, newStartTime);
    setDraggedSession(null);
  };

  // Format time display
  const formatTime = (hour: number) => {
    const period = hour >= 12 ? 'PM' : 'AM';
    const displayHour = hour > 12 ? hour - 12 : hour === 0 ? 12 : hour;
    return `${displayHour}:00 ${period}`;
  };

  // Check for conflicts
  const hasConflict = (session: Session) => {
    return session.hasConflict || sessions.some(other => 
      other.id !== session.id &&
      other.room === session.room &&
      ((other.startTime <= session.startTime && other.endTime > session.startTime) ||
       (other.startTime < session.endTime && other.endTime >= session.endTime))
    );
  };

  // Update current time
  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentTime(new Date());
    }, 60000); // Update every minute

    return () => clearInterval(timer);
  }, []);

  // Calculate current time position
  const getCurrentTimePosition = () => {
    const currentHour = currentTime.getHours();
    const currentMinute = currentTime.getMinutes();
    
    if (currentHour < timeRange.start || currentHour > timeRange.end) {
      return null;
    }
    
    const offset = (currentHour - timeRange.start) * 60 + currentMinute;
    const totalMinutes = (timeRange.end - timeRange.start) * 60;
    return (offset / totalMinutes) * 100;
  };

  return (
    <div ref={chartRef} className={`glass-panel rounded-xl p-6 ${className}`}>
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-h2 text-text-primary">Schedule Timeline</h3>
        <div className="flex items-center space-x-4">
          <div className="flex items-center space-x-2 text-xs text-text-muted">
            <div className="w-3 h-3 bg-status-success rounded-full" />
            <span>No Conflict</span>
          </div>
          <div className="flex items-center space-x-2 text-xs text-text-muted">
            <div className="w-3 h-3 bg-status-error rounded-full" />
            <span>Conflict</span>
          </div>
        </div>
      </div>

      {/* Time Header */}
      <div className="flex mb-4">
        <div className="w-32 text-xs font-mono text-text-muted">Rooms</div>
        <div className="flex-1 flex">
          {timeSlots.map((hour, index) => (
            <div
              key={hour}
              className="flex-1 text-xs font-mono text-text-muted text-center border-r border-border-subtle last:border-r-0"
            >
              {formatTime(hour)}
            </div>
          ))}
        </div>
      </div>

      {/* Schedule Grid */}
      <div className="space-y-2">
        {rooms.map((room) => (
          <div key={room.id} className="flex">
            {/* Room Name */}
            <div className="w-32 py-4 pr-4">
              <div className="text-sm font-display text-text-primary truncate">
                {room.name}
              </div>
              <div className="text-xs text-text-muted">
                Capacity: {room.capacity}
              </div>
            </div>

            {/* Time Slots */}
            <div className="flex-1 relative h-16 bg-bg-elevated rounded-lg border border-border-subtle">
              {/* Grid Lines */}
              {timeSlots.map((_, index) => (
                <div
                  key={index}
                  className="absolute top-0 bottom-0 border-r border-border-subtle"
                  style={{
                    left: `${(index / timeSlots.length) * 100}%`,
                    width: `${(1 / timeSlots.length) * 100}%`
                  }}
                />
              ))}

              {/* Sessions */}
              {sessions
                .filter(session => session.room === room.id)
                .map((session) => {
                  const position = calculateSessionPosition(session);
                  const conflict = hasConflict(session);
                  
                  return (
                    <motion.div
                      key={session.id}
                      className={`absolute top-2 bottom-2 rounded-lg cursor-pointer transition-all duration-200 ${
                        conflict 
                          ? 'bg-status-error/20 border-2 border-status-error animate-conflict-flash' 
                          : 'bg-agent-scheduler/20 border border-agent-scheduler/50'
                      } ${
                        hoveredSession === session.id ? 'z-10 shadow-lg' : ''
                      } ${
                        selectedSession === session.id ? 'ring-2 ring-agent-scheduler' : ''
                      }`}
                      style={{
                        left: `${position.left}%`,
                        width: `${position.width}%`,
                        backgroundColor: conflict ? undefined : session.color + '20',
                        borderColor: conflict ? undefined : session.color
                      }}
                      draggable
                      onDragStart={() => handleDragStart(session)}
                      onDragOver={handleDragOver}
                      onDrop={(e) => handleDrop(e, room.id, Math.floor(session.startTime.getHours()))}
                      onMouseEnter={() => setHoveredSession(session.id)}
                      onMouseLeave={() => setHoveredSession(null)}
                      onClick={() => {
                        setSelectedSession(session.id);
                        onSessionClick?.(session);
                      }}
                      whileHover={{ scale: 1.02 }}
                      whileTap={{ scale: 0.98 }}
                    >
                      <div className="px-2 py-1 h-full flex flex-col justify-center overflow-hidden">
                        <div className="text-xs font-display text-text-primary truncate">
                          {session.title}
                        </div>
                        {session.speaker && (
                          <div className="text-xs text-text-muted truncate">
                            {session.speaker}
                          </div>
                        )}
                        {conflict && (
                          <div className="text-xs text-status-error font-mono mt-1">
                            ⚠ Conflict
                          </div>
                        )}
                      </div>

                      {/* Hover Tooltip */}
                      <AnimatePresence>
                        {hoveredSession === session.id && (
                          <motion.div
                            initial={{ opacity: 0, y: 10 }}
                            animate={{ opacity: 1, y: 0 }}
                            exit={{ opacity: 0, y: 10 }}
                            className="absolute bottom-full left-0 mb-2 p-3 glass-panel rounded-lg text-xs z-50 min-w-max"
                          >
                            <div className="font-display text-text-primary mb-1">
                              {session.title}
                            </div>
                            {session.speaker && (
                              <div className="text-text-muted mb-1">
                                Speaker: {session.speaker}
                              </div>
                            )}
                            <div className="text-text-muted mb-1">
                              {session.startTime.toLocaleTimeString()} - {session.endTime.toLocaleTimeString()}
                            </div>
                            <div className="text-text-muted mb-1">
                              Track: {session.track}
                            </div>
                            {conflict && (
                              <div className="text-status-error font-mono">
                                {session.conflictReason || 'Scheduling conflict detected'}
                              </div>
                            )}
                          </motion.div>
                        )}
                      </AnimatePresence>
                    </motion.div>
                  );
                })}

              {/* Current Time Indicator */}
              {getCurrentTimePosition() !== null && (
                <motion.div
                  className="absolute top-0 bottom-0 w-0.5 bg-status-warning z-20"
                  style={{ left: `${getCurrentTimePosition()}%` }}
                  initial={{ opacity: 0 }}
                  animate={{ opacity: [0, 1, 0.7, 1] }}
                  transition={{ duration: 1, repeat: Infinity }}
                >
                  <div className="absolute -top-1 -left-2 w-4 h-4 bg-status-warning rounded-full animate-pulse-slow" />
                </motion.div>
              )}
            </div>
          </div>
        ))}
      </div>

      {/* Legend */}
      <div className="flex items-center justify-center mt-6 space-x-6 text-xs text-text-muted">
        <div className="flex items-center space-x-2">
          <div className="w-3 h-3 bg-agent-scheduler/20 border border-agent-scheduler/50 rounded" />
          <span>Scheduled Session</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-3 h-3 bg-status-error/20 border-2 border-status-error rounded animate-conflict-flash" />
          <span>Conflict Detected</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-3 h-3 bg-status-warning rounded-full animate-pulse-slow" />
          <span>Current Time</span>
        </div>
      </div>

      {/* Dragging Overlay */}
      <AnimatePresence>
        {draggedSession && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/20 z-50 flex items-center justify-center pointer-events-none"
          >
            <div className="glass-panel rounded-lg p-4">
              <div className="text-sm text-text-primary mb-2">
                Dragging: {draggedSession.title}
              </div>
              <div className="text-xs text-text-muted">
                Drop on a new time slot to reschedule
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
