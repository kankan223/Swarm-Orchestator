'use client';

import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface MetricCardProps {
  title: string;
  value: number | string;
  unit?: string;
  description?: string;
  trend?: {
    value: number;
    direction: 'up' | 'down' | 'neutral';
  };
  icon?: React.ReactNode;
  color?: 'primary' | 'secondary' | 'success' | 'warning' | 'error';
  sparkline?: number[];
  size?: 'sm' | 'md' | 'lg' | 'xl';
  loading?: boolean;
  className?: string;
}

export default function MetricCard({
  title,
  value,
  unit = '',
  description,
  trend,
  icon,
  color = 'primary',
  sparkline = [],
  size = 'md',
  loading = false,
  className = ''
}: MetricCardProps) {
  const [displayValue, setDisplayValue] = useState(0);
  const [isVisible, setIsVisible] = useState(false);
  const cardRef = useRef<HTMLDivElement>(null);

  // Counter animation
  useEffect(() => {
    if (typeof value === 'number' && isVisible) {
      const increment = value / 50; // Animate over 50 steps (50 * 16ms = 800ms)
      let current = 0;
      const timer = setInterval(() => {
        current += increment;
        if (current >= value) {
          setDisplayValue(value);
          clearInterval(timer);
        } else {
          setDisplayValue(Math.floor(current));
        }
      }, 16);
      return () => clearInterval(timer);
    } else if (typeof value === 'string') {
      setDisplayValue(0); // Reset for string values
      setTimeout(() => setDisplayValue(1), 100); // Trigger string animation
    }
  }, [value, isVisible]);

  // Intersection observer for trigger animation
  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setIsVisible(true);
        }
      },
      { threshold: 0.1 }
    );

    if (cardRef.current) {
      observer.observe(cardRef.current);
    }

    return () => {
      if (cardRef.current) {
        observer.unobserve(cardRef.current);
      }
    };
  }, []);

  // Size configurations
  const sizeConfig = {
    sm: {
      padding: 'p-3',
      titleSize: 'text-xs',
      valueSize: 'text-lg',
      iconSize: 'w-4 h-4'
    },
    md: {
      padding: 'p-4',
      titleSize: 'text-sm',
      valueSize: 'text-xl',
      iconSize: 'w-5 h-5'
    },
    lg: {
      padding: 'p-6',
      titleSize: 'text-base',
      valueSize: 'text-2xl',
      iconSize: 'w-6 h-6'
    },
    xl: {
      padding: 'p-8',
      titleSize: 'text-lg',
      valueSize: 'text-3xl',
      iconSize: 'w-8 h-8'
    }
  };

  const config = sizeConfig[size];

  // Color configurations
  const colorConfig = {
    primary: {
      bg: 'bg-agent-scheduler/10',
      text: 'text-agent-scheduler',
      border: 'border-agent-scheduler/30',
      glow: 'glow-cyan',
      icon: 'text-agent-scheduler'
    },
    secondary: {
      bg: 'bg-agent-email/10',
      text: 'text-agent-email',
      border: 'border-agent-email/30',
      glow: 'glow-violet',
      icon: 'text-agent-email'
    },
    success: {
      bg: 'bg-status-success/10',
      text: 'text-status-success',
      border: 'border-status-success/30',
      glow: 'glow-green',
      icon: 'text-status-success'
    },
    warning: {
      bg: 'bg-status-warning/10',
      text: 'text-status-warning',
      border: 'border-status-warning/30',
      glow: 'glow-warning',
      icon: 'text-status-warning'
    },
    error: {
      bg: 'bg-status-error/10',
      text: 'text-status-error',
      border: 'border-status-error/30',
      glow: 'glow-error',
      icon: 'text-status-error'
    }
  };

  const colors = colorConfig[color];

  // Sparkline component
  const Sparkline = () => {
    if (sparkline.length === 0) return null;

    const max = Math.max(...sparkline);
    const min = Math.min(...sparkline);
    const range = max - min || 1;

    return (
      <div className="flex items-end space-x-1 h-8">
        {sparkline.map((value, index) => (
          <div
            key={index}
            className="flex-1 bg-current rounded-full"
            style={{
              height: `${((value - min) / range) * 100}%`,
              opacity: 0.3 + ((value - min) / range) * 0.4
            }}
          />
        ))}
      </div>
    );
  };

  return (
    <motion.div
      ref={cardRef}
      className={`glass-panel rounded-xl cursor-pointer transition-all duration-300 ${config.padding} ${className || ''}`}
      whileHover={{ 
        transform: 'translateY(-4px)', 
        boxShadow: '0 20px 60px rgba(0, 0, 0, 0.5)',
        borderColor: `rgba(${colors.border.replace('border-', '').replace(/[()]/g, '').replace(' ', ', ')}, 0.3)`
      }}
      whileTap={{ scale: 0.98 }}
    >
      {/* Content */}
      <div className="flex items-start justify-between">
        {/* Left Section */}
        <div className="flex-1">
          {/* Icon */}
          {icon && (
            <div className={`flex items-center justify-center ${color && colorConfig[color]?.icon} rounded-lg mb-3`}>
              {icon}
            </div>
          )}
          
          {/* Title */}
          <div className={`${config.titleSize} font-display text-text-secondary mb-1`}>
            {title}
          </div>
          
          {/* Value */}
          <div className="flex items-baseline space-x-1">
            <span className={`${config.valueSize} font-display text-text-primary font-bold`}>
              {typeof value === 'number' ? displayValue : value}
            </span>
            {unit && (
              <span className={`${config.titleSize} text-text-muted`}>
                {unit}
              </span>
            )}
            
            {/* Trend */}
            {trend && (
              <div className={`flex items-center text-xs ${
                trend.direction === 'up' ? 'text-status-success' : 
                trend.direction === 'down' ? 'text-status-error' : 'text-text-muted'
              }`}>
                <svg 
                  className={`w-3 h-3 mr-1 ${
                    trend.direction === 'down' ? 'rotate-180' : ''
                  }`}
                  fill="none" 
                  stroke="currentColor" 
                  strokeWidth="2"
                  viewBox="0 0 24 24"
                >
                  <polyline points="6 9 12 15 18"></polyline>
                </svg>
                <span className="font-mono">
                  {Math.abs(trend.value)}%
                </span>
              </div>
            )}
          </div>
          
          {/* Description */}
          {description && (
            <div className="text-xs text-text-muted mt-2 max-w-xs">
              {description}
            </div>
          )}
          
          {/* Sparkline */}
          {sparkline.length > 0 && (
            <div className="mt-3">
              <Sparkline />
            </div>
          )}
        </div>
        
        {/* Right Section - Loading State */}
        {loading && (
          <div className="flex items-center justify-center">
            <div className="w-8 h-8 border-2 border-current border-t-transparent rounded-full animate-spin" />
          </div>
        )}
      </div>

      {/* Bio-electrical Effects */}
      <AnimatePresence>
        {isVisible && !loading && (
          <motion.div
            className="absolute inset-0 rounded-xl pointer-events-none"
            initial={{ opacity: 0 }}
            animate={{ opacity: [0, 0.3, 0] }}
            transition={{ duration: 2, repeat: Infinity }}
          >
            <div className={`absolute inset-0 rounded-xl ${colors.glow}`} />
          </motion.div>
        )}
      </AnimatePresence>

      {/* Hover Effect */}
      <motion.div
        className="absolute inset-0 rounded-xl pointer-events-none opacity-0"
        whileHover={{ opacity: 1 }}
        style={{
        background: `radial-gradient(circle at 50% 50%, ${colors.text.replace('text-', 'rgba(').replace(')', ', ')}, transparent 60%)`,
      }}
      />
    </motion.div>
  );
}
