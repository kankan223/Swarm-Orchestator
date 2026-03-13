'use client';

import React, { useState, useEffect } from 'react';
import Link from 'next/link';
import { motion } from 'framer-motion';
import NeuralMesh from '../components/landing/NeuralMesh';

// Stats Counter Component
const StatsCounter: React.FC<{ end: number; duration: number; suffix?: string }> = ({ end, duration, suffix = '' }) => {
  const [count, setCount] = useState(0);
  const [isVisible, setIsVisible] = useState(false);
  const ref = React.useRef<HTMLDivElement>(null);

  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setIsVisible(true);
        }
      },
      { threshold: 0.1 }
    );

    if (ref.current) {
      observer.observe(ref.current);
    }

    return () => {
      if (ref.current) {
        observer.unobserve(ref.current);
      }
    };
  }, []);

  useEffect(() => {
    if (!isVisible) return;

    const increment = end / (duration / 16);
    let current = 0;

    const timer = setInterval(() => {
      current += increment;
      if (current >= end) {
        setCount(end);
        clearInterval(timer);
      } else {
        setCount(Math.floor(current));
      }
    }, 16);

    return () => clearInterval(timer);
  }, [isVisible, end, duration]);

  return (
    <div ref={ref} className="font-mono text-2xl font-bold text-agent-scheduler">
      {count}{suffix}
    </div>
  );
};

export default function LandingPage() {
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const handleScroll = () => {
      setScrolled(window.scrollY > 50);
    };

    window.addEventListener('scroll', handleScroll);
    handleScroll(); // Initial check

    return () => {
      window.removeEventListener('scroll', handleScroll);
    };
  }, []);

  return (
    <main className="min-h-screen bg-bg-base">
      {/* Hero Section - Living Neural Mesh */}
      <section className="relative min-h-screen flex items-center justify-center overflow-hidden">
        {/* WebGL Neural Mesh Background */}
        <NeuralMesh />
        
        {/* Hero Content */}
        <div className="relative z-10">
          <div className="text-center px-4 max-w-6xl mx-auto">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.2 }}
              className="font-mono text-sm mb-4 tracking-widest text-agent-scheduler"
            >
              ◈ MULTI-AGENT AI ORCHESTRATION PLATFORM
            </motion.div>
            
            <motion.h1
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.8, delay: 0.3 }}
              className="font-display text-hero text-text-primary mb-6"
            >
              THE SWARM
              <br />
              INTELLIGENCE
              <br />
              NETWORK.
            </motion.h1>
            
            <motion.p
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.4 }}
              className="font-body text-lg max-w-2xl mx-auto mb-8 text-text-secondary"
            >
              Automate the entire operational lifecycle of large-scale technical events.
              Eight specialized AI agents, one unified command center.
            </motion.p>
            
            <div className="flex gap-4 justify-center">
              <motion.a
                href="/dashboard"
                className="btn-primary"
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                Initialize Swarm
              </motion.a>
              <motion.a
                href="/docs"
                className="font-display text-sm font-semibold tracking-wider uppercase px-8 py-4 border border-border-dim text-text-primary rounded-lg hover:border-agent-scheduler transition-all"
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
              >
                Developer API
              </motion.a>
            </div>
          </div>
        </div>
        
        {/* Floating Dashboard Preview */}
        <motion.div
          initial={{ opacity: 0, x: 100 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.8, delay: 0.6 }}
          className="absolute right-8 top-1/2 transform -translate-y-1/2 glass-panel rounded-xl p-6 max-w-sm"
        >
          <div className="flex items-center justify-between mb-4">
            <span className="text-xs font-mono text-agent-scheduler">
              LIVE
            </span>
            <div className="w-2 h-2 rounded-full animate-pulse-slow bg-agent-scheduler"></div>
          </div>
          
          {/* Mini Dashboard Preview */}
          <div className="space-y-2">
            <div className="flex justify-between text-xs">
              <span className="text-text-secondary">Scheduler</span>
              <span className="text-status-success">●</span>
            </div>
            <div className="flex justify-between text-xs">
              <span className="text-text-secondary">Email</span>
              <span className="text-status-warning">●</span>
            </div>
            <div className="flex justify-between text-xs">
              <span className="text-text-secondary">Social</span>
              <span className="text-agent-social">●</span>
            </div>
          </div>
          
          <div className="h-px rounded-full mb-2 bg-bg-elevated">
            <div className="h-full rounded-full" style={{ width: '60%', backgroundColor: 'var(--agent-scheduler)' }} />
          </div>
        </motion.div>
      </section>

      {/* Stats Bar */}
      <section className="py-20 px-6 bg-bg-surface">
        <div className="max-w-6xl mx-auto">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
            <div className="text-center">
              <StatsCounter end={8} duration={2000} suffix="+" />
              <p className="text-text-secondary mt-2">AI Agents</p>
            </div>
            <div className="text-center">
              <StatsCounter end={2} duration={1500} suffix="s" />
              <p className="text-text-secondary mt-2">Response Time</p>
            </div>
            <div className="text-center">
              <StatsCounter end={100} duration={2500} suffix="%" />
              <p className="text-text-secondary mt-2">Automated</p>
            </div>
            <div className="text-center">
              <StatsCounter end={24} duration={3000} suffix="/7" />
              <p className="text-text-secondary mt-2">Availability</p>
            </div>
          </div>
        </div>
      </section>

      {/* Features Bento Grid */}
      <section className="py-20 px-6">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="text-h1 text-text-primary mb-4">Neural Cartography Features</h2>
            <p className="text-body text-text-secondary max-w-3xl mx-auto">
              Experience the future of event management through distributed AI intelligence
            </p>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {/* Agent Orchestration - 2x2 */}
            <motion.div 
              className="col-span-1 md:col-span-2 lg:col-span-2 row-span-2 glass-panel rounded-2xl p-8 overflow-hidden relative cursor-pointer transition-all duration-300 hover:transform hover:-translate-y-2"
              whileHover={{ scale: 1.02 }}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.1 }}
            >
              <div className="relative z-10">
                <div className="text-agent-scheduler mb-4">
                  <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                  </svg>
                </div>
                <h3 className="text-h2 text-text-primary mb-4">Agent Orchestration</h3>
                <p className="text-body text-text-secondary mb-6">
                  Watch as eight specialized AI agents coordinate in real-time, each with unique intelligence and capabilities.
                </p>
                <div className="flex items-center space-x-2 text-sm text-agent-scheduler">
                  <span>Live Swarm Visualization</span>
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <polyline points="9 18 15 12 9 6"/>
                  </svg>
                </div>
              </div>
            </motion.div>

            {/* Dynamic Scheduling - 1x2 */}
            <motion.div 
              className="col-span-1 row-span-2 glass-panel rounded-2xl p-6 overflow-hidden relative cursor-pointer transition-all duration-300 hover:transform hover:-translate-y-2"
              whileHover={{ scale: 1.02 }}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.2 }}
            >
              <div className="relative z-10">
                <div className="text-agent-social mb-4">
                  <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <line x1="18" y1="20" x2="18" y2="10"/>
                    <line x1="12" y1="20" x2="12" y2="4"/>
                    <line x1="6" y1="20" x2="6" y2="14"/>
                  </svg>
                </div>
                <h3 className="text-h2 text-text-primary mb-3">Dynamic Scheduling</h3>
                <p className="text-body text-text-secondary text-sm">
                  Intelligent conflict detection and automated resolution with real-time Gantt visualization.
                </p>
              </div>
            </motion.div>

            {/* Email Automation - 1x1 */}
            <motion.div 
              className="glass-panel rounded-2xl p-6 overflow-hidden relative cursor-pointer transition-all duration-300 hover:transform hover:-translate-y-2"
              whileHover={{ scale: 1.02 }}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.3 }}
            >
              <div className="relative z-10">
                <div className="text-agent-email mb-3">
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <rect x="2" y="4" width="20" height="16" rx="2"/>
                    <path d="m22 7-10 5L2 7"/>
                  </svg>
                </div>
                <h3 className="text-h2 text-text-primary mb-2">Email Automation</h3>
                <p className="text-body text-text-secondary text-sm">
                  Personalized campaigns with smart segmentation.
                </p>
              </div>
            </motion.div>

            {/* Social Media AI - 2x1 */}
            <motion.div 
              className="col-span-1 md:col-span-2 glass-panel rounded-2xl p-6 overflow-hidden relative cursor-pointer transition-all duration-300 hover:transform hover:-translate-y-2"
              whileHover={{ scale: 1.02 }}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.4 }}
            >
              <div className="relative z-10">
                <div className="text-agent-social mb-3">
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8"/>
                    <polyline points="16 6 12 2 8 6"/>
                    <line x1="12" y1="2" x2="12" y2="15"/>
                  </svg>
                </div>
                <h3 className="text-h2 text-text-primary mb-2">Social Media AI</h3>
                <p className="text-body text-text-secondary text-sm">
                  Automated content creation and multi-platform scheduling with engagement optimization.
                </p>
              </div>
            </motion.div>

            {/* Risk Detection - 1x1 */}
            <motion.div 
              className="glass-panel rounded-2xl p-6 overflow-hidden relative cursor-pointer transition-all duration-300 hover:transform hover:-translate-y-2"
              whileHover={{ scale: 1.02 }}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.5 }}
            >
              <div className="relative z-10">
                <div className="text-agent-risk mb-3">
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/>
                    <line x1="12" y1="9" x2="12" y2="13"/>
                    <line x1="12" y1="17" x2="12.01" y2="17"/>
                  </svg>
                </div>
                <h3 className="text-h2 text-text-primary mb-2">Risk Detection</h3>
                <p className="text-body text-text-secondary text-sm">
                  Proactive identification and mitigation strategies.
                </p>
              </div>
            </motion.div>

            {/* Human Override - 1x1 */}
            <motion.div 
              className="glass-panel rounded-2xl p-6 overflow-hidden relative cursor-pointer transition-all duration-300 hover:transform hover:-translate-y-2"
              whileHover={{ scale: 1.02 }}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.6 }}
            >
              <div className="relative z-10">
                <div className="text-agent-volunteer mb-3">
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
                    <circle cx="9" cy="7" r="4"/>
                    <path d="m23 21-3.5-3.5a2.5 2.5 0 0 0-3.5 0L12 22"/>
                  </svg>
                </div>
                <h3 className="text-h2 text-text-primary mb-2">Human Override</h3>
                <p className="text-body text-text-secondary text-sm">
                  Approval gates ensure critical decisions remain human-controlled.
                </p>
              </div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 px-6 bg-bg-surface">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="text-h1 text-text-primary mb-4">Ready to Command Your Swarm?</h2>
          <p className="text-body text-text-secondary mb-8 max-w-2xl mx-auto">
            Join the revolution in event management. Deploy your neural cartography system today.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <motion.a
              href="/dashboard"
              className="btn-primary"
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              Launch Swarm Control
            </motion.a>
            <motion.a
              href="/docs"
              className="font-display text-sm font-semibold tracking-wider uppercase px-8 py-4 border border-border-dim text-text-primary rounded-lg hover:border-agent-scheduler transition-all"
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
            >
              View Documentation
            </motion.a>
          </div>
        </div>
      </section>
    </main>
  );
}
