/**
 * Topbar Component - Neural Cartography Design
 * Fixed top navigation with system status, notifications, and user controls
 */

'use client';

import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Bell, Settings, User, LogOut, ChevronDown, Hexagon } from 'lucide-react';

interface TopbarProps {
  eventName?: string;
  swarmStatus?: 'idle' | 'active' | 'paused' | 'error';
  pendingApprovals?: number;
  onNotificationsClick?: () => void;
}

export default function Topbar({ 
  eventName = 'No Event Selected', 
  swarmStatus = 'idle',
  pendingApprovals = 0,
  onNotificationsClick 
}: TopbarProps) {
  const [isUserMenuOpen, setIsUserMenuOpen] = useState(false);
  const [isScrolled, setIsScrolled] = useState(false);

  useEffect(() => {
    const handleScroll = () => {
      setIsScrolled(window.scrollY > 10);
    };
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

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

  const getStatusText = () => {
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

  return (
    <div className="fixed top-0 left-0 right-0 h-14 bg-bg-surface border-b border-border-dim z-50 flex items-center justify-between px-6">
      {/* Left Section */}
      <div className="flex items-center space-x-6">
        <h1 className="font-display text-lg font-bold text-text-primary">
          {eventName}
        </h1>
        
        {/* Swarm Status Pill */}
        <div className="swarm-status-pill">
          <div className="swarm-status-dot"></div>
          <span className="font-mono text-xs uppercase tracking-wider">
            {getStatusText()}
          </span>
        </div>
      </div>

      {/* Right Section */}
      <div className="flex items-center space-x-4">
        {/* Notifications */}
        <button
          onClick={onNotificationsClick}
          className="relative p-2 rounded-lg text-text-muted hover:text-text-primary hover:bg-bg-overlay transition-all duration-200"
        >
          <Bell size={18} />
          {pendingApprovals > 0 && (
            <span className="absolute -top-1 -right-1 w-5 h-5 bg-status-error rounded-full flex items-center justify-center text-xs font-display text-bg-void animate-pulse">
              {pendingApprovals}
            </span>
          )}
        </button>

        {/* User Profile */}
        <div className="flex items-center space-x-3">
          <div className="w-8 h-8 rounded-full bg-gradient-to-br from-agent-scheduler to-agent-email flex items-center justify-center">
            <span className="text-xs font-display text-bg-void">A</span>
          </div>
          <span className="text-sm text-text-primary">Admin</span>
        </div>
      </div>
    </div>
  );
}
