'use client';

import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface ApprovalCardProps {
  id: string;
  title: string;
  description: string;
  agentName: string;
  timestamp: string;
  priority: 'low' | 'medium' | 'high' | 'critical';
  status: 'pending' | 'approved' | 'rejected';
  onApprove?: (id: string) => void;
  onReject?: (id: string) => void;
  onViewDetails?: (id: string) => void;
}

export default function ApprovalCard({
  id,
  title,
  description,
  agentName,
  timestamp,
  priority,
  status,
  onApprove,
  onReject,
  onViewDetails
}: ApprovalCardProps) {
  const [isExpanded, setIsExpanded] = useState(false);

  const priorityConfig = {
    low: {
      color: 'text-status-success',
      bg: 'bg-status-success/10',
      border: 'border-status-success/30',
      glow: 'glow-success'
    },
    medium: {
      color: 'text-status-warning',
      bg: 'bg-status-warning/10',
      border: 'border-status-warning/30',
      glow: 'glow-warning'
    },
    high: {
      color: 'text-agent-email',
      bg: 'bg-agent-email/10',
      border: 'border-agent-email/30',
      glow: 'glow-violet'
    },
    critical: {
      color: 'text-status-error',
      bg: 'bg-status-error/10',
      border: 'border-status-error/30',
      glow: 'glow-error'
    }
  };

  const config = priorityConfig[priority];

  const handleApprove = () => {
    onApprove?.(id);
  };

  const handleReject = () => {
    onReject?.(id);
  };

  const handleViewDetails = () => {
    setIsExpanded(!isExpanded);
    onViewDetails?.(id);
  };

  return (
    <motion.div
      className={`glass-panel rounded-xl p-4 border-l-4 ${config.border} cursor-pointer transition-all duration-300`}
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ 
        transform: 'translateX(4px)',
        boxShadow: '0 10px 30px rgba(0, 0, 0, 0.3)'
      }}
    >
      {/* Header */}
      <div className="flex items-start justify-between mb-3">
        <div className="flex-1">
          <div className="flex items-center space-x-2 mb-2">
            <div className={`w-2 h-2 rounded-full animate-pulse-slow ${config.bg.replace('bg-', 'bg-')}`} />
            <span className={`text-xs font-mono ${config.color} uppercase`}>
              {priority} Priority
            </span>
            <span className="text-xs text-text-muted">
              • {new Date(timestamp).toLocaleTimeString()}
            </span>
          </div>
          
          <h3 className="text-h2 text-text-primary mb-2">
            {title}
          </h3>
          
          <p className="text-body text-text-secondary text-sm">
            {description}
          </p>
        </div>
        
        {/* Status Badge */}
        <div className={`px-3 py-1 rounded-full text-xs font-mono ${
          status === 'pending' ? 'bg-status-warning/20 text-status-warning animate-pulse-slow' :
          status === 'approved' ? 'bg-status-success/20 text-status-success' :
          'bg-status-error/20 text-status-error'
        }`}>
          {status.toUpperCase()}
        </div>
      </div>

      {/* Agent Info */}
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center space-x-2">
          <div className="w-6 h-6 rounded-full bg-agent-scheduler/20 flex items-center justify-center">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
              <circle cx="12" cy="7" r="4"/>
            </svg>
          </div>
          <span className="text-xs text-text-secondary">
            {agentName}
          </span>
        </div>
        
        <button
          onClick={handleViewDetails}
          className="text-xs text-agent-scheduler hover:text-agent-scheduler/80 transition-colors"
        >
          {isExpanded ? 'Hide Details' : 'View Details'}
        </button>
      </div>

      {/* Expanded Details */}
      <AnimatePresence>
        {isExpanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.3 }}
            className="overflow-hidden"
          >
            <div className="border-t border-border-subtle pt-3 mt-3">
              <div className="space-y-2">
                <div className="flex justify-between text-xs">
                  <span className="text-text-muted">Request ID:</span>
                  <span className="font-mono text-text-secondary">{id}</span>
                </div>
                <div className="flex justify-between text-xs">
                  <span className="text-text-muted">Created:</span>
                  <span className="text-text-secondary">
                    {new Date(timestamp).toLocaleString()}
                  </span>
                </div>
                <div className="flex justify-between text-xs">
                  <span className="text-text-muted">Impact:</span>
                  <span className={`${config.color} font-mono`}>
                    {priority === 'critical' ? 'System-wide' :
                     priority === 'high' ? 'Major' :
                     priority === 'medium' ? 'Moderate' : 'Minor'}
                  </span>
                </div>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Action Buttons */}
      {status === 'pending' && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="flex space-x-2 mt-4"
        >
          <button
            onClick={handleReject}
            className="flex-1 px-3 py-2 bg-status-error/20 text-status-error rounded-lg text-xs font-mono hover:bg-status-error/30 transition-colors"
          >
            REJECT
          </button>
          <button
            onClick={handleApprove}
            className="flex-1 px-3 py-2 bg-status-success/20 text-status-success rounded-lg text-xs font-mono hover:bg-status-success/30 transition-colors"
          >
            APPROVE
          </button>
        </motion.div>
      )}

      {/* Bio-electrical Glow Effect */}
      {status === 'pending' && (
        <motion.div
          className="absolute inset-0 rounded-xl pointer-events-none"
          initial={{ opacity: 0 }}
          animate={{ opacity: [0, 0.2, 0] }}
          transition={{ duration: 2, repeat: Infinity }}
        >
          <div className={`absolute inset-0 rounded-xl ${config.glow}`} />
        </motion.div>
      )}
    </motion.div>
  );
}
