/**
 * Bottom Tab Panel Component - Neural Cartography Design
 * Tab panel for Schedule/Approvals/Risk/Analytics content switching
 */

'use client';

import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface TabItem {
  id: string;
  label: string;
  badge?: number;
  badgeType?: 'amber' | 'red' | 'green';
}

interface BottomTabPanelProps {
  tabs: TabItem[];
  activeTab: string;
  onTabChange: (tabId: string) => void;
  children: React.ReactNode;
  className?: string;
}

export default function BottomTabPanel({
  tabs,
  activeTab,
  onTabChange,
  children,
  className = ''
}: BottomTabPanelProps) {
  const [isCollapsed, setIsCollapsed] = useState(false);

  const getBadgeClass = (type?: 'amber' | 'red' | 'green') => {
    const baseClass = 'badge';
    const typeClass = type ? type : '';
    return `${baseClass} ${typeClass}`;
  };

  const activeTabContent = tabs.find(tab => tab.id === activeTab);

  return (
    <motion.div
      className={`glass-panel rounded-lg ${className}`}
      initial={{ y: 20, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.3, delay: 0.5 }}
    >
      {/* Tab Navigation */}
      <div className="flex items-center justify-between p-4 border-b border-border-subtle">
        <div className="flex space-x-1">
          {tabs.map((tab) => (
            <motion.button
              key={tab.id}
              onClick={() => onTabChange(tab.id)}
              className={`tab-button ${activeTab === tab.id ? 'active' : ''}`}
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
            >
              {tab.label}
              {tab.badge && tab.badge > 0 && (
                <span className={getBadgeClass(tab.badgeType)}>
                  {tab.badge > 99 ? '99+' : tab.badge}
                </span>
              )}
            </motion.button>
          ))}
        </div>

        {/* Collapse Toggle */}
        <button
          onClick={() => setIsCollapsed(!isCollapsed)}
          className="p-1 rounded text-text-muted hover:text-text-primary transition-colors"
        >
          <motion.svg
            width="16"
            height="16"
            viewBox="0 0 16 16"
            fill="none"
            animate={{ rotate: isCollapsed ? 180 : 0 }}
            transition={{ duration: 0.2 }}
          >
            <path
              d="M4 6L8 10L12 6"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </motion.svg>
        </button>
      </div>

      {/* Tab Content */}
      <AnimatePresence mode="wait">
        {!isCollapsed && (
          <motion.div
            key={activeTab}
            className="p-4 min-h-[200px] max-h-[400px] overflow-y-auto"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            transition={{ duration: 0.2 }}
          >
            {children}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Collapsed State Indicator */}
      <AnimatePresence>
        {isCollapsed && activeTabContent && (
          <motion.div
            className="px-4 py-2 text-xs text-text-secondary"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
          >
            {activeTabContent.label}
            {activeTabContent.badge && activeTabContent.badge > 0 && (
              <span className={`ml-2 ${getBadgeClass(activeTabContent.badgeType)}`}>
                {activeTabContent.badge > 99 ? '99+' : activeTabContent.badge}
              </span>
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
