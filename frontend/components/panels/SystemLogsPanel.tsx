/**
 * System Logs Panel - Neural Cartography Design
 * Right panel showing real-time agent activity logs
 */

'use client';

import { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Filter, Pause, Play, Download, ChevronDown } from 'lucide-react';

interface LogEntry {
  id: string;
  agentName: string;
  action: string;
  message: string;
  level: 'info' | 'success' | 'warning' | 'error';
  timestamp: string;
  duration?: number;
}

interface SystemLogsPanelProps {
  logs: LogEntry[];
  className?: string;
}

export default function SystemLogsPanel({ logs, className = '' }: SystemLogsPanelProps) {
  const [filterAgent, setFilterAgent] = useState<string>('all');
  const [isPaused, setIsPaused] = useState(false);
  const [showFilter, setShowFilter] = useState(false);
  const [autoScroll, setAutoScroll] = useState(true);
  const logsEndRef = useRef<HTMLDivElement>(null);
  const logsContainerRef = useRef<HTMLDivElement>(null);

  const agents = Array.from(new Set(logs.map(log => log.agentName)));

  const filteredLogs = logs.filter(log => 
    filterAgent === 'all' || log.agentName.toLowerCase().includes(filterAgent.toLowerCase())
  );

  const scrollToBottom = () => {
    logsEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    if (autoScroll && !isPaused) {
      scrollToBottom();
    }
  }, [logs, autoScroll, isPaused]);

  const handleScroll = () => {
    if (logsContainerRef.current) {
      const { scrollTop, scrollHeight, clientHeight } = logsContainerRef.current;
      const isAtBottom = scrollTop + clientHeight >= scrollHeight - 10;
      setAutoScroll(isAtBottom);
    }
  };

  const getLogEntryClass = (log: LogEntry) => {
    const agentClass = {
      'Scheduler Agent': 'scheduler',
      'Email Agent': 'email',
      'Social Agent': 'social',
      'Volunteer Agent': 'volunteer',
      'Risk Agent': 'risk',
      'Analytics Agent': 'analytics'
    }[log.agentName] || 'system';

    return `log-entry ${agentClass}`;
  };

  const getStatusIcon = (level: LogEntry['level']) => {
    const iconMap = {
      'info': '◌',
      'success': '✓',
      'warning': '⚠',
      'error': '✗'
    };
    return iconMap[level] || '◌';
  };

  const getStatusColor = (level: LogEntry['level']) => {
    const colorMap = {
      'info': 'text-agent-scheduler',
      'success': 'text-status-success',
      'warning': 'text-status-warning',
      'error': 'text-status-error'
    };
    return colorMap[level] || 'text-text-secondary';
  };

  const formatTimestamp = (timestamp: string) => {
    const date = new Date(timestamp);
    return date.toLocaleTimeString('en-US', { 
      hour12: false, 
      hour: '2-digit', 
      minute: '2-digit', 
      second: '2-digit' 
    });
  };

  return (
    <motion.div
      className="glass-panel rounded-xl"
      initial={{ opacity: 0, x: 20 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.3, delay: 0.2 }}
    >
      {/* Header */}
      <div className="p-4 border-b border-border-subtle">
        <div className="flex items-center justify-between">
          <h2 className="text-h2 text-text-primary uppercase tracking-wider">
            SYSTEM LOGS
          </h2>
          <div className="flex items-center space-x-2">
            <div className="relative">
              <button
                onClick={() => setShowFilter(!showFilter)}
                className="p-1 rounded text-text-muted hover:text-text-primary transition-colors"
              >
                <Filter size={14} />
              </button>
              
              <AnimatePresence>
                {showFilter && (
                  <motion.div
                    className="absolute right-0 mt-2 w-48 glass-panel rounded-lg py-2 z-10"
                    initial={{ opacity: 0, scale: 0.95, y: -10 }}
                    animate={{ opacity: 1, scale: 1, y: 0 }}
                    exit={{ opacity: 0, scale: 0.95, y: -10 }}
                    transition={{ duration: 0.2 }}
                  >
                    <button
                      onClick={() => setFilterAgent('all')}
                      className={`w-full px-4 py-2 text-left text-sm transition-colors ${
                        filterAgent === 'all' 
                          ? 'text-text-primary bg-bg-overlay' 
                          : 'text-text-secondary hover:text-text-primary hover:bg-bg-overlay'
                      }`}
                    >
                      All Agents
                    </button>
                    <div className="h-px bg-border-subtle my-1" />
                    {agents.map(agent => (
                      <button
                        key={agent}
                        onClick={() => setFilterAgent(agent)}
                        className={`w-full px-4 py-2 text-left text-sm transition-colors ${
                          filterAgent === agent 
                            ? 'text-text-primary bg-bg-overlay' 
                            : 'text-text-secondary hover:text-text-primary hover:bg-bg-overlay'
                        }`}
                      >
                        {agent}
                      </button>
                    ))}
                    <div className="h-px bg-border-subtle my-1" />
                    <button
                      onClick={() => setFilterAgent('error')}
                      className={`w-full px-4 py-2 text-left text-sm transition-colors ${
                        filterAgent === 'error' 
                          ? 'text-text-primary bg-bg-overlay' 
                          : 'text-text-secondary hover:text-text-primary hover:bg-bg-overlay'
                      }`}
                    >
                      Errors Only
                    </button>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
            
            {/* Pause/Play */}
            <button
              onClick={() => setIsPaused(!isPaused)}
              className="p-1 rounded text-text-muted hover:text-text-primary transition-colors"
            >
              {isPaused ? <Play size={14} /> : <Pause size={14} />}
            </button>
            
            {/* Export */}
            <button className="p-1 rounded text-text-muted hover:text-text-primary transition-colors">
              <Download size={14} />
            </button>
          </div>
        </div>
      </div>

      {/* Log Entries */}
      <div className="p-4">
        <div className="space-y-1 max-h-[calc(100vh-16rem)] overflow-y-auto" ref={logsContainerRef} onScroll={handleScroll}>
          {filteredLogs.map((log, index) => (
            <motion.div
              key={log.id}
              className={`log-entry`}
              data-agent={log.agentName}
              initial={{ opacity: 0, x: -12 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.25, delay: index * 0.05 }}
            >
              <span className="log-timestamp">
                {formatTimestamp(log.timestamp)}
              </span>
              <span className="log-agent">
                {log.agentName}
              </span>
              <span className="log-action">
                {log.action}
              </span>
              <span className="log-status" data-value={log.level.toUpperCase()}>
                {log.level.toUpperCase()}
              </span>
              {log.duration && (
                <span className="log-timestamp ml-2">
                  ({log.duration}ms)
                </span>
              )}
            </motion.div>
          ))}
        </div>

        {/* Auto-scroll indicator */}
        {!autoScroll && (
          <motion.div
            className="sticky bottom-0 left-0 right-0 p-2 bg-bg-surface border-t border-border-subtle flex items-center justify-between"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 10 }}
          >
            <span className="text-xs text-text-secondary">
              ↓ {filteredLogs.length - (logsContainerRef.current?.scrollTop || 0)} NEW
            </span>
            <button
              onClick={() => {
                setAutoScroll(true);
                scrollToBottom();
              }}
              className="text-xs text-agent-scheduler hover:text-agent-scheduler/80 transition-colors"
            >
              AUTO SCROLL
            </button>
          </motion.div>
        )}
      </div>
    </motion.div>
  );
}
