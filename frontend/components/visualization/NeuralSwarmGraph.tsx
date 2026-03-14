/**
 * Neural Swarm Graph Component - Simplified Implementation
 * Advanced visualization with animated nodes and real-time interactions
 */

'use client';

import { useEffect, useRef, useState } from 'react';
import { motion } from 'framer-motion';

interface Agent {
  id: string;
  name: string;
  status: 'idle' | 'running' | 'completed' | 'error' | 'waiting' | 'thinking' | 'awaiting_approval' | 'active';
  color?: string;
  taskCount?: number;
  progress?: number;
  lastAction?: string;
  capabilities?: string[];
}

interface NeuralSwarmGraphProps {
  agents: Agent[];
  selectedAgentId?: string;
  onAgentSelect?: (agentId: string) => void;
  swarmStatus?: 'idle' | 'active' | 'paused' | 'error' | 'running' | 'waiting' | 'thinking' | 'awaiting_approval';
}

export default function NeuralSwarmGraph({ 
  agents, 
  selectedAgentId, 
  onAgentSelect, 
  swarmStatus = 'idle' 
}: NeuralSwarmGraphProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const animationFrameIdRef = useRef<number | null>(null);
  const timeRef = useRef(0);
  const [dimensions, setDimensions] = useState({ width: 800, height: 600 });

  // Agent colors from SWARM-V4-NEURAL design
  const agentColors: Record<string, string> = {
    'scheduler_agent': '#00E5FF',
    'email_agent': '#A855F7',
    'social_agent': '#3B82F6',
    'volunteer_agent': '#10B981',
    'risk_agent': '#F59E0B',
    'analytics_agent': '#F472B6'
  };

  useEffect(() => {
    const updateDimensions = () => {
      const container = canvasRef.current?.parentElement;
      if (container) {
        setDimensions({
          width: container.clientWidth,
          height: container.clientHeight
        });
      }
    };

    updateDimensions();
    window.addEventListener('resize', updateDimensions);
    return () => window.removeEventListener('resize', updateDimensions);
  }, []);

  // Simple animation loop
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const animate = () => {
      animationFrameIdRef.current = requestAnimationFrame(animate);
      timeRef.current += 0.016; // ~60fps

      // Clear canvas
      ctx.fillStyle = '#0A0E17';
      ctx.fillRect(0, 0, dimensions.width, dimensions.height);

      const centerX = dimensions.width / 2;
      const centerY = dimensions.height / 2;
      const radius = Math.min(dimensions.width, dimensions.height) * 0.25;

      // Draw links
      agents.forEach((agent, i) => {
        agents.forEach((other, j) => {
          if (j > i) {
            const sourceAgent = agents[i];
            const targetAgent = agents[j];
            
            const sourceX = centerX + Math.cos((i / agents.length) * Math.PI * 2) * radius;
            const sourceY = centerY + Math.sin((i / agents.length) * Math.PI * 2) * radius;
            const targetX = centerX + Math.cos((j / agents.length) * Math.PI * 2) * radius;
            const targetY = centerY + Math.sin((j / agents.length) * Math.PI * 2) * radius;

            ctx.beginPath();
            ctx.moveTo(sourceX, sourceY);
            ctx.lineTo(targetX, targetY);

            // Animated link based on swarm status
            if (swarmStatus === 'active') {
              ctx.strokeStyle = agentColors[sourceAgent.id] || '#00E5FF';
              ctx.lineWidth = 2;
              ctx.setLineDash([5, 5]);
              ctx.lineDashOffset = (timeRef.current * 10) % 10;
            } else {
              ctx.strokeStyle = '#1C2537';
              ctx.lineWidth = 0.5;
              ctx.setLineDash([]);
            }

            ctx.stroke();
          }
        });
      });

      // Draw nodes with animations
      agents.forEach((agent, index) => {
        const angle = (index / agents.length) * Math.PI * 2;
        const x = centerX + Math.cos(angle) * radius;
        const y = centerY + Math.sin(angle) * radius;

        const isSelected = selectedAgentId === agent.id;
        const isActive = agent.status === 'running' || agent.status === 'active';
        const hasError = agent.status === 'error';
        const isWaiting = agent.status === 'waiting' || agent.status === 'awaiting_approval';

        // Node animations
        const pulseScale = 1 + Math.sin(timeRef.current * 2) * 0.1;
        const glowSize = 15 + Math.sin(timeRef.current * 3) * 5;

        // Node glow effect
        if (isActive || isSelected) {
          const gradient = ctx.createRadialGradient(x, y, 0, x, y, glowSize);
          gradient.addColorStop(0, `${agentColors[agent.id] || '#00E5FF'}88`);
          gradient.addColorStop(1, `${agentColors[agent.id] || '#00E5FF'}00`);
          ctx.fillStyle = gradient;
          ctx.fillRect(x - glowSize, y - glowSize, glowSize * 2, glowSize * 2);
        }

        // Node body
        ctx.beginPath();
        if (hasError) {
          // Flash effect for errors
          if (Math.sin(timeRef.current * 4) > 0) {
            ctx.strokeStyle = '#FF4D4D';
            ctx.lineWidth = 3;
          } else {
            ctx.strokeStyle = '#1C2537';
            ctx.lineWidth = 2;
          }
        } else if (isWaiting) {
          ctx.strokeStyle = '#F59E0B';
          ctx.lineWidth = 2;
        } else if (isActive) {
          ctx.strokeStyle = agentColors[agent.id] || '#00E5FF';
          ctx.lineWidth = isSelected ? 3 : 2;
        } else {
          ctx.strokeStyle = '#374151';
          ctx.lineWidth = 1;
        }

        // Hexagonal shape with pulse
        const size = (isSelected ? 28 : 24) * pulseScale;
        const height = size * Math.sqrt(3);
        const width = height * 2;

        ctx.save();
        ctx.translate(x, y);
        ctx.rotate(Math.PI / 6);
        
        ctx.beginPath();
        ctx.moveTo(0, -height / 2);
        ctx.lineTo(width / 2, -height / 2);
        ctx.lineTo(width / 2, height / 2);
        ctx.lineTo(-width / 2, height / 2);
        ctx.lineTo(-width / 2, -height / 2);
        ctx.closePath();

        ctx.fill();
        ctx.stroke();
        ctx.restore();

        // Agent label
        ctx.fillStyle = '#F0F4FF';
        ctx.font = '12px Syne';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(agent.name, x, y + height + 10);
      });
    };

    animate();

    return () => {
      if (animationFrameIdRef.current) {
        cancelAnimationFrame(animationFrameIdRef.current);
      }
    };
  }, [dimensions, selectedAgentId, swarmStatus, agents]);

  return (
    <div className="relative w-full h-full">
      <canvas
        ref={canvasRef}
        width={dimensions.width}
        height={dimensions.height}
        className="w-full h-full cursor-crosshair"
        style={{
          background: 'radial-gradient(circle at center, rgba(0, 229, 255, 0.02) 0%, transparent 50%)'
        }}
      />
      
      {/* Graph controls */}
      <div className="absolute top-4 right-4 flex gap-2 z-10">
        <button className="control-button ghost">
          ⊞ FIT VIEW
        </button>
        <button className="control-button ghost">
          ⊡ RESET
        </button>
      </div>
    </div>
  );
}
