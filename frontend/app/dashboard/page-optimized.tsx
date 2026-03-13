'use client';

import { useState, useEffect, useCallback } from 'react';

interface Agent {
  id: string;
  name: string;
  status: 'idle' | 'running' | 'completed' | 'error' | 'waiting';
  lastAction?: string;
  lastActionTime?: string;
}

interface LogEntry {
  id: string;
  agentName: string;
  action: string;
  message: string;
  level: 'info' | 'success' | 'warning' | 'error';
  timestamp: string;
}

export default function DashboardPage() {
  const [agents, setAgents] = useState<Agent[]>([
    { id: 'scheduler_agent', name: 'Scheduler', status: 'idle' },
    { id: 'email_agent', name: 'Email Agent', status: 'idle' },
    { id: 'social_agent', name: 'Social Agent', status: 'idle' },
    { id: 'volunteer_agent', name: 'Volunteer Agent', status: 'idle' },
    { id: 'risk_agent', name: 'Risk Agent', status: 'idle' },
    { id: 'analytics_agent', name: 'Analytics Agent', status: 'idle' },
  ]);
  
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [isSwarmRunning, setIsSwarmRunning] = useState(false);
  const [selectedEvent, setSelectedEvent] = useState<string>('');
  const [lastUpdate, setLastUpdate] = useState<number>(Date.now());

  // Optimized update function to prevent infinite loops
  const updateAgentStatus = useCallback((agentId: string, newStatus: Agent['status']) => {
    setAgents(prev => prev.map(agent => 
      agent.id === agentId 
        ? {
            ...agent,
            status: newStatus,
            lastAction: newStatus === 'completed' ? 'Task completed' : 'Processing...',
            lastActionTime: new Date().toISOString()
          }
        : agent
    ));
  }, []);

  // Throttled log addition
  const addLog = useCallback((log: Omit<LogEntry, 'id'>) => {
    setLogs(prev => {
      const newLog = { ...log, id: Date.now().toString() };
      const updated = [newLog, ...prev.slice(0, 49)]; // Keep only last 50
      setLastUpdate(Date.now());
      return updated;
    });
  }, []);

  // Controlled simulation with cleanup
  useEffect(() => {
    if (!isSwarmRunning) return;

    let updateCount = 0;
    const maxUpdates = 10; // Limit total updates per session
    
    const interval = setInterval(() => {
      if (updateCount >= maxUpdates) {
        clearInterval(interval);
        return;
      }

      // Randomly update one agent at a time
      const randomAgent = agents[Math.floor(Math.random() * agents.length)];
      const statuses: Agent['status'][] = ['running', 'completed', 'idle'];
      const newStatus = statuses[Math.floor(Math.random() * statuses.length)];
      
      updateAgentStatus(randomAgent.id, newStatus);
      
      if (Math.random() > 0.7) { // 30% chance to add log
        addLog({
          agentName: randomAgent.name,
          action: 'status_change',
          message: `Status changed to ${newStatus}`,
          level: 'info',
          timestamp: new Date().toISOString()
        });
      }
      
      updateCount++;
    }, 2000 + Math.random() * 2000); // Random interval between 2-4 seconds

    return () => clearInterval(interval);
  }, [isSwarmRunning, agents.length, updateAgentStatus, addLog]);

  const getStatusColor = (status: Agent['status']) => {
    switch (status) {
      case 'idle': return 'bg-status-idle';
      case 'running': return 'bg-agent-scheduler animate-pulse';
      case 'completed': return 'bg-status-success';
      case 'error': return 'bg-status-error';
      case 'waiting': return 'bg-status-waiting';
      default: return 'bg-status-idle';
    }
  };

  const getStatusText = (status: Agent['status']) => {
    switch (status) {
      case 'idle': return 'IDLE';
      case 'running': return 'RUNNING';
      case 'completed': return 'COMPLETED';
      case 'error': return 'ERROR';
      case 'waiting': return 'WAITING';
      default: return 'IDLE';
    }
  };

  const handleStartSwarm = async () => {
    if (!selectedEvent) {
      alert('Please select an event first');
      return;
    }

    setIsSwarmRunning(true);
    
    addLog({
      agentName: 'System',
      action: 'swarm_start',
      message: 'Initializing swarm execution...',
      level: 'info',
      timestamp: new Date().toISOString()
    });

    // In real implementation, call API to start swarm
    try {
      const response = await fetch('/api/swarm/' + selectedEvent + '/start', {
        method: 'POST'
      });
      
      if (response.ok) {
        addLog({
          agentName: 'System',
          action: 'swarm_started',
          message: 'Swarm started successfully',
          level: 'success',
          timestamp: new Date().toISOString()
        });
      }
    } catch (error) {
      addLog({
        agentName: 'System',
        action: 'swarm_error',
        message: 'Failed to start swarm: ' + error,
        level: 'error',
        timestamp: new Date().toISOString()
      });
      setIsSwarmRunning(false);
    }
  };

  const handleStopSwarm = () => {
    setIsSwarmRunning(false);
    
    addLog({
      agentName: 'System',
      action: 'swarm_stopped',
      message: 'Swarm execution stopped',
      level: 'warning',
      timestamp: new Date().toISOString()
    });
  };

  const clearLogs = () => {
    setLogs([]);
    setLastUpdate(Date.now());
  };

  return (
    <div className="h-[calc(100vh-3.5rem)] flex">
      {/* Left Panel - Agent Registry */}
      <aside className="w-60 bg-bg-surface border-r border-border-dim p-4">
        <div className="mb-4">
          <h2 className="font-display text-sm font-semibold text-text-primary mb-2">
            AGENTS ({agents.length})
          </h2>
          <div className="flex items-center gap-2">
            <div className={`w-2 h-2 rounded-full transition-colors duration-300 ${
              isSwarmRunning ? 'bg-status-success animate-pulse' : 'bg-status-idle'
            }`} />
            <span className="font-mono text-xs text-text-secondary">
              {isSwarmRunning ? 'SWARM ACTIVE' : 'SWARM IDLE'}
            </span>
          </div>
        </div>
        
        <div className="space-y-2">
          {agents.map((agent) => (
            <div key={agent.id} className="p-3 bg-bg-elevated rounded border border-border-dim transition-all duration-300">
              <div className="flex items-center gap-2 mb-1">
                <span className={`w-2 h-2 rounded-full transition-colors duration-300 ${
                  getStatusColor(agent.status)
                }`} />
                <span className="font-mono text-sm text-text-secondary">{agent.name}</span>
              </div>
              <div className="text-xs text-text-muted ml-4">
                {getStatusText(agent.status)}
              </div>
              {agent.lastAction && (
                <div className="text-xs text-text-muted ml-4 mt-1 truncate">
                  {agent.lastAction}
                </div>
              )}
            </div>
          ))}
        </div>

        {/* Swarm Controls */}
        <div className="mt-6 space-y-2">
          <select 
            value={selectedEvent}
            onChange={(e) => setSelectedEvent(e.target.value)}
            className="w-full px-3 py-2 bg-bg-elevated border border-border-dim rounded text-sm text-text-primary transition-colors"
          >
            <option value="">Select Event</option>
            <option value="demo-event">TechSummit 2026 (Demo)</option>
          </select>
          
          <button
            onClick={isSwarmRunning ? handleStopSwarm : handleStartSwarm}
            disabled={!selectedEvent}
            className={`w-full px-4 py-2 font-display text-xs font-semibold tracking-wider uppercase rounded transition-all duration-300 ${
              isSwarmRunning 
                ? 'bg-status-error text-bg-void hover:bg-red-600' 
                : 'bg-agent-scheduler text-bg-void hover:shadow-glow-cyan disabled:opacity-50'
            }`}
          >
            {isSwarmRunning ? 'STOP SWARM' : 'START SWARM'}
          </button>
        </div>
      </aside>

      {/* Center Panel - Swarm Graph Placeholder */}
      <main className="flex-1 bg-bg-base flex flex-col">
        <div className="flex-1 flex items-center justify-center">
          <div className="text-center">
            <div className="mb-8">
              <div className={`w-24 h-24 mx-auto rounded-full border-4 border-border-dim flex items-center justify-center transition-all duration-500 ${
                isSwarmRunning ? 'animate-spin border-agent-scheduler' : ''
              }`}>
                <div className={`w-16 h-16 rounded-full transition-colors duration-500 ${
                  isSwarmRunning ? 'bg-agent-scheduler' : 'bg-bg-elevated'
                }`} />
              </div>
            </div>
            <p className="font-mono text-text-muted mb-2">Swarm Graph Visualization</p>
            <p className="font-body text-sm text-text-muted">
              {isSwarmRunning ? 'Agents are executing...' : 'react-force-graph-2d integration pending'}
            </p>
            {isSwarmRunning && (
              <div className="mt-4 space-y-2">
                <div className="flex justify-center gap-2 flex-wrap">
                  {agents.filter(a => a.status === 'running').map(agent => (
                    <div key={agent.id} className="px-2 py-1 bg-agent-scheduler text-bg-void rounded text-xs animate-pulse">
                      {agent.name}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Bottom Status Bar */}
        <div className="h-12 bg-bg-surface border-t border-border-dim flex items-center px-4">
          <div className="flex items-center gap-4 text-xs font-mono text-text-muted">
            <span>Event: {selectedEvent || 'None'}</span>
            <span>•</span>
            <span>Active: {agents.filter(a => a.status === 'running').length}</span>
            <span>•</span>
            <span>Completed: {agents.filter(a => a.status === 'completed').length}</span>
            <span>•</span>
            <span>Logs: {logs.length}</span>
          </div>
        </div>
      </main>

      {/* Right Panel - System Logs */}
      <aside className="w-80 bg-bg-surface border-l border-border-dim p-4 flex flex-col">
        <div className="flex items-center justify-between mb-4">
          <h2 className="font-display text-sm font-semibold text-text-primary">
            SYSTEM LOGS
          </h2>
          <button
            onClick={clearLogs}
            className="text-xs text-text-muted hover:text-text-primary transition-colors"
          >
            Clear
          </button>
        </div>
        
        <div className="flex-1 overflow-y-auto space-y-2">
          {logs.length === 0 ? (
            <div className="font-mono text-xs text-text-muted">
              {isSwarmRunning ? 'Waiting for logs...' : 'Start swarm to see logs'}
            </div>
          ) : (
            logs.map((log) => (
              <div key={log.id} className="p-2 bg-bg-elevated rounded border border-border-dim animate-log-enter">
                <div className="flex items-center gap-2 mb-1">
                  <span className={`w-2 h-2 rounded-full ${
                    log.level === 'error' ? 'bg-status-error' :
                    log.level === 'warning' ? 'bg-status-warning' :
                    log.level === 'success' ? 'bg-status-success' :
                    'bg-agent-scheduler'
                  }`} />
                  <span className="font-mono text-xs text-text-secondary">{log.agentName}</span>
                  <span className="text-xs text-text-muted">
                    {new Date(log.timestamp).toLocaleTimeString()}
                  </span>
                </div>
                <div className="font-mono text-xs text-text-primary">
                  {log.message}
                </div>
              </div>
            ))
          )}
        </div>
      </aside>
    </div>
  );
}
