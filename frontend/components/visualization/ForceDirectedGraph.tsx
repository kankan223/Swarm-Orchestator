/**
 * Force-Directed Graph Component - Neural Cartography Design
 * Advanced swarm visualization with real-time agent interactions
 */

'use client';

import { useEffect, useRef, useState, useCallback } from 'react';
import { motion } from 'framer-motion';

interface Agent {
  id: string;
  name: string;
  status: 'idle' | 'running' | 'completed' | 'error' | 'waiting' | 'thinking' | 'awaiting_approval';
  color?: string;
  taskCount?: number;
  progress?: number;
  lastAction?: string;
  capabilities?: string[];
}

interface ForceDirectedGraphProps {
  agents: Agent[];
  selectedAgentId?: string;
  onAgentSelect?: (agentId: string) => void;
  swarmStatus?: 'idle' | 'active' | 'paused' | 'error';
}

interface GraphNode {
  id: string;
  x: number;
  y: number;
  vx: number;
  vy: number;
  agent: Agent;
  pulsePhase: number;
  connections: string[];
}

interface GraphLink {
  source: string;
  target: string;
  strength: number;
  active: boolean;
  lastActivity: number;
}

interface DataParticle {
  x: number;
  y: number;
  targetX: number;
  targetY: number;
  progress: number;
  color: string;
  size: number;
  type: 'data' | 'command' | 'response';
}

interface Ripple {
  x: number;
  y: number;
  radius: number;
  opacity: number;
  color: string;
}

export default function ForceDirectedGraph({ 
  agents, 
  selectedAgentId, 
  onAgentSelect, 
  swarmStatus = 'idle' 
}: ForceDirectedGraphProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const animationRef = useRef<number>();
  const [dimensions, setDimensions] = useState({ width: 800, height: 600 });
  const [mousePos, setMousePos] = useState({ x: 0, y: 0 });

  // Graph state
  const nodesRef = useRef<GraphNode[]>([]);
  const linksRef = useRef<GraphLink[]>([]);
  const particlesRef = useRef<DataParticle[]>([]);
  const ripplesRef = useRef<Ripple[]>([]);

  // Agent colors from SWARM-V4-NEURAL design
  const agentColors: Record<string, string> = {
    'scheduler_agent': '#00E5FF',
    'email_agent': '#A855F7',
    'social_agent': '#3B82F6',
    'volunteer_agent': '#10B981',
    'risk_agent': '#F59E0B',
    'analytics_agent': '#F472B6'
  };

  // Initialize graph with force-directed layout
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

  // Initialize nodes and links
  useEffect(() => {
    const centerX = dimensions.width / 2;
    const centerY = dimensions.height / 2;
    const radius = Math.min(dimensions.width, dimensions.height) * 0.3;

    // Create agent nodes in hexagonal pattern
    const nodes: GraphNode[] = agents.map((agent, index) => {
      const angle = (index / agents.length) * Math.PI * 2;
      const x = centerX + Math.cos(angle) * radius;
      const y = centerY + Math.sin(angle) * radius;

      return {
        id: agent.id,
        x,
        y,
        vx: 0,
        vy: 0,
        agent,
        pulsePhase: Math.random() * Math.PI * 2,
        connections: agents.map(a => a.id).filter(id => id !== agent.id)
      };
    });

    // Create links between all agents
    const links: GraphLink[] = [];
    for (let i = 0; i < agents.length; i++) {
      for (let j = i + 1; j < agents.length; j++) {
        links.push({
          source: agents[i].id,
          target: agents[j].id,
          strength: 0.5,
          active: false,
          lastActivity: Date.now()
        });
      }
    }

    nodesRef.current = nodes;
    linksRef.current = links;
  }, [agents, dimensions]);

  // Mouse tracking
  const handleMouseMove = useCallback((e: React.MouseEvent<HTMLCanvasElement>) => {
    const rect = canvasRef.current?.getBoundingClientRect();
    if (rect) {
      setMousePos({
        x: e.clientX - rect.left,
        y: e.clientY - rect.top
      });
    }
  }, []);

  // Handle node clicks
  const handleCanvasClick = useCallback((e: React.MouseEvent<HTMLCanvasElement>) => {
    const rect = canvasRef.current?.getBoundingClientRect();
    if (!rect) return;

    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;

    // Find clicked node
    agents.forEach((agent, index) => {
      const angle = (index / agents.length) * Math.PI * 2;
      const centerX = dimensions.width / 2;
      const centerY = dimensions.height / 2;
      const radius = Math.min(dimensions.width, dimensions.height) * 0.3;
      const nodeX = centerX + Math.cos(angle) * radius;
      const nodeY = centerY + Math.sin(angle) * radius;
      const distance = Math.sqrt((x - nodeX) ** 2 + (y - nodeY) ** 2);

      if (distance < 30) {
        onAgentSelect?.(agent.id);
      }
    });
  }, [agents, dimensions, onAgentSelect]);

  // Add event listeners
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const mouseMoveHandler = (e: MouseEvent) => {
      const rect = canvasRef.current?.getBoundingClientRect();
      if (!rect) return;
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      // Store mouse position for hover effects
    };

    const clickHandler = (e: PointerEvent) => {
      const rect = canvasRef.current?.getBoundingClientRect();
      if (!rect) return;
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;

      // Find clicked node
      agents.forEach((agent, index) => {
        const angle = (index / agents.length) * Math.PI * 2;
        const centerX = dimensions.width / 2;
        const centerY = dimensions.height / 2;
        const radius = Math.min(dimensions.width, dimensions.height) * 0.3;
        const nodeX = centerX + Math.cos(angle) * radius;
        const nodeY = centerY + Math.sin(angle) * radius;
        const distance = Math.sqrt((x - nodeX) ** 2 + (y - nodeY) ** 2);

        if (distance < 30) {
          onAgentSelect?.(agent.id);
        }
      });
    };

    canvas.addEventListener('mousemove', mouseMoveHandler);
    canvas.addEventListener('click', clickHandler);

    return () => {
      canvas.removeEventListener('mousemove', mouseMoveHandler);
      canvas.removeEventListener('click', clickHandler);
    };
  }, []);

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
      
      {/* Graph controls overlay */}
      <div className="absolute top-4 right-4 flex gap-2">
        <button className="control-button ghost">
          Fit View
        </button>
        <button className="control-button ghost">
          Reset
        </button>
      </div>
    </div>
  );
}
