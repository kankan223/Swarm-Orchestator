/**
 * Enhanced Swarm Graph Component - Neural Cartography Design
 * Advanced visualization with animated nodes, bio-electrical effects, and real-time data flow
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

interface SwarmGraphProps {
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

export default function SwarmGraph({ agents, selectedAgentId, onAgentSelect, swarmStatus = 'idle' }: SwarmGraphProps) {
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

  // Initialize graph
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
    // Create nodes in a force-directed layout
    const centerX = dimensions.width / 2;
    const centerY = dimensions.height / 2;
    const radius = Math.min(dimensions.width, dimensions.height) * 0.25;

    const nodes: GraphNode[] = agents.map((agent, index) => {
      const angle = (index / agents.length) * Math.PI * 2;
      const spiralOffset = index * 0.5;
      const spiralRadius = radius * (1 + spiralOffset * 0.1);
      
      return {
        id: agent.id,
        x: centerX + Math.cos(angle + spiralOffset) * spiralRadius,
        y: centerY + Math.sin(angle + spiralOffset) * spiralRadius,
        vx: (Math.random() - 0.5) * 0.5,
        vy: (Math.random() - 0.5) * 0.5,
        agent,
        pulsePhase: Math.random() * Math.PI * 2,
        connections: []
      };
    });

    // Create dynamic links based on agent relationships
    const links: GraphLink[] = [
      // Core communication flows
      { source: 'scheduler_agent', target: 'email_agent', strength: 0.9, active: false, lastActivity: 0 },
      { source: 'scheduler_agent', target: 'social_agent', strength: 0.8, active: false, lastActivity: 0 },
      { source: 'scheduler_agent', target: 'volunteer_agent', strength: 0.7, active: false, lastActivity: 0 },
      { source: 'scheduler_agent', target: 'risk_agent', strength: 0.8, active: false, lastActivity: 0 },
      
      // Analytics connections
      { source: 'email_agent', target: 'analytics_agent', strength: 0.6, active: false, lastActivity: 0 },
      { source: 'social_agent', target: 'analytics_agent', strength: 0.6, active: false, lastActivity: 0 },
      { source: 'risk_agent', target: 'analytics_agent', strength: 0.7, active: false, lastActivity: 0 },
      { source: 'volunteer_agent', target: 'analytics_agent', strength: 0.5, active: false, lastActivity: 0 },
      
      // Cross-functional connections
      { source: 'email_agent', target: 'social_agent', strength: 0.5, active: false, lastActivity: 0 },
      { source: 'risk_agent', target: 'volunteer_agent', strength: 0.6, active: false, lastActivity: 0 }
    ].filter(link => 
      agents.some(a => a.id === link.source) && agents.some(a => a.id === link.target)
    );

    // Set up node connections
    links.forEach(link => {
      const sourceNode = nodes.find(n => n.id === link.source);
      const targetNode = nodes.find(n => n.id === link.target);
      if (sourceNode && targetNode) {
        sourceNode.connections.push(link.target);
        targetNode.connections.push(link.source);
      }
    });

    nodesRef.current = nodes;
    linksRef.current = links;
  }, [agents, dimensions]);

  // Handle mouse movement for interactive effects
  const handleMouseMove = useCallback((event: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const rect = canvas.getBoundingClientRect();
    setMousePos({
      x: event.clientX - rect.left,
      y: event.clientY - rect.top
    });
  }, []);

  // Animation loop
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let time = 0;
    let lastDataParticleTime = 0;

    const animate = () => {
      ctx.clearRect(0, 0, dimensions.width, dimensions.height);

      // Update physics
      const nodes = nodesRef.current;
      const centerX = dimensions.width / 2;
      const centerY = dimensions.height / 2;

      nodes.forEach((node, i) => {
        // Update pulse phase
        node.pulsePhase += 0.05;

        // Spring force to center (weaker for more organic movement)
        const dx = centerX - node.x;
        const dy = centerY - node.y;
        node.vx += dx * 0.00005;
        node.vy += dy * 0.00005;

        // Mouse interaction force
        const mouseDx = mousePos.x - node.x;
        const mouseDy = mousePos.y - node.y;
        const mouseDistance = Math.sqrt(mouseDx * mouseDx + mouseDy * mouseDy);
        
        if (mouseDistance < 150 && mouseDistance > 0) {
          const force = (150 - mouseDistance) / 150 * 0.02;
          node.vx += (mouseDx / mouseDistance) * force;
          node.vy += (mouseDy / mouseDistance) * force;
        }

        // Enhanced repulsion between nodes
        nodes.forEach((other, j) => {
          if (i !== j) {
            const dx = node.x - other.x;
            const dy = node.y - other.y;
            const distance = Math.sqrt(dx * dx + dy * dy);
            const minDistance = 80;
            
            if (distance < minDistance && distance > 0) {
              const force = (minDistance - distance) / distance * 0.5;
              node.vx += (dx / distance) * force;
              node.vy += (dy / distance) * force;
            }
          }
        });

        // Apply damping
        node.vx *= 0.98;
        node.vy *= 0.98;

        // Update position
        node.x += node.vx;
        node.y += node.vy;

        // Keep within bounds with soft boundaries
        const margin = 50;
        if (node.x < margin) node.vx += 0.5;
        if (node.x > dimensions.width - margin) node.vx -= 0.5;
        if (node.y < margin) node.vy += 0.5;
        if (node.y > dimensions.height - margin) node.vy -= 0.5;
      });

      // Draw links with bio-electrical effects
      linksRef.current.forEach(link => {
        const source = nodes.find(n => n.id === link.source);
        const target = nodes.find(n => n.id === link.target);
        if (!source || !target) return;

        // Random edge firing (neural communication)
        if (Math.random() < 0.005 && swarmStatus === 'active') {
          link.active = true;
          link.lastActivity = time;
          setTimeout(() => { link.active = false; }, 1000);
        }

        const dx = target.x - source.x;
        const dy = target.y - source.y;
        const distance = Math.sqrt(dx * dx + dy * dy);

        // Draw connection line
        const baseOpacity = link.strength * 0.3;
        const isActive = link.active || (time - link.lastActivity < 1000);
        
        ctx.strokeStyle = isActive 
          ? `${agentColors[link.source]}CC` 
          : `${agentColors[link.source]}${Math.floor(baseOpacity * 255).toString(16).padStart(2, '0')}`;
        ctx.lineWidth = isActive ? 2 : 1;
        
        if (isActive) {
          // Animated edge firing
          const progress = ((time - link.lastActivity) % 1000) / 1000;
          const sparkX = source.x + dx * progress;
          const sparkY = source.y + dy * progress;
          
          ctx.beginPath();
          ctx.moveTo(source.x, source.y);
          ctx.lineTo(target.x, target.y);
          ctx.stroke();
          
          // Spark effect
          ctx.fillStyle = agentColors[link.source];
          ctx.beginPath();
          ctx.arc(sparkX, sparkY, 4, 0, Math.PI * 2);
          ctx.fill();
        } else {
          ctx.beginPath();
          ctx.moveTo(source.x, source.y);
          ctx.lineTo(target.x, target.y);
          ctx.stroke();
        }
      });

      // Update and draw data particles
      particlesRef.current = particlesRef.current.filter(particle => {
        particle.progress += 0.02;
        
        if (particle.progress >= 1) {
          return false;
        }

        const currentX = particle.x + (particle.targetX - particle.x) * particle.progress;
        const currentY = particle.y + (particle.targetY - particle.y) * particle.progress;

        // Draw particle with glow
        const gradient = ctx.createRadialGradient(currentX, currentY, 0, currentX, currentY, particle.size * 2);
        gradient.addColorStop(0, particle.color);
        gradient.addColorStop(1, `${particle.color}00`);
        
        ctx.fillStyle = gradient;
        ctx.beginPath();
        ctx.arc(currentX, currentY, particle.size * 2, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = particle.color;
        ctx.beginPath();
        ctx.arc(currentX, currentY, particle.size, 0, Math.PI * 2);
        ctx.fill();

        return true;
      });

      // Update and draw ripples
      ripplesRef.current = ripplesRef.current.filter(ripple => {
        ripple.radius += 2;
        ripple.opacity -= 0.02;
        
        if (ripple.opacity <= 0) {
          return false;
        }

        ctx.strokeStyle = `${ripple.color}${Math.floor(ripple.opacity * 255).toString(16).padStart(2, '0')}`;
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.arc(ripple.x, ripple.y, ripple.radius, 0, Math.PI * 2);
        ctx.stroke();

        return true;
      });

      // Draw nodes with enhanced bio-electrical effects
      nodes.forEach(node => {
        const isSelected = node.id === selectedAgentId;
        const isActive = node.agent.status === 'running' || node.agent.status === 'thinking';
        const isWaiting = node.agent.status === 'waiting' || node.agent.status === 'awaiting_approval';
        const isError = node.agent.status === 'error';
        const isCompleted = node.agent.status === 'completed';

        // Node glow effect with pulsing
        if (isActive || isWaiting) {
          const pulseScale = 1 + Math.sin(node.pulsePhase) * 0.2;
          const glowSize = (isSelected ? 35 : 30) * pulseScale;
          const gradient = ctx.createRadialGradient(node.x, node.y, 0, node.x, node.y, glowSize);
          
          const glowColor = isWaiting ? '#F59E0B' : (agentColors[node.id] || '#00E5FF');
          gradient.addColorStop(0, `${glowColor}40`);
          gradient.addColorStop(0.5, `${glowColor}20`);
          gradient.addColorStop(1, `${glowColor}00`);
          
          ctx.fillStyle = gradient;
          ctx.beginPath();
          ctx.arc(node.x, node.y, glowSize, 0, Math.PI * 2);
          ctx.fill();
        }

        // Draw progress ring if available
        if (node.agent.progress !== undefined && node.agent.progress > 0) {
          const progressRadius = isSelected ? 30 : 25;
          const progressAngle = (node.agent.progress / 100) * Math.PI * 2;
          
          ctx.strokeStyle = agentColors[node.id] || '#00E5FF';
          ctx.lineWidth = 3;
          ctx.beginPath();
          ctx.arc(node.x, node.y, progressRadius + 5, -Math.PI / 2, -Math.PI / 2 + progressAngle);
          ctx.stroke();
        }

        // Node body (hexagon)
        ctx.save();
        ctx.translate(node.x, node.y);
        
        // Determine color
        let nodeColor = '#374151'; // idle - gray
        if (isActive) nodeColor = agentColors[node.id] || '#00E5FF';
        else if (isWaiting) nodeColor = '#F59E0B'; // amber
        else if (isError) nodeColor = '#FF4D4D'; // red
        else if (isCompleted) nodeColor = '#00FFA3'; // green

        // Draw hexagon with enhanced styling
        const size = isSelected ? 25 : 20;
        const scale = isActive ? 1 + Math.sin(node.pulsePhase) * 0.1 : 1;
        
        ctx.fillStyle = nodeColor;
        ctx.strokeStyle = isSelected ? '#FFFFFF' : nodeColor;
        ctx.lineWidth = isSelected ? 3 : 2;
        
        ctx.beginPath();
        for (let i = 0; i < 6; i++) {
          const angle = (Math.PI / 3) * i;
          const x = Math.cos(angle) * size * scale;
          const y = Math.sin(angle) * size * scale;
          if (i === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        ctx.closePath();
        ctx.fill();
        ctx.stroke();

        // Inner detail for active nodes
        if (isActive) {
          ctx.fillStyle = 'rgba(255, 255, 255, 0.3)';
          ctx.beginPath();
          for (let i = 0; i < 6; i++) {
            const angle = (Math.PI / 3) * i;
            const x = Math.cos(angle) * size * scale * 0.6;
            const y = Math.sin(angle) * size * scale * 0.6;
            if (i === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
          }
          ctx.closePath();
          ctx.fill();
        }

        // Draw label
        ctx.fillStyle = '#F0F4FF';
        ctx.font = isSelected ? 'bold 11px monospace' : '10px monospace';
        ctx.textAlign = 'center';
        ctx.fillText(node.agent.name, 0, size + 15);

        // Draw status and metrics
        if (node.agent.taskCount && node.agent.taskCount > 0) {
          ctx.fillStyle = agentColors[node.id] || '#00E5FF';
          ctx.font = '9px monospace';
          ctx.fillText(`${node.agent.taskCount} tasks`, 0, size + 28);
        }

        if (node.agent.progress !== undefined) {
          ctx.fillStyle = '#8B9AB8';
          ctx.font = '8px monospace';
          ctx.fillText(`${Math.round(node.agent.progress)}%`, 0, -(size + 5));
        }

        ctx.restore();
      });

      // Spawn data particles for active agents
      if (swarmStatus === 'active' && time - lastDataParticleTime > 500) {
        const activeNodes = nodes.filter(n => n.agent.status === 'running');
        if (activeNodes.length > 1) {
          const source = activeNodes[Math.floor(Math.random() * activeNodes.length)];
          const possibleTargets = source.connections
            .map(connId => nodes.find(n => n.id === connId))
            .filter(n => n && n.agent.status === 'running');
          
          if (possibleTargets.length > 0) {
            const target = possibleTargets[Math.floor(Math.random() * possibleTargets.length)];
            
            particlesRef.current.push({
              x: source.x,
              y: source.y,
              targetX: target.x,
              targetY: target.y,
              progress: 0,
              color: agentColors[source.id] || '#00E5FF',
              size: 3,
              type: 'data'
            });
            
            lastDataParticleTime = time;
          }
        }
      }

      // Create ripple effects for state changes
      if (Math.random() < 0.002) {
        const randomNode = nodes[Math.floor(Math.random() * nodes.length)];
        if (randomNode.agent.status === 'running' || randomNode.agent.status === 'completed') {
          ripplesRef.current.push({
            x: randomNode.x,
            y: randomNode.y,
            radius: 10,
            opacity: 0.6,
            color: agentColors[randomNode.id] || '#00E5FF'
          });
        }
      }

      time++;
      animationRef.current = requestAnimationFrame(animate);
    };

    animate();

    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [dimensions, selectedAgentId, mousePos, swarmStatus]);

  // Handle canvas clicks
  const handleCanvasClick = (event: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const rect = canvas.getBoundingClientRect();
    const x = event.clientX - rect.left;
    const y = event.clientY - rect.top;

    // Find clicked node
    const clickedNode = nodesRef.current.find(node => {
      const dx = node.x - x;
      const dy = node.y - y;
      return Math.sqrt(dx * dx + dy * dy) < 25;
    });

    if (clickedNode) {
      // Create ripple effect
      ripplesRef.current.push({
        x: clickedNode.x,
        y: clickedNode.y,
        radius: 10,
        opacity: 0.8,
        color: agentColors[clickedNode.id] || '#00E5FF'
      });
      
      onAgentSelect?.(clickedNode.id);
    }
  };

  return (
    <div className="relative w-full h-full">
      <canvas
        ref={canvasRef}
        width={dimensions.width}
        height={dimensions.height}
        onClick={handleCanvasClick}
        onMouseMove={handleMouseMove}
        className="cursor-pointer"
      />
      
      {/* Enhanced Legend */}
      <div className="absolute top-4 left-4 glass-panel rounded-lg p-4 text-xs">
        <div className="font-display text-sm text-text-primary mb-3">SWARM STATUS</div>
        <div className="space-y-2">
          <div className="flex items-center space-x-2">
            <div className="w-3 h-3 rounded-full animate-pulse-slow" style={{ backgroundColor: '#00E5FF' }} />
            <span className="text-text-secondary">Active</span>
          </div>
          <div className="flex items-center space-x-2">
            <div className="w-3 h-3 rounded-full" style={{ backgroundColor: '#F59E0B' }} />
            <span className="text-text-secondary">Waiting</span>
          </div>
          <div className="flex items-center space-x-2">
            <div className="w-3 h-3 rounded-full" style={{ backgroundColor: '#00FFA3' }} />
            <span className="text-text-secondary">Completed</span>
          </div>
          <div className="flex items-center space-x-2">
            <div className="w-3 h-3 rounded-full" style={{ backgroundColor: '#FF4D4D' }} />
            <span className="text-text-secondary">Error</span>
          </div>
          <div className="flex items-center space-x-2">
            <div className="w-3 h-3 rounded-full" style={{ backgroundColor: '#374151' }} />
            <span className="text-text-secondary">Idle</span>
          </div>
        </div>
        
        <div className="mt-4 pt-3 border-t border-border-subtle">
          <div className="text-text-muted mb-2">DATA FLOW</div>
          <div className="flex items-center space-x-2">
            <div className="w-2 h-2 rounded-full bg-agent-scheduler" />
            <span className="text-text-secondary">Neural packets</span>
          </div>
        </div>
      </div>

      {/* Swarm Status Indicator */}
      <div className="absolute top-4 right-4 glass-panel rounded-lg px-3 py-2">
        <div className="flex items-center space-x-2">
          <div className={`w-2 h-2 rounded-full ${
            swarmStatus === 'active' ? 'bg-status-success animate-pulse-slow' :
            swarmStatus === 'paused' ? 'bg-status-warning' :
            swarmStatus === 'error' ? 'bg-status-error' :
            'bg-status-idle'
          }`} />
          <span className="text-xs font-mono text-text-secondary uppercase">
            {swarmStatus}
          </span>
        </div>
      </div>

      {/* Instructions */}
      <div className="absolute bottom-4 left-4 glass-panel rounded-lg p-3 text-xs text-text-secondary max-w-xs">
        <div className="font-display text-sm text-text-primary mb-1">NEURAL INTERFACE</div>
        <div>Click nodes to select • Move mouse to interact • Watch bio-electrical data flow</div>
      </div>

      {/* Agent Counter */}
      <div className="absolute bottom-4 right-4 glass-panel rounded-lg px-3 py-2">
        <div className="text-xs font-mono text-agent-scheduler">
          {agents.length} AGENTS
        </div>
        <div className="text-xs text-text-muted">
          {agents.filter(a => a.status === 'running').length} ACTIVE
        </div>
      </div>
    </div>
  );
}
