'use client';

import React, { useState, useEffect } from 'react';
import DashboardLayout from '../../components/layout/DashboardLayout';
import EventCreationForm from '../../components/events/EventCreationForm';
import { EventTypeConfig, GeneratedAgent, generateAgentsForEvent } from '../../lib/eventTypes';

// Type definitions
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
  capabilities?: string[];
  customizations?: Record<string, any>;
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

export default function DashboardPage() {
  const [hasMounted, setHasMounted] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [selectedAgentId, setSelectedAgentId] = useState<string>('');
  const [eventName, setEventName] = useState('TechSummit 2026');
  const [swarmStatus, setSwarmStatus] = useState<'idle' | 'active' | 'paused' | 'error'>('idle');
  const [showEventCreation, setShowEventCreation] = useState(false);
  const [currentEventConfig, setCurrentEventConfig] = useState<EventTypeConfig | null>(null);
  
  useEffect(() => {
    const timer = setTimeout(() => {
      setHasMounted(true);
      setIsLoading(false);
    }, 100);
    return () => clearTimeout(timer);
  }, []);

  // Default agents for initial state
  const [agents, setAgents] = useState<Agent[]>([
    { 
      id: 'scheduler_agent', 
      name: 'Scheduler', 
      status: 'idle', 
      color: '#00E5FF', 
      taskCount: 0,
      capabilities: ['conflict_detection', 'room_allocation', 'timeline_optimization', 'resource_coordination']
    },
    { 
      id: 'email_agent', 
      name: 'Email Agent', 
      status: 'idle', 
      color: '#A855F7', 
      taskCount: 0,
      capabilities: ['campaign_management', 'personalization', 'automation', 'analytics']
    },
    { 
      id: 'social_agent', 
      name: 'Social Agent', 
      status: 'idle', 
      color: '#3B82F6', 
      taskCount: 0,
      capabilities: ['content_generation', 'scheduling', 'engagement_tracking', 'hashtag_management']
    },
    { 
      id: 'volunteer_agent', 
      name: 'Volunteer Agent', 
      status: 'idle', 
      color: '#10B981', 
      taskCount: 0,
      capabilities: ['recruitment', 'assignment', 'coordination', 'communication']
    },
    { 
      id: 'risk_agent', 
      name: 'Risk Agent', 
      status: 'idle', 
      color: '#F59E0B', 
      taskCount: 0,
      capabilities: ['risk_assessment', 'mitigation', 'monitoring', 'alerting']
    },
    { 
      id: 'analytics_agent', 
      name: 'Analytics Agent', 
      status: 'idle', 
      color: '#F472B6', 
      taskCount: 0,
      capabilities: ['data_analysis', 'reporting', 'insights', 'prediction']
    },
  ]);
  
  const [logs, setLogs] = useState<LogEntry[]>([
    {
      id: '1',
      agentName: 'System',
      action: 'INIT',
      message: 'Dashboard initialized',
      level: 'info',
      timestamp: new Date().toISOString()
    }
  ]);

  // WebSocket connection for real-time updates
  useEffect(() => {
    if (!hasMounted) return;

    const connectWebSocket = () => {
      try {
        const ws = new WebSocket('ws://localhost:8000/ws/events');
        
        ws.onopen = () => {
          console.log('WebSocket connected');
          // Add connection log
          setLogs(prev => [...prev, {
            id: Date.now().toString(),
            agentName: 'System',
            action: 'CONNECT',
            message: 'WebSocket connection established',
            level: 'success',
            timestamp: new Date().toISOString()
          }]);
        };
        
        ws.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data);
            
            if (data.type === 'agent_status') {
              const agentId = data.agentId;
              const updates = data.updates;
              
              setAgents(prev => prev.map(agent => 
                agent.id === agentId 
                  ? { ...agent, ...updates }
                  : agent
              ));

              // Add log entry for agent status change
              setLogs(prev => [...prev, {
                id: Date.now().toString(),
                agentName: agents.find(a => a.id === agentId)?.name || 'Unknown',
                action: 'STATUS',
                message: `Status changed to ${updates.status}`,
                level: updates.status === 'error' ? 'error' : 'info',
                timestamp: new Date().toISOString()
              }]);
            } else if (data.type === 'log') {
              setLogs(prev => [...prev, {
                id: Date.now().toString(),
                agentName: data.agentName,
                action: data.action,
                message: data.message,
                level: data.level || 'info',
                timestamp: data.timestamp || new Date().toISOString(),
                duration: data.duration
              }]);
            } else if (data.type === 'swarm_status') {
              setSwarmStatus(data.status);
              setEventName(data.eventName || eventName);
            }
          } catch (error) {
            console.error('Error parsing WebSocket message:', error);
          }
        };
        
        ws.onclose = () => {
          console.log('WebSocket disconnected');
          // Add disconnection log
          setLogs(prev => [...prev, {
            id: Date.now().toString(),
            agentName: 'System',
            action: 'DISCONNECT',
            message: 'WebSocket connection lost',
            level: 'warning',
            timestamp: new Date().toISOString()
          }]);
          
          // Attempt to reconnect after 3 seconds
          setTimeout(connectWebSocket, 3000);
        };
        
        ws.onerror = (error) => {
          console.error('WebSocket error:', error);
          setLogs(prev => [...prev, {
            id: Date.now().toString(),
            agentName: 'System',
            action: 'ERROR',
            message: 'WebSocket connection error',
            level: 'error',
            timestamp: new Date().toISOString()
          }]);
        };
        
        return ws;
      } catch (error) {
        console.error('Failed to create WebSocket connection:', error);
        return null;
      }
    };

    const ws = connectWebSocket();
    
    return () => {
      if (ws) {
        ws.close();
      }
    };
  }, [hasMounted]);

  const handleAgentSelect = (agentId: string) => {
    setSelectedAgentId(agentId);
  };

  const handleNotificationsClick = () => {
    // Show notifications panel or alert
    const notificationCount = logs.filter(log => log.level === 'warning' || log.level === 'error').length;
    alert(`You have ${notificationCount} notifications requiring attention.`);
  };

  const handleCreateEvent = () => {
    setShowEventCreation(true);
  };

  const handleEventCreated = (eventConfig: any) => {
    // Update the dashboard with the new event configuration
    setEventName(eventConfig.metadata.eventName);
    setCurrentEventConfig(eventConfig.eventType);
    
    // Convert generated agents to dashboard format
    const newAgents = eventConfig.agents.map((genAgent: GeneratedAgent) => ({
      id: genAgent.id,
      name: genAgent.name,
      status: 'idle' as const,
      color: genAgent.color,
      taskCount: 0,
      capabilities: genAgent.capabilities,
      customizations: genAgent.customizations
    }));
    
    setAgents(newAgents);
    setShowEventCreation(false);
    
    // Add log entry
    setLogs(prev => [...prev, {
      id: Date.now().toString(),
      agentName: 'System',
      action: 'CREATE',
      message: `Event "${eventConfig.metadata.eventName}" created with ${newAgents.length} agents`,
      level: 'success',
      timestamp: new Date().toISOString()
    }]);
  };

  const handleUploadCSV = () => {
    // Create a file input for CSV upload
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.csv';
    input.onchange = (e) => {
      const file = (e.target as HTMLInputElement).files?.[0];
      if (file) {
        setLogs(prev => [...prev, {
          id: Date.now().toString(),
          agentName: 'System',
          action: 'UPLOAD',
          message: `CSV file "${file.name}" uploaded successfully`,
          level: 'success',
          timestamp: new Date().toISOString()
        }]);
      }
    };
    input.click();
  };

  const handleRunSwarm = async () => {
    try {
      setSwarmStatus('active');
      
      // Update all agents to running status
      setAgents(prev => prev.map(agent => ({
        ...agent,
        status: 'running' as const,
        progress: 0,
        taskCount: agent.id === 'scheduler_agent' ? 1 : 0
      })));

      // Add swarm start log
      setLogs(prev => [...prev, {
        id: Date.now().toString(),
        agentName: 'System',
        action: 'START',
        message: 'Swarm execution initiated',
        level: 'info',
        timestamp: new Date().toISOString()
      }]);

      // Call backend API
      const response = await fetch('http://localhost:8000/api/swarm/techsummit-2026/start', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          config: {},
          user_id: 'demo-user'
        })
      });

      if (!response.ok) {
        throw new Error(`Failed to start swarm: ${response.status}`);
      }

      // Simulate agent progress
      setTimeout(() => {
        setAgents(prev => prev.map(agent => 
          agent.id === 'scheduler_agent' 
            ? { ...agent, progress: 50, status: 'running' }
            : agent
        ));
      }, 2000);

      setTimeout(() => {
        setAgents(prev => prev.map(agent => 
          agent.id === 'scheduler_agent' 
            ? { ...agent, progress: 100, status: 'completed', taskCount: 1 }
            : agent
        ));

        setLogs(prev => [...prev, {
          id: Date.now().toString(),
          agentName: 'Scheduler Agent',
          action: 'COMPLETE',
          message: 'Schedule generation completed',
          level: 'success',
          timestamp: new Date().toISOString(),
          duration: 4000
        }]);
      }, 4000);

    } catch (error) {
      console.error('Failed to start swarm:', error);
      setSwarmStatus('error');
      setAgents(prev => prev.map(agent => ({ ...agent, status: 'idle', progress: undefined })));
    }
  };

  const handlePauseSwarm = () => {
    setSwarmStatus('paused');
    setAgents(prev => prev.map(agent => ({ ...agent, status: 'waiting' })));
  };

  const handleAddConflict = () => {
    console.log('Add conflict clicked');
    // Simulate conflict detection
    setLogs(prev => [...prev, {
      id: Date.now().toString(),
      agentName: 'Scheduler Agent',
      action: 'CONFLICT',
      message: 'Speaker double-booking detected: Bob Chen in Main Hall and Room B at 14:00',
      level: 'warning',
      timestamp: new Date().toISOString()
    }]);
  };

  const handleExport = (type: 'schedule' | 'logs' | 'report') => {
    // Create actual downloadable content
    let content = '';
    let filename = '';
    
    switch (type) {
      case 'schedule':
        content = `Event Schedule - ${eventName}\n\nGenerated: ${new Date().toLocaleString()}\n\nSchedule:\n- 09:00 - Registration\n- 10:00 - Opening Keynote\n- 11:00 - Technical Sessions\n- 12:30 - Lunch Break\n- 14:00 - Workshops\n- 16:00 - Closing Session`;
        filename = `${eventName.replace(/\s+/g, '_')}_schedule.csv`;
        break;
      case 'logs':
        content = logs.map(log => 
          `${log.timestamp},${log.agentName},${log.action},${log.level},${log.message}`
        ).join('\n');
        filename = `${eventName.replace(/\s+/g, '_')}_logs.csv`;
        break;
      case 'report':
        content = `Event Report - ${eventName}\n\nGenerated: ${new Date().toLocaleString()}\n\nSummary:\n- Total Agents: ${agents.length}\n- Active Agents: ${agents.filter(a => a.status === 'running').length}\n- Completed Tasks: ${agents.reduce((sum, a) => sum + (a.taskCount || 0), 0)}\n- Total Log Entries: ${logs.length}\n- Warnings: ${logs.filter(l => l.level === 'warning').length}\n- Errors: ${logs.filter(l => l.level === 'error').length}`;
        filename = `${eventName.replace(/\s+/g, '_')}_report.txt`;
        break;
    }
    
    // Create and download file
    const blob = new Blob([content], { type: 'text/plain' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    window.URL.revokeObjectURL(url);
    
    // Add log entry
    setLogs(prev => [...prev, {
      id: Date.now().toString(),
      agentName: 'System',
      action: 'EXPORT',
      message: `${type.charAt(0).toUpperCase() + type.slice(1)} exported successfully`,
      level: 'success',
      timestamp: new Date().toISOString()
    }]);
  };

  if (!hasMounted) {
    return (
      <div className="min-h-screen bg-bg-base flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 border-2 border-agent-scheduler border-t-transparent rounded-full animate-spin mx-auto mb-4" />
          <p className="text-text-secondary">Initializing Swarm Command Center...</p>
        </div>
      </div>
    );
  }

  if (showEventCreation) {
    return (
      <EventCreationForm
        onEventCreate={handleEventCreated}
        onCancel={() => setShowEventCreation(false)}
      />
    );
  }

  return (
    <DashboardLayout
      eventName={eventName}
      swarmStatus={swarmStatus}
      agents={agents}
      logs={logs}
      selectedAgentId={selectedAgentId}
      onAgentSelect={handleAgentSelect}
      onNotificationsClick={handleNotificationsClick}
      onCreateEvent={handleCreateEvent}
      onUploadCSV={handleUploadCSV}
      onRunSwarm={handleRunSwarm}
      onPauseSwarm={handlePauseSwarm}
      onAddConflict={handleAddConflict}
      onExport={handleExport}
    />
  );
}
