'use client';

import React, { useState, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

// Type definitions
interface Agent {
  id: string;
  name: string;
  status: 'idle' | 'running' | 'completed' | 'error' | 'waiting';
  lastAction?: string;
  lastActionTime?: string;
  progress?: number;
  error?: string;
}

interface LogEntry {
  id: string;
  agentName: string;
  action: string;
  message: string;
  level: 'info' | 'success' | 'warning' | 'error';
  timestamp: string;
  duration?: number;
}

interface ApprovalItem {
  id: string;
  agentId: string;
  actionType: string;
  payload: Record<string, any>;
  status: 'pending' | 'approved' | 'rejected';
  createdAt: string;
  reviewedAt?: string;
  decision?: string;
  reason?: string;
}

interface SwarmMetrics {
  totalAgents: number;
  activeAgents: number;
  completedAgents: number;
  failedAgents: number;
  averageExecutionTime: number;
  totalOperations: number;
  successRate: number;
}

// Global Error Boundary Component
class DashboardErrorBoundary extends React.Component<
  { children: React.ReactNode },
  { hasError: boolean; error: Error | null; errorInfo: React.ErrorInfo | null }
> {
  constructor(props: { children: React.ReactNode }) {
    super(props);
    this.state = { hasError: false, error: null, errorInfo: null };
  }

  static getDerivedStateFromError(error: Error) {
    return { hasError: true };
  }

  componentDidCatch(error: Error, errorInfo: React.ErrorInfo) {
    console.error('Dashboard Error Boundary caught an error:', error, errorInfo);
    this.setState({ error, errorInfo });
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen bg-bg-void flex items-center justify-center p-8">
          <div className="bg-bg-surface border border-border-dim rounded-lg p-8 max-w-2xl w-full">
            <h2 className="text-text-primary font-display text-xl mb-4">Dashboard Error</h2>
            <p className="text-text-secondary mb-4">Something went wrong with the dashboard. Please refresh the page.</p>
            {process.env.NODE_ENV === 'development' && (
              <details className="mt-4">
                <summary className="text-text-muted cursor-pointer">Error Details</summary>
                <pre className="mt-2 text-xs text-text-code bg-bg-base p-4 rounded overflow-auto">
                  {this.state.error && this.state.error.toString()}
                  {this.state.errorInfo?.componentStack}
                </pre>
              </details>
            )}
            <button
              onClick={() => window.location.reload()}
              className="mt-4 px-4 py-2 bg-agent-scheduler text-bg-void rounded hover:shadow-glow-cyan transition-all"
            >
              Refresh Page
            </button>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

export default function DashboardPage() {
  const [hasMounted, setHasMounted] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  
  useEffect(() => {
    const timer = setTimeout(() => {
      setHasMounted(true);
      setIsLoading(false);
    }, 100);
    return () => clearTimeout(timer);
  }, []);

  const [agents, setAgents] = useState<Agent[]>([
    { id: 'scheduler_agent', name: 'Scheduler', status: 'idle' },
    { id: 'email_agent', name: 'Email Agent', status: 'idle' },
    { id: 'social_agent', name: 'Social Agent', status: 'idle' },
    { id: 'volunteer_agent', name: 'Volunteer Agent', status: 'idle' },
    { id: 'risk_agent', name: 'Risk Agent', status: 'idle' },
    { id: 'analytics_agent', name: 'Analytics Agent', status: 'idle' },
  ]);
  
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [approvals, setApprovals] = useState<ApprovalItem[]>([]);
  const [selectedEvent, setSelectedEvent] = useState<string>('');
  const [isSwarmRunning, setIsSwarmRunning] = useState(false);
  const [metrics, setMetrics] = useState<SwarmMetrics>({
    totalAgents: 6,
    activeAgents: 0,
    completedAgents: 0,
    failedAgents: 0,
    averageExecutionTime: 0,
    totalOperations: 0,
    successRate: 100,
  });
  const [wsConnection, setWsConnection] = useState<WebSocket | null>(null);
  const [connectionStatus, setConnectionStatus] = useState<'disconnected' | 'connecting' | 'connected'>('disconnected');

  // WebSocket connection for real-time updates
  useEffect(() => {
    const connectWebSocket = () => {
      try {
        const ws = new WebSocket('ws://localhost:8000/ws/events');
        
        ws.onopen = () => {
          setConnectionStatus('connected');
          setWsConnection(ws);
          console.log('WebSocket connected');
        };
        
        ws.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data);
            
            if (data.type === 'agent_status') {
              setAgents(prev => prev.map(agent => 
                agent.id === data.agentId 
                  ? { ...agent, ...data.updates }
                  : agent
              ));
            } else if (data.type === 'log_entry') {
              setLogs(prev => [data.logEntry, ...prev.slice(0, 99)]);
            } else if (data.type === 'approval_update') {
              setApprovals(prev => prev.map(approval => 
                approval.id === data.approvalId 
                  ? { ...approval, ...data.updates }
                  : approval
              ));
            } else if (data.type === 'metrics') {
              setMetrics(data.metrics);
            }
          } catch (error) {
            console.error('Error parsing WebSocket message:', error);
          }
        };
        
        ws.onclose = () => {
          setConnectionStatus('disconnected');
          setWsConnection(null);
          console.log('WebSocket disconnected');
        };
        
        ws.onerror = (error) => {
          console.error('WebSocket error:', error);
          setConnectionStatus('disconnected');
        };
        
      } catch (error) {
        console.error('Failed to connect to WebSocket:', error);
        setConnectionStatus('disconnected');
      }
    };

    connectWebSocket();
    
    // Reconnect on connection loss
    const reconnectInterval = setInterval(() => {
      if (connectionStatus === 'disconnected') {
        console.log('Attempting to reconnect...');
        connectWebSocket();
      }
    }, 5000);

    return () => clearInterval(reconnectInterval);
  }, [connectionStatus]);

  // Calculate metrics
  useEffect(() => {
    const activeAgents = agents.filter(a => a.status === 'running').length;
    const completedAgents = agents.filter(a => a.status === 'completed').length;
    const failedAgents = agents.filter(a => a.status === 'error').length;
    
    setMetrics({
      totalAgents: agents.length,
      activeAgents,
      completedAgents,
      failedAgents,
      averageExecutionTime: 0, // Would be calculated from actual execution times
      totalOperations: logs.length,
      successRate: agents.length > 0 ? (completedAgents / agents.length) * 100 : 100,
    });
  }, [agents, logs]);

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

  const getStatusIcon = (status: Agent['status']) => {
    switch (status) {
      case 'running': return '⚡';
      case 'completed': return '✅';
      case 'error': return '❌';
      case 'waiting': return '⏸️';
      default: return '⭕';
    }
  };

  const handleStartSwarm = async () => {
    if (!selectedEvent) {
      alert('Please select an event first');
      return;
    }

    setIsSwarmRunning(true);
    setAgents(prev => prev.map(agent => ({ ...agent, status: 'running' as Agent['status'] })));
    
    try {
      const requestBody = {
        event_id: selectedEvent, // String ID as requested
        config: {
          timeout: 300,
          max_agents: 10,
          enable_real_time: true,
          agents_active: ["scheduler_agent", "email_agent", "social_agent", "volunteer_agent", "risk_agent", "analytics_agent"]
        },
        user_id: localStorage.getItem('userId') || 'anonymous'
      };

      console.log('Starting swarm with payload:', JSON.stringify(requestBody, null, 2));

      const response = await fetch(`http://localhost:8000/api/swarm/${selectedEvent}/start`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token') || ''}`,
        },
        body: JSON.stringify(requestBody)
      });

      if (response.ok) {
        const result = await response.json();
        console.log('Swarm started:', result);
        
        // Add success log
        setLogs(prev => [{
          id: `log-${Date.now()}`,
          agentName: 'System',
          action: 'swarm_started',
          message: `Swarm started successfully for event: ${selectedEvent}`,
          level: 'success',
          timestamp: new Date().toISOString()
        }, ...prev]);
      } else {
        const errorData = await response.json();
        console.error('API Error Details:', errorData);
        
        // Enhanced 422 error logging
        if (response.status === 422 && Array.isArray(errorData.detail)) {
          errorData.detail.forEach((validationError: any, index: number) => {
            console.error(`Validation Error ${index + 1}:`, {
              field: validationError.loc?.join('.') || 'unknown',
              message: validationError.msg || 'unknown validation error',
              type: validationError.type || 'validation_error'
            });
          });
        }
        
        // Add error log
        setLogs(prev => [{
          id: `log-${Date.now()}`,
          agentName: 'System',
          action: 'swarm_start_failed',
          message: `Failed to start swarm: ${errorData.detail || `HTTP ${response.status}`}`,
          level: 'error',
          timestamp: new Date().toISOString()
        }, ...prev]);
        
        throw new Error(errorData.detail || `Failed to start swarm (${response.status})`);
      }
    } catch (error) {
      console.error('Error starting swarm:', error);
      console.error('Error details:', JSON.stringify(error, null, 2));
      
      // Add comprehensive error log
      setLogs(prev => [{
        id: `log-${Date.now()}`,
        agentName: 'System',
        action: 'swarm_error',
        message: `Swarm error: ${error instanceof Error ? error.message : 'Unknown error'}`,
        level: 'error',
        timestamp: new Date().toISOString()
      }, ...prev]);
      
      setIsSwarmRunning(false);
      setAgents(prev => prev.map(agent => ({ 
        ...agent, 
        status: 'error' as Agent['status'], 
        error: typeof error === 'object' ? JSON.stringify(error) : error.message 
      })));
    }
  };

  const handleStopSwarm = async () => {
    setIsSwarmRunning(false);
    
    try {
      const response = await fetch('http://localhost:8000/api/swarm/' + selectedEvent + '/stop', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token') || ''}`,
        },
      });

      if (response.ok) {
        console.log('Swarm stopped');
      } else {
        throw new Error('Failed to stop swarm');
      }
    } catch (error) {
      console.error('Error stopping swarm:', error);
    }
  };

  const handleApproval = async (approvalId: string, decision: 'approved' | 'rejected', reason?: string) => {
    try {
      const response = await fetch('http://localhost:8000/api/swarm/approval/' + approvalId, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token') || ''}`,
        },
        body: JSON.stringify({ decision, reason }),
      });

      if (response.ok) {
        const result = await response.json();
        console.log('Approval processed:', result);
        
        // Update local state
        setApprovals(prev => prev.map(approval => 
          approval.id === approvalId 
            ? { ...approval, status: decision, reviewedAt: new Date().toISOString(), decision, reason }
            : approval
        ));
      } else {
        throw new Error('Failed to process approval');
      }
    } catch (error) {
      console.error('Error processing approval:', error);
    }
  };

  const clearLogs = () => {
    setLogs([]);
  };

  // Loading state
  if (isLoading) {
    return (
      <div className="h-[calc(100vh-3.5rem)] flex items-center justify-center bg-bg-void">
        <div className="text-center">
          <div className="w-16 h-16 mx-auto mb-4 border-4 border-agent-scheduler border-t-transparent rounded-full animate-spin"></div>
          <p className="font-mono text-text-muted">Initializing swarm...</p>
        </div>
      </div>
    );
  }

  return (
  <DashboardErrorBoundary>
    <div className="h-[calc(100vh-3.5rem)] flex">
      {/* Left Panel - Enhanced Agent Registry */}
      <aside className="w-72 bg-bg-surface border-r border-border-dim p-4 overflow-y-auto">
        <div className="mb-6">
          <h2 className="font-display text-sm font-semibold text-text-primary mb-4">
            AGENT SWARM ({agents.length})
          </h2>
          
          {/* Connection Status */}
          <div className="mb-4 p-3 bg-bg-elevated rounded-lg border border-border-dim">
            <div className="flex items-center gap-3 mb-2">
              <div className={`w-3 h-3 rounded-full ${connectionStatus === 'connected' ? 'bg-status-success' : 'bg-status-error'}`} />
              <span className="font-mono text-xs text-text-secondary">
                WebSocket: {connectionStatus.toUpperCase()}
              </span>
            </div>
            
            {/* Swarm Status */}
            <div className="flex items-center gap-3">
              <div className={`w-3 h-3 rounded-full ${isSwarmRunning ? 'bg-agent-scheduler animate-pulse' : 'bg-status-idle'}`} />
              <span className="font-mono text-xs text-text-secondary">
                Swarm: {isSwarmRunning ? 'ACTIVE' : 'IDLE'}
              </span>
            </div>
          </div>
        </div>

        {/* Metrics Dashboard */}
        <div className="mb-6 p-3 bg-bg-elevated rounded-lg border border-border-dim">
          <h3 className="font-display text-xs font-semibold text-text-primary mb-3">METRICS</h3>
          <div className="space-y-2">
            <div className="flex justify-between items-center">
              <span className="font-mono text-xs text-text-muted">Active Agents:</span>
              <span className="font-mono text-xs text-agent-scheduler font-bold">{metrics.activeAgents}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="font-mono text-xs text-text-muted">Completed:</span>
              <span className="font-mono text-xs text-status-success font-bold">{metrics.completedAgents}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="font-mono text-xs text-text-muted">Failed:</span>
              <span className="font-mono text-xs text-status-error font-bold">{metrics.failedAgents}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="font-mono text-xs text-text-muted">Success Rate:</span>
              <span className="font-mono text-xs text-text-primary font-bold">{metrics.successRate.toFixed(1)}%</span>
            </div>
          </div>
        </div>

        {/* Enhanced Agent Cards */}
        <div className="space-y-3">
          {agents.map((agent) => (
            hasMounted ? (
              <motion.div
                key={agent.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3 }}
                className="p-4 bg-bg-elevated rounded-lg border border-border-dim hover:border-agent-scheduler transition-all duration-300"
              >
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-2">
                  <div className={`w-2 h-2 rounded-full ${getStatusColor(agent.status)}`} />
                  <span className="font-mono text-sm text-text-secondary">{agent.name}</span>
                  <span className="text-xs text-text-muted ml-2">{getStatusIcon(agent.status)}</span>
                </div>
                
                {/* Progress Bar for Running Agents */}
                {agent.status === 'running' && agent.progress !== undefined && (
                  <div className="w-16 bg-bg-base rounded-full h-2 overflow-hidden">
                    <motion.div
                      className="h-full bg-agent-scheduler"
                      initial={{ width: 0 }}
                      animate={{ width: `${agent.progress}%` }}
                      transition={{ duration: 0.5 }}
                    />
                  </div>
                )}
              </div>

              {/* Agent Details */}
              <div className="space-y-2">
                <div className="flex justify-between items-center">
                  <span className="text-xs text-text-muted">Status:</span>
                  <span className={`text-xs font-semibold ${
                    agent.status === 'completed' ? 'text-status-success' :
                    agent.status === 'error' ? 'text-status-error' :
                    agent.status === 'running' ? 'text-agent-scheduler' :
                    'text-text-muted'
                  }`}>
                    {agent.status.toUpperCase()}
                  </span>
                </div>
                
                {agent.lastAction && (
                  <div>
                    <span className="text-xs text-text-muted">Last Action:</span>
                    <p className="text-xs text-text-secondary mt-1">{agent.lastAction}</p>
                    {agent.lastActionTime && (
                      <span className="text-xs text-text-muted block">
                        {new Date(agent.lastActionTime).toLocaleTimeString()}
                      </span>
                    )}
                  </div>
                )}
                
                {agent.error && (
                  <div className="mt-2 p-2 bg-red-900/20 rounded border border-red-800/30">
                    <span className="text-xs text-red-400">Error: {agent.error}</span>
                  </div>
                )}
              </div>
            </motion.div>
            ) : (
              <div key={agent.id} className="p-4 bg-bg-elevated rounded-lg border border-border-dim">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-2">
                    <div className={`w-2 h-2 rounded-full ${getStatusColor(agent.status)}`} />
                    <span className="font-mono text-sm text-text-secondary">{agent.name}</span>
                    <span className="text-xs text-text-muted ml-2">{getStatusIcon(agent.status)}</span>
                  </div>
                </div>
                
                {agent.error && (
                  <div className="mt-2 p-2 bg-red-900/20 rounded border border-red-800/30">
                    <span className="text-xs text-red-400">Error: {agent.error}</span>
                  </div>
                )}
              </div>
            )
          ))}
        </div>

        {/* Enhanced Controls */}
        <div className="mt-6 space-y-3">
          <select
            value={selectedEvent}
            onChange={(e) => setSelectedEvent(e.target.value)}
            className="w-full px-3 py-2 bg-bg-elevated border border-border-dim rounded text-sm text-text-primary transition-colors"
          >
            <option value="">Select Event</option>
            <option value="demo-event">TechSummit 2026 (Demo)</option>
            <option value="techsummit-2026">TechSummit 2026</option>
          </select>
          
          <button
            onClick={isSwarmRunning ? handleStopSwarm : handleStartSwarm}
            disabled={!selectedEvent}
            className={`w-full px-4 py-3 font-display text-xs font-semibold tracking-wider uppercase rounded transition-all duration-300 ${
              isSwarmRunning
                ? 'bg-status-error text-bg-void hover:bg-red-600'
                : 'bg-agent-scheduler text-bg-void hover:shadow-glow-cyan disabled:opacity-50'
            }`}
          >
            {isSwarmRunning ? 'STOP SWARM' : 'START SWARM'}
          </button>
        </div>
      </aside>

      {/* Center Panel - Enhanced Swarm Visualization */}
      <main className="flex-1 bg-bg-base flex flex-col">
        {/* Header with Status */}
        <div className="h-16 bg-bg-surface border-b border-border-dim flex items-center justify-between px-6">
          <div className="flex items-center gap-4">
            <h1 className="font-display text-lg font-bold text-text-primary">
              Swarm Intelligence Network
            </h1>
            <div className="flex items-center gap-2">
              <span className={`w-2 h-2 rounded-full ${isSwarmRunning ? 'bg-agent-scheduler animate-pulse' : 'bg-status-idle'}`} />
              <span className="font-mono text-sm text-text-secondary">
                {isSwarmRunning ? 'EXECUTING' : 'READY'}
              </span>
            </div>
          </div>
          
          <div className="flex items-center gap-4">
            <span className="font-mono text-xs text-text-muted">
              Event: {selectedEvent || 'None'}
            </span>
            <span className="text-text-muted">•</span>
            <span className="font-mono text-xs text-text-muted">
              Active: {metrics.activeAgents}
            </span>
            <span className="text-text-muted">•</span>
            <span className="font-mono text-xs text-text-muted">
              Completed: {metrics.completedAgents}
            </span>
          </div>
        </div>

        {/* Main Visualization Area */}
        <div className="flex-1 flex items-center justify-center p-8">
          <div className="text-center">
            {/* Animated Swarm Visualization */}
            {hasMounted ? (
              <div className="relative w-64 h-64 mx-auto mb-8">
                {/* Central Hub */}
                <motion.div
                  className={`w-16 h-16 mx-auto rounded-full border-4 ${
                    isSwarmRunning ? 'border-agent-scheduler bg-agent-scheduler/20' : 'border-border-dim bg-bg-elevated'
                  }`}
                  animate={isSwarmRunning ? {
                    scale: [1, 1.1, 1],
                    rotate: [0, 360, 0],
                  } : {}}
                  transition={{ duration: 2, repeat: Infinity }}
                >
                <div className="w-full h-full rounded-full bg-gradient-to-r from-agent-scheduler to-agent-email flex items-center justify-center">
                  <span className="text-white font-bold text-xs">SWARM</span>
                </div>
              </motion.div>
              
              {/* Agent Nodes */}
              {agents.map((agent, index) => {
                const angle = (index * 360) / agents.length;
                const radius = 80;
                const x = Math.cos(angle * Math.PI / 180) * radius;
                const y = Math.sin(angle * Math.PI / 180) * radius;
                
                return (
                  <motion.div
                    key={agent.id}
                    className={`absolute w-8 h-8 rounded-full border-2 flex items-center justify-center ${
                      agent.status === 'running' ? 'border-agent-scheduler bg-agent-scheduler animate-pulse' :
                      agent.status === 'completed' ? 'border-status-success bg-status-success' :
                      agent.status === 'error' ? 'border-status-error bg-status-error' :
                      'border-border-dim bg-bg-elevated'
                    }`}
                    initial={{ scale: 0 }}
                    animate={{ scale: 1 }}
                    transition={{ duration: 0.5, delay: index * 0.1 }}
                    style={{
                      left: `${96 + x}px`,
                      top: `${96 + y}px`,
                    }}
                  >
                    <span className="text-white font-bold text-xs">
                      {agent.name.split(' ')[0]}
                    </span>
                  </motion.div>
                );
              })}
              
              {/* Connection Lines */}
              <svg className="absolute inset-0 w-64 h-64" style={{ pointerEvents: 'none' }}>
                {agents.map((agent, index) => {
                  const angle = (index * 360) / agents.length;
                  const radius = 80;
                  const x = 96 + Math.cos(angle * Math.PI / 180) * radius;
                  const y = 96 + Math.sin(angle * Math.PI / 180) * radius;
                  
                  return (
                    <motion.line
                      key={`line-${agent.id}`}
                      x1="96"
                      y1="96"
                      x2={x}
                      y2={y}
                      stroke={agent.status === 'running' ? '#00E5FF' : '#374151'}
                      strokeWidth="2"
                      initial={{ pathLength: 0 }}
                      animate={{ pathLength: 1 }}
                      transition={{ duration: 1, delay: index * 0.1 }}
                    />
                  );
                })}
              </svg>
            </div>
              ) : (
              <div className="relative w-64 h-64 mx-auto mb-8">
                <div className="w-16 h-16 mx-auto rounded-full border-4 border-border-dim bg-bg-elevated flex items-center justify-center">
                  <div className="w-full h-full rounded-full bg-gradient-to-r from-agent-scheduler to-agent-email flex items-center justify-center">
                    <span className="text-white font-bold text-xs">SWARM</span>
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Status Message */}
          {hasMounted ? (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5 }}
              className="text-center"
            >
            <p className="font-mono text-text-muted mb-2">
              {isSwarmRunning ? 'Agents are executing...' : 'Swarm ready for execution'}
            </p>
            {isSwarmRunning && (
              <div className="flex justify-center gap-2">
                {agents.filter(a => a.status === 'running').map(agent => (
                  <motion.div
                    key={agent.id}
                    className="px-3 py-1 bg-agent-scheduler text-bg-void rounded text-xs animate-pulse"
                    initial={{ scale: 0.8 }}
                    animate={{ scale: 1 }}
                    transition={{ duration: 0.3 }}
                  >
                    {agent.name}
                  </motion.div>
                ))}
              </div>
            )}
            </motion.div>
          ) : (
            <div className="text-center">
              <p className="font-mono text-text-muted mb-2">
                {isSwarmRunning ? 'Agents are executing...' : 'Swarm ready for execution'}
              </p>
            </div>
          )}
        </div>
      </main>

      {/* Right Panel - Enhanced System Logs */}
      <aside className="w-96 bg-bg-surface border-l border-border-dim p-4 flex flex-col">
        {/* Header */}
        <div className="flex items-center justify-between mb-4">
          <h2 className="font-display text-sm font-semibold text-text-primary">
            SYSTEM LOGS
          </h2>
          <div className="flex items-center gap-2">
            <span className="text-xs text-text-muted">{logs.length} entries</span>
            <button
              onClick={clearLogs}
              className="text-xs text-text-muted hover:text-text-primary transition-colors"
            >
              Clear
            </button>
          </div>
        </div>

        {/* Log Filters */}
        <div className="mb-4 flex gap-2">
          {['all', 'info', 'success', 'warning', 'error'].map(level => (
            <button
              key={level}
              onClick={() => {
                // Filter logic would go here
                console.log(`Filter by ${level}`);
              }}
              className={`px-2 py-1 text-xs rounded transition-colors ${
                level === 'all' 
                  ? 'bg-agent-scheduler text-bg-void' 
                  : 'bg-bg-elevated text-text-secondary hover:bg-border-dim'
              }`}
            >
              {level.toUpperCase()}
            </button>
          ))}
        </div>

        {/* Logs List */}
        <div className="flex-1 overflow-y-auto space-y-2">
          {logs.length === 0 ? (
            <div className="text-center py-8">
              <p className="font-mono text-text-muted">
                {isSwarmRunning ? 'Waiting for logs...' : 'Start swarm to see logs'}
              </p>
            </div>
          ) : (
            hasMounted ? (
              logs.map((log, index) => (
                <motion.div
                  key={log.id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ duration: 0.3 }}
                  className="p-3 bg-bg-elevated rounded border border-border-dim"
                >
                <div className="flex items-start gap-3 mb-2">
                  <div className={`w-2 h-2 rounded-full mt-1 flex-shrink-0 ${
                    log.level === 'error' ? 'bg-status-error' :
                    log.level === 'warning' ? 'bg-status-warning' :
                    log.level === 'success' ? 'bg-status-success' :
                    'bg-agent-scheduler'
                  }`} />
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between mb-1">
                      <span className="font-mono text-xs text-text-secondary">{log.agentName}</span>
                      <span className="text-xs text-text-muted">
                        {new Date(log.timestamp).toLocaleTimeString()}
                      </span>
                    </div>
                    <div className="font-mono text-xs text-text-primary">
                      {log.action}
                    </div>
                  </div>
                </div>
                <p className="font-mono text-xs text-text-secondary mt-1">
                  {log.message}
                </p>
                {log.duration && (
                  <span className="text-xs text-text-muted block mt-1">
                    Duration: {log.duration}ms
                  </span>
                )}
              </motion.div>
            )) ) : (
              logs.map((log, index) => (
                <div key={log.id} className="p-3 bg-bg-elevated rounded border border-border-dim">
                  <div className="flex items-start gap-3 mb-2">
                    <div className={`w-2 h-2 rounded-full mt-1 flex-shrink-0 ${
                      log.level === 'error' ? 'bg-status-error' :
                      log.level === 'warning' ? 'bg-status-warning' :
                      log.level === 'success' ? 'bg-status-success' :
                      'bg-agent-scheduler'
                    }`} />
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center justify-between mb-1">
                        <span className="font-mono text-xs text-text-secondary">{log.agentName}</span>
                        <span className="font-mono text-xs text-text-muted">{log.timestamp}</span>
                      </div>
                      <p className="font-mono text-xs text-text-primary break-words">{log.message}</p>
                      {log.duration && (
                        <span className="text-xs text-text-muted block mt-1">
                          Duration: {log.duration}ms
                        </span>
                      )}
                    </div>
                  </div>
                </div>
              ))
            )
          )}
        </div>

        {/* Approval Queue */}
        {approvals.length > 0 && (
          <div className="mt-4 border-t border-border-dim pt-4">
            <h3 className="font-display text-sm font-semibold text-text-primary mb-3">
              PENDING APPROVALS
            </h3>
            <div className="space-y-2">
              {approvals.map((approval) => (
                hasMounted ? (
                  <motion.div
                    key={approval.id}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.3 }}
                    className="p-3 bg-bg-elevated rounded border border-status-warning"
                  >
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-mono text-xs text-text-secondary">{approval.agentId}</span>
                    <span className={`text-xs px-2 py-1 rounded ${
                      approval.status === 'pending' ? 'bg-status-warning text-bg-void' :
                      approval.status === 'approved' ? 'bg-status-success text-bg-void' :
                      'bg-status-error text-bg-void'
                    }`}>
                      {approval.status.toUpperCase()}
                    </span>
                  </div>
                  <div className="font-mono text-xs text-text-primary mb-1">
                    {approval.actionType}
                  </div>
                  <div className="flex gap-2">
                    <button
                      onClick={() => handleApproval(approval.id, 'approved')}
                      className="px-2 py-1 bg-status-success text-bg-void rounded text-xs hover:bg-green-600 transition-colors"
                    >
                      Approve
                    </button>
                    <button
                      onClick={() => handleApproval(approval.id, 'rejected')}
                      className="px-2 py-1 bg-status-error text-bg-void rounded text-xs hover:bg-red-600 transition-colors"
                    >
                      Reject
                    </button>
                  </div>
                </motion.div>
                ) : (
                  <div key={approval.id} className="p-3 bg-bg-elevated rounded border border-status-warning">
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-mono text-xs text-text-secondary">{approval.agentId}</span>
                      <span className={`text-xs px-2 py-1 rounded ${
                        approval.status === 'pending' ? 'bg-status-warning text-bg-void' :
                        approval.status === 'approved' ? 'bg-status-success text-bg-void' :
                        'bg-status-error text-bg-void'
                      }`}>
                        {approval.status.toUpperCase()}
                      </span>
                    </div>
                    <div className="mb-2">
                      <span className="font-mono text-xs text-text-secondary">{approval.actionType}</span>
                    </div>
                    <div className="flex gap-2">
                      <button
                        onClick={() => handleApproval(approval.id, 'approved')}
                        className="px-2 py-1 bg-status-success text-bg-void rounded text-xs hover:bg-green-600 transition-colors"
                      >
                        Approve
                      </button>
                      <button
                        onClick={() => handleApproval(approval.id, 'rejected')}
                        className="px-2 py-1 bg-status-error text-bg-void rounded text-xs hover:bg-red-600 transition-colors"
                      >
                        Reject
                      </button>
                    </div>
                  </div>
                )
              ))}
            </div>
          </div>
        )}
      </aside>
    </div>
  </DashboardErrorBoundary>
);
}
