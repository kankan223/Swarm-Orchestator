/**
 * Control Rail Component - Neural Cartography Design
 * Bottom control rail with action buttons for swarm operations
 */

'use client';

import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Plus, Upload, Play, Pause, Zap, Download, ChevronDown } from 'lucide-react';

interface ControlRailProps {
  isSwarmRunning?: boolean;
  hasEvent?: boolean;
  hasParticipants?: boolean;
  onCreateEvent?: () => void;
  onUploadCSV?: () => void;
  onRunSwarm?: () => void;
  onPauseSwarm?: () => void;
  onAddConflict?: () => void;
  onExport?: (type: 'schedule' | 'logs' | 'report') => void;
  className?: string;
}

export default function ControlRail({
  isSwarmRunning = false,
  hasEvent = false,
  hasParticipants = false,
  onCreateEvent,
  onUploadCSV,
  onRunSwarm,
  onPauseSwarm,
  onAddConflict,
  onExport,
  className = ''
}: ControlRailProps) {
  const [showExportMenu, setShowExportMenu] = useState(false);

  const handleExportClick = (type: 'schedule' | 'logs' | 'report') => {
    onExport?.(type);
    setShowExportMenu(false);
  };

  return (
    <motion.div
      className={`fixed bottom-0 left-0 right-0 z-40 bg-bg-surface/90 backdrop-blur-xl border-t border-border-subtle ${className}`}
      initial={{ y: 100 }}
      animate={{ y: 0 }}
      transition={{ duration: 0.3, delay: 0.4 }}
    >
      <div className="flex items-center justify-center px-6 py-3">
        <div className="flex items-center space-x-3">
          {/* CREATE EVENT */}
          <motion.button
            onClick={onCreateEvent}
            className="control-button ghost cyan"
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
          >
            <Plus size={14} className="inline mr-2" />
            CREATE EVENT
          </motion.button>

          {/* UPLOAD CSV */}
          <motion.button
            onClick={onUploadCSV}
            className="control-button ghost violet"
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
          >
            <Upload size={14} className="inline mr-2" />
            UPLOAD CSV
          </motion.button>

          {/* RUN SWARM / PAUSE SWARM */}
          <motion.button
            onClick={isSwarmRunning ? onPauseSwarm : onRunSwarm}
            disabled={!hasEvent || !hasParticipants}
            className={`control-button ${isSwarmRunning ? 'warning' : 'primary'} ${
              !hasEvent || !hasParticipants ? 'opacity-50 cursor-not-allowed' : ''
            }`}
            whileHover={hasEvent && hasParticipants ? { scale: 1.02 } : {}}
            whileTap={hasEvent && hasParticipants ? { scale: 0.98 } : {}}
          >
            {isSwarmRunning ? (
              <>
                <Pause size={14} className="inline mr-2" />
                PAUSE SWARM
              </>
            ) : (
              <>
                <Play size={14} className="inline mr-2" />
                RUN SWARM ▶
              </>
            )}
          </motion.button>

          {/* ADD CONFLICT */}
          <motion.button
            onClick={onAddConflict}
            disabled={!isSwarmRunning}
            className={`control-button warning ${
              !isSwarmRunning ? 'opacity-50 cursor-not-allowed' : ''
            }`}
            whileHover={isSwarmRunning ? { scale: 1.02 } : {}}
            whileTap={isSwarmRunning ? { scale: 0.98 } : {}}
          >
            <Zap size={14} className="inline mr-2" />
            ADD CONFLICT
          </motion.button>

          {/* EXPORT */}
          <div className="relative">
            <motion.button
              onClick={() => setShowExportMenu(!showExportMenu)}
              className="control-button ghost"
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
            >
              <Download size={14} className="inline mr-2" />
              EXPORT
              <ChevronDown 
                size={12} 
                className={`inline ml-1 transition-transform duration-200 ${
                  showExportMenu ? 'rotate-180' : ''
                }`} 
              />
            </motion.button>

            <AnimatePresence>
              {showExportMenu && (
                <motion.div
                  className="absolute bottom-full left-0 mb-2 glass-panel rounded-lg py-2 min-w-[160px]"
                  initial={{ opacity: 0, scale: 0.95, y: 10 }}
                  animate={{ opacity: 1, scale: 1, y: 0 }}
                  exit={{ opacity: 0, scale: 0.95, y: 10 }}
                  transition={{ duration: 0.2 }}
                >
                  <button
                    onClick={() => handleExportClick('schedule')}
                    className="w-full px-4 py-2 text-left text-sm text-text-secondary hover:text-text-primary hover:bg-bg-overlay transition-colors"
                  >
                    Export Schedule (CSV)
                  </button>
                  <button
                    onClick={() => handleExportClick('logs')}
                    className="w-full px-4 py-2 text-left text-sm text-text-secondary hover:text-text-primary hover:bg-bg-overlay transition-colors"
                  >
                    Export Logs
                  </button>
                  <button
                    onClick={() => handleExportClick('report')}
                    className="w-full px-4 py-2 text-left text-sm text-text-secondary hover:text-text-primary hover:bg-bg-overlay transition-colors"
                  >
                    Export Participant Report
                  </button>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        </div>
      </div>

      {/* Status Indicator */}
      <AnimatePresence>
        {isSwarmRunning && (
          <motion.div
            className="absolute top-0 left-1/2 transform -translate-x-1/2 -translate-y-full"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 10 }}
          >
            <div className="bg-status-success/20 border border-status-success/50 rounded-full px-3 py-1 flex items-center space-x-2">
              <div className="w-2 h-2 bg-status-success rounded-full animate-pulse-slow" />
              <span className="text-xs font-mono text-status-success uppercase tracking-wider">
                Swarm Running
              </span>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
