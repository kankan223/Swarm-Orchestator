/**
 * Dashboard Layout Component - Neural Cartography Design
 * Main mission control layout with 3-panel structure
 */

'use client';

import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import Topbar from './Topbar';
import AgentRegistryPanel from '../panels/AgentRegistryPanel';
import SystemLogsPanel from '../panels/SystemLogsPanel';
import ControlRail from './ControlRail';
import BottomTabPanel from './BottomTabPanel';
import SwarmGraph from '../visualization/SwarmGraph';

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

interface LogEntry {
  id: string;
  agentName: string;
  action: string;
  message: string;
  level: 'info' | 'success' | 'warning' | 'error';
  timestamp: string;
  duration?: number;
}

interface DashboardLayoutProps {
  children?: React.ReactNode;
  eventName?: string;
  swarmStatus?: 'idle' | 'active' | 'paused' | 'error';
  agents?: Agent[];
  logs?: LogEntry[];
  selectedAgentId?: string;
  onAgentSelect?: (agentId: string) => void;
  onNotificationsClick?: () => void;
  onCreateEvent?: () => void;
  onUploadCSV?: () => void;
  onRunSwarm?: () => void;
  onPauseSwarm?: () => void;
  onAddConflict?: () => void;
  onExport?: (type: 'schedule' | 'logs' | 'report') => void;
}

export default function DashboardLayout({
  children,
  eventName = 'TechSummit 2026',
  swarmStatus = 'idle',
  agents = [],
  logs = [],
  selectedAgentId,
  onAgentSelect,
  onNotificationsClick,
  onCreateEvent,
  onUploadCSV,
  onRunSwarm,
  onPauseSwarm,
  onAddConflict,
  onExport
}: DashboardLayoutProps) {
  const [activeTab, setActiveTab] = useState('schedule');
  const [pendingApprovals, setPendingApprovals] = useState(0);
  const [hasEvent, setHasEvent] = useState(true);
  const [hasParticipants, setHasParticipants] = useState(true);
  const [isSwarmRunning, setIsSwarmRunning] = useState(swarmStatus === 'active');

  const getStatusDot = () => {
    switch (swarmStatus) {
      case 'active':
        return 'bg-status-success animate-pulse-slow';
      case 'paused':
        return 'bg-status-warning';
      case 'error':
        return 'bg-status-error';
      default:
        return 'bg-status-idle';
    }
  };

  const getStatusText = (status?: string) => {
    switch (status) {
      case 'active':
        return 'Active';
      case 'running':
        return 'Running';
      case 'completed':
        return 'Completed';
      case 'error':
        return 'Error';
      case 'waiting':
        return 'Waiting';
      case 'thinking':
        return 'Processing';
      case 'awaiting_approval':
        return 'Awaiting Approval';
      default:
        return 'Idle';
    }
  };

  const getSwarmStatusText = () => {
    switch (swarmStatus) {
      case 'active':
        return 'SWARM ACTIVE';
      case 'paused':
        return 'SWARM PAUSED';
      case 'error':
        return 'SWARM ERROR';
      default:
        return 'SWARM IDLE';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'success':
        return 'bg-status-success';
      case 'warning':
        return 'bg-status-warning';
      case 'error':
        return 'bg-status-error';
      case 'info':
        return 'bg-agent-scheduler';
      default:
        return 'bg-status-idle';
    }
  };

  const formatTime = (timestamp: string) => {
    const date = new Date(timestamp);
    return date.toLocaleTimeString('en-US', { 
      hour: '2-digit', 
      minute: '2-digit'
    });
  };

  useEffect(() => {
    setIsSwarmRunning(swarmStatus === 'active');
  }, [swarmStatus]);

  useEffect(() => {
    // Count pending approvals from logs
    const pendingCount = logs.filter(log => 
      log.level === 'warning' && log.message.includes('approval')
    ).length;
    setPendingApprovals(pendingCount);
  }, [logs]);

  const tabs = [
    { id: 'schedule', label: 'Schedule' },
    { 
      id: 'approvals', 
      label: 'Approvals', 
      badge: pendingApprovals, 
      badgeType: 'amber' as const 
    },
    { 
      id: 'risk', 
      label: 'Risk Flags', 
      badge: 1, // This would come from risk agent data
      badgeType: 'amber' as const 
    },
    { id: 'analytics', label: 'Analytics' },
    { id: 'social', label: 'Social Queue' }
  ];

  const getTabContent = () => {
    switch (activeTab) {
      case 'approvals':
        return (
          <div className="space-y-3">
            <p className="text-text-secondary text-sm">
              Pending approvals requiring your attention
            </p>
            {/* ApprovalQueue component will be rendered here */}
            <div className="text-center py-8 text-text-muted">
              Approval queue component will be integrated here
            </div>
          </div>
        );
      case 'risk':
        return (
          <div className="space-y-3">
            <p className="text-text-secondary text-sm">
              Active risk flags detected by the Risk Agent
            </p>
            <div className="text-center py-8 text-text-muted">
              Risk flags component will be integrated here
            </div>
          </div>
        );
      case 'analytics':
        return (
          <div className="space-y-3">
            <p className="text-text-secondary text-sm">
              Event analytics and performance metrics
            </p>
            <div className="text-center py-8 text-text-muted">
              Analytics dashboard will be integrated here
            </div>
          </div>
        );
      case 'social':
        return (
          <div className="space-y-3">
            <p className="text-text-secondary text-sm">
              Social media campaign queue and status
            </p>
            <div className="text-center py-8 text-text-muted">
              Social media queue will be integrated here
            </div>
          </div>
        );
      default:
        return (
          <div className="space-y-3">
            <p className="text-text-secondary text-sm">
              Generated event schedule and timeline
            </p>
            <div className="text-center py-8 text-text-muted">
              Schedule visualization will be integrated here
            </div>
          </div>
        );
    }
  };

  return (
    <div className="min-h-screen bg-bg-base">
      {/* Topbar */}
      <Topbar
        eventName={eventName}
        swarmStatus={swarmStatus}
        pendingApprovals={pendingApprovals}
        onNotificationsClick={onNotificationsClick}
      />

      {/* Main Dashboard Content - Neural Cartography Layout */}
      <div className="pt-14 pb-20 px-6">
        <div className="flex gap-6 h-[calc(100vh-8rem)]">
          {/* Left Panel - Agent Registry (240px) */}
          <div className="w-60 flex-shrink-0 lg:w-60">
            <AgentRegistryPanel
              agents={agents}
              selectedAgentId={selectedAgentId}
              onAgentSelect={onAgentSelect}
            />
          </div>

          {/* Center Panel - Swarm Graph (fluid) */}
          <div className="flex-1 min-w-0 glass-panel rounded-xl">
            <div className="h-full p-4">
              <SwarmGraph 
                agents={agents}
                selectedAgentId={selectedAgentId}
                onAgentSelect={onAgentSelect}
              />
            </div>
          </div>

          {/* Right Panel - System Logs (320px) */}
          <div className="w-80 flex-shrink-0 lg:w-80">
            <SystemLogsPanel logs={logs} />
          </div>
        </div>

        {/* Bottom Tab Panel */}
        <div className="mt-4">
          <BottomTabPanel
            tabs={tabs}
            activeTab={activeTab}
            onTabChange={setActiveTab}
          >
            {getTabContent()}
          </BottomTabPanel>
        </div>
      </div>

      {/* Control Rail */}
      <ControlRail
        isSwarmRunning={isSwarmRunning}
        hasEvent={hasEvent}
        hasParticipants={hasParticipants}
        onCreateEvent={onCreateEvent}
        onUploadCSV={onUploadCSV}
        onRunSwarm={onRunSwarm}
        onPauseSwarm={onPauseSwarm}
        onAddConflict={onAddConflict}
        onExport={onExport}
      />
    </div>
  );
}
