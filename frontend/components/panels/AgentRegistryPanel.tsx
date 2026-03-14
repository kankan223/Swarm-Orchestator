/**
 * Agent Registry Panel - Neural Cartography Design
 * Left panel showing all agents with their status and interactions
 */

'use client';

import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Plus, Settings as SettingsIcon } from 'lucide-react';

interface Agent {
  id: string;
  name: string;
  status: 'idle' | 'running' | 'completed' | 'error' | 'waiting' | 'thinking' | 'awaiting_approval';
  lastAction?: string;
  lastActionTime?: string;
  progress?: number;
  error?: string;
  color?: string;
  taskCount?: number;
}

interface AgentRegistryPanelProps {
  agents: Agent[];
  selectedAgentId?: string;
  onAgentSelect?: (agentId: string) => void;
  className?: string;
}

export default function AgentRegistryPanel({ 
  agents, 
  selectedAgentId,
  onAgentSelect,
  className = ''
}: AgentRegistryPanelProps) {
  const [expandedAgent, setExpandedAgent] = useState<string | null>(null);

  const getAgentClass = (agent: Agent) => {
    const baseClass = 'agent-badge';
    const statusClass = agent.status === 'error' ? 'border-red-500' : '';
    const selectedClass = selectedAgentId === agent.id ? 'ring-2 ring-agent-scheduler/50' : '';
    
    // Agent-specific color classes using CSS variables
    const agentColorClass = {
      'scheduler_agent': 'border-agent-scheduler',
      'email_agent': 'border-agent-email',
      'social_agent': 'border-agent-social',
      'volunteer_agent': 'border-agent-volunteer',
      'risk_agent': 'border-agent-risk',
      'analytics_agent': 'border-agent-analytics'
    }[agent.id] || 'border-border-dim';

    return `${baseClass} ${statusClass} ${selectedClass} ${agentColorClass}`;
  };

  const getStatusDot = (status: Agent['status']) => {
    const dotClass = {
      'idle': 'status-dot-idle',
      'running': 'status-dot-active animate-node-heartbeat',
      'completed': 'status-dot-success',
      'error': 'status-dot-error animate-conflict-flash',
      'waiting': 'status-dot-waiting animate-approval-glow',
      'thinking': 'status-dot-processing animate-neural-pulse',
      'awaiting_approval': 'status-dot-waiting animate-approval-glow'
    }[status];

    return <div className={dotClass} />;
  };

  const getStatusText = (status: Agent['status']) => {
    const statusMap = {
      'idle': 'IDLE',
      'running': 'ACTIVE',
      'completed': 'COMPLETED',
      'error': 'ERROR',
      'waiting': 'WAITING',
      'thinking': 'PROCESSING',
      'awaiting_approval': 'AWAITING APPROVAL'
    };
    return statusMap[status] || 'UNKNOWN';
  };

  const getStatusColor = (status: Agent['status']) => {
    const colorMap = {
      'idle': 'text-text-muted',
      'running': 'text-agent-scheduler',
      'completed': 'text-status-success',
      'error': 'text-status-error',
      'waiting': 'text-status-warning',
      'thinking': 'text-agent-email',
      'awaiting_approval': 'text-status-warning'
    };
    return colorMap[status] || 'text-text-muted';
  };

  const handleAgentClick = (agentId: string) => {
    if (expandedAgent === agentId) {
      setExpandedAgent(null);
    } else {
      setExpandedAgent(agentId);
    }
    onAgentSelect?.(agentId);
  };

  return (
    <motion.div
      className="glass-panel rounded-xl"
      initial={{ opacity: 0, x: -20 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.3, delay: 0.1 }}
    >
      {/* Header */}
      <div className="p-4 border-b border-border-subtle">
        <div className="flex items-center justify-between">
          <h2 className="text-h2 text-text-primary uppercase tracking-wider">
            AGENTS ({agents.length})
          </h2>
          <div className="flex items-center space-x-2">
            <span className="text-label text-text-muted">
              {agents.filter(a => a.status === 'running').length} ACTIVE
            </span>
            <button className="p-1 rounded text-text-muted hover:text-text-primary transition-colors">
              <SettingsIcon size={14} />
            </button>
          </div>
        </div>
      </div>

      {/* Agent List */}
      <div className="p-4 space-y-2 max-h-[calc(100vh-12rem)] overflow-y-auto">
        {agents.map((agent, index) => (
          <motion.div
            key={agent.id}
            className={`agent-badge ${agent.status === 'running' ? 'data-status="active"' : ''}`}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.2, delay: index * 0.05 }}
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={() => onAgentSelect(agent.id)}
          >
            <div className={`status-dot ${agent.status === 'running' ? 'data-active' : ''}`} 
                 style={{ 
                   backgroundColor: agent.status === 'running' ? 'var(--agent-scheduler)' : 
                                  agent.status === 'error' ? 'var(--status-error)' :
                                  agent.status === 'waiting' ? 'var(--status-warning)' :
                                  agent.status === 'completed' ? 'var(--status-success)' :
                                  'var(--status-idle)'
                 }}></div>
            <div className="flex-1 min-w-0">
              <div className="font-display text-sm font-medium text-text-primary">
                {agent.name}
              </div>
              <div className="font-mono text-xs text-text-secondary uppercase tracking-wider">
                {getStatusText(agent.status)}
              </div>
              {agent.progress !== undefined && agent.status === 'running' && (
                <div className="flex items-center space-x-2 mt-1">
                  <div className="w-12 h-1 bg-bg-elevated rounded-full overflow-hidden">
                    <motion.div
                      className="h-full bg-agent-scheduler"
                      initial={{ width: 0 }}
                      animate={{ width: `${agent.progress}%` }}
                      transition={{ duration: 0.3 }}
                    />
                  </div>
                  <span className="text-xs font-mono text-text-secondary">
                    {Math.round(agent.progress)}%
                  </span>
                </div>
              )}
            </div>
            <div className="text-right">
              <p className="text-xs font-mono text-text-secondary">
                {agent.taskCount || 0}
              </p>
              <p className="text-xs text-text-muted">TASKS</p>
            </div>
          </motion.div>
        ))}

        {/* Add Agent Button */}
        <motion.button
          className="w-full mt-4 p-3 glass-panel rounded-lg border-2 border-dashed border-border-dim text-text-muted hover:text-text-primary hover:border-border-accent transition-all duration-200 flex items-center justify-center space-x-2"
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <circle cx="12" cy="12" r="10"/>
            <line x1="12" y1="8" x2="12" y2="16"/>
            <line x1="8" y1="12" x2="16" y2="12"/>
          </svg>
          <span className="text-sm font-display">Add Agent</span>
        </motion.button>
      </div>
    </motion.div>
  );
}
