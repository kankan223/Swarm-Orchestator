'use client';

import React, { useEffect, useRef, useState } from 'react';

interface Node {
  x: number;
  y: number;
  vx: number;
  vy: number;
  color: string;
  size: number;
  type: 'agent' | 'task';
  pulsePhase: number;
  connections: number[];
}

interface Edge {
  source: number;
  target: number;
  strength: number;
  active: boolean;
}

export default function NeuralMesh() {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const animationRef = useRef<number>();
  const nodesRef = useRef<Node[]>([]);
  const edgesRef = useRef<Edge[]>([]);
  const mouseRef = useRef({ x: 0, y: 0 });
  const [isInitialized, setIsInitialized] = useState(false);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const width = window.innerWidth;
    const height = window.innerHeight;
    
    canvas.width = width;
    canvas.height = height;

    // Neural cartography color scheme - cyan/blue spectrum only
    const neuralColors = [
      '#00E5FF', // Primary cyan - scheduler
      '#3B82F6', // Blue - social
      '#7DD3FC', // Light blue accent
      '#0EA5E9', // Sky blue
      '#06B6D4', // Medium cyan
      '#0284C7'  // Deep blue
    ];

    // Initialize nodes with proper distribution
    const nodeCount = 60;
    const nodes: Node[] = [];
    
    // Create agent nodes (larger, more important)
    for (let i = 0; i < 12; i++) {
      nodes.push({
        x: Math.random() * width,
        y: Math.random() * height,
        vx: (Math.random() - 0.5) * 0.3,
        vy: (Math.random() - 0.5) * 0.3,
        color: neuralColors[i % neuralColors.length],
        size: 20 + Math.random() * 10,
        type: 'agent',
        pulsePhase: Math.random() * Math.PI * 2,
        connections: []
      });
    }

    // Create task nodes (smaller, numerous)
    for (let i = 12; i < nodeCount; i++) {
      nodes.push({
        x: Math.random() * width,
        y: Math.random() * height,
        vx: (Math.random() - 0.5) * 0.5,
        vy: (Math.random() - 0.5) * 0.5,
        color: neuralColors[Math.floor(Math.random() * neuralColors.length)],
        size: 8 + Math.random() * 8,
        type: 'task',
        pulsePhase: Math.random() * Math.PI * 2,
        connections: []
      });
    }

    nodesRef.current = nodes;

    // Initialize edges (connections between nearby nodes)
    const edges: Edge[] = [];
    for (let i = 0; i < nodes.length; i++) {
      for (let j = i + 1; j < nodes.length; j++) {
        const dx = nodes[j].x - nodes[i].x;
        const dy = nodes[j].y - nodes[i].y;
        const distance = Math.sqrt(dx * dx + dy * dy);
        
        if (distance < 150 && Math.random() < 0.3) {
          edges.push({
            source: i,
            target: j,
            strength: 1 - (distance / 150),
            active: false
          });
          nodes[i].connections.push(j);
          nodes[j].connections.push(i);
        }
      }
    }
    edgesRef.current = edges;

    let time = 0;
    const pulseInterval = 2000; // 2 seconds for full pulse cycle
    let lastPulseTime = 0;

    // Text rendering properties - simplified for perfect centering
  const textLines = ['THE SWARM', 'INTELLIGENCE', 'NETWORK.'];
  const fontSize = Math.min(width / 12, 120); // Single consistent variable
  const lineHeight = fontSize * 1.2;
  
  // Simple centering calculation
  const totalTextHeight = textLines.length * lineHeight;
  const textY = (height - totalTextHeight) / 2 + lineHeight / 2;

  // Animation loop
    const animate = () => {
      time += 16; // ~60fps
      const currentTime = Date.now();

      // Clear canvas with trail effect
      ctx.fillStyle = 'rgba(6, 9, 18, 0.05)';
      ctx.fillRect(0, 0, width, height);

      // Update node positions with physics
      nodes.forEach((node, i) => {
        // Basic movement
        node.x += node.vx;
        node.y += node.vy;
        
        // Bounce off edges
        if (node.x < node.size || node.x > width - node.size) {
          node.vx *= -0.9;
          node.x = Math.max(node.size, Math.min(width - node.size, node.x));
        }
        if (node.y < node.size || node.y > height - node.size) {
          node.vy *= -0.9;
          node.y = Math.max(node.size, Math.min(height - node.size, node.y));
        }
        
        // Apply damping
        node.vx *= 0.995;
        node.vy *= 0.995;
        
        // Mouse proximity warping
        const dx = mouseRef.current.x - node.x;
        const dy = mouseRef.current.y - node.y;
        const distance = Math.sqrt(dx * dx + dy * dy);
        
        if (distance < 200 && distance > 0) {
          const force = (200 - distance) / 200 * 0.02;
          node.vx += (dx / distance) * force;
          node.vy += (dy / distance) * force;
        }

        // Inter-node repulsion (prevent overlap)
        nodes.forEach((other, j) => {
          if (i !== j) {
            const dx = other.x - node.x;
            const dy = other.y - node.y;
            const distance = Math.sqrt(dx * dx + dy * dy);
            const minDistance = node.size + other.size + 10;
            
            if (distance < minDistance && distance > 0) {
              const force = (minDistance - distance) / minDistance * 0.05;
              node.vx -= (dx / distance) * force;
              node.vy -= (dy / distance) * force;
            }
          }
        });

        // Update pulse phase
        node.pulsePhase += 0.05;
      });

      // Draw edges with bio-electrical effects
      edges.forEach(edge => {
        const sourceNode = nodes[edge.source];
        const targetNode = nodes[edge.target];
        
        // Random edge firing (neural communication)
        if (Math.random() < 0.002) {
          edge.active = true;
          setTimeout(() => { edge.active = false; }, 500);
        }

        const dx = targetNode.x - sourceNode.x;
        const dy = targetNode.y - sourceNode.y;
        const distance = Math.sqrt(dx * dx + dy * dy);

        if (distance < 200) {
          ctx.strokeStyle = edge.active 
            ? `${sourceNode.color}CC` 
            : `${sourceNode.color}15`;
          ctx.lineWidth = edge.active ? 2 : 1;
          
          if (edge.active) {
            // Animated edge firing
            const progress = ((currentTime % 500) / 500);
            const sparkX = sourceNode.x + dx * progress;
            const sparkY = sourceNode.y + dy * progress;
            
            ctx.beginPath();
            ctx.moveTo(sourceNode.x, sourceNode.y);
            ctx.lineTo(targetNode.x, targetNode.y);
            ctx.stroke();
            
            // Spark effect
            ctx.fillStyle = sourceNode.color;
            ctx.beginPath();
            ctx.arc(sparkX, sparkY, 3, 0, Math.PI * 2);
            ctx.fill();
          } else {
            ctx.beginPath();
            ctx.moveTo(sourceNode.x, sourceNode.y);
            ctx.lineTo(targetNode.x, targetNode.y);
            ctx.stroke();
          }
        }
      });

      // Draw nodes with bio-electrical effects
      nodes.forEach(node => {
        const pulseScale = 1 + Math.sin(node.pulsePhase) * 0.1;
        const actualSize = node.size * pulseScale;

        // Node glow effect
        const gradient = ctx.createRadialGradient(
          node.x, node.y, 0, 
          node.x, node.y, actualSize * 2
        );
        
        const alpha = node.type === 'agent' ? '30' : '20';
        gradient.addColorStop(0, `${node.color}${alpha}`);
        gradient.addColorStop(1, `${node.color}00`);
        
        ctx.fillStyle = gradient;
        ctx.beginPath();
        
        if (node.type === 'agent') {
          // Draw hexagon for agents
          for (let i = 0; i < 6; i++) {
            const angle = (Math.PI / 3) * i;
            const x = node.x + Math.cos(angle) * actualSize;
            const y = node.y + Math.sin(angle) * actualSize;
            if (i === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
          }
          ctx.closePath();
        } else {
          // Draw circle for tasks
          ctx.arc(node.x, node.y, actualSize * 0.6, 0, 2 * Math.PI);
        }
        
        ctx.fill();

        // Node core
        ctx.fillStyle = node.color;
        ctx.beginPath();
        
        if (node.type === 'agent') {
          for (let i = 0; i < 6; i++) {
            const angle = (Math.PI / 3) * i;
            const x = node.x + Math.cos(angle) * (actualSize * 0.6);
            const y = node.y + Math.sin(angle) * (actualSize * 0.6);
            if (i === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
          }
          ctx.closePath();
        } else {
          ctx.arc(node.x, node.y, actualSize * 0.3, 0, 2 * Math.PI);
        }
        
        ctx.fill();
      });

      // Random task pulse (bio-electrical communication)
      if (Math.random() < 0.01 && nodes.length > 12) {
        const randomNode = nodes[Math.floor(Math.random() * 12)]; // Only agent nodes
        nodes.forEach(node => {
          const dx = node.x - randomNode.x;
          const dy = node.y - randomNode.y;
          const distance = Math.sqrt(dx * dx + dy * dy);
          
          if (distance < 300 && distance > 0) {
            const opacity = Math.max(0, 1 - (distance / 300));
            ctx.strokeStyle = `${randomNode.color}${Math.floor(opacity * 255).toString(16).padStart(2, '0')}`;
            ctx.lineWidth = 2;
            ctx.beginPath();
            ctx.moveTo(randomNode.x, randomNode.y);
            ctx.lineTo(node.x, node.y);
            ctx.stroke();
          }
        });
      }

      // Draw centered text with subtle neural network harmony
      ctx.save();
      
      // Use consistent font size
      ctx.font = `bold ${fontSize}px 'Syne', sans-serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      
      // Delicate halo effect with reduced spread and opacity
      ctx.shadowColor = 'rgba(0, 183, 195, 0.5)';
      ctx.shadowBlur = 4;
      ctx.shadowOffsetX = 0;
      ctx.shadowOffsetY = 0;
      
      // Sharp, neutral white text with clean appearance
      const textOpacity = 0.98 + Math.sin(time * 0.001) * 0.01;
      ctx.fillStyle = `rgba(240, 244, 248, ${textOpacity})`;
      
      // Draw each line with spacing
      textLines.forEach((line, index) => {
        const y = textY + (index * lineHeight);
        ctx.fillText(line, width / 2, y);
      });
      
      ctx.restore();

      animationRef.current = requestAnimationFrame(animate);
    };

    // Mouse move handler
    const handleMouseMove = (e: MouseEvent) => {
      const rect = canvas.getBoundingClientRect();
      mouseRef.current = {
        x: e.clientX - rect.left,
        y: e.clientY - rect.top
      };
    };

    // Resize handler
    const handleResize = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    };

    window.addEventListener('mousemove', handleMouseMove);
    window.addEventListener('resize', handleResize);
    
    setIsInitialized(true);
    animate();
    
    return () => {
      window.removeEventListener('mousemove', handleMouseMove);
      window.removeEventListener('resize', handleResize);
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, []);

  return (
    <canvas
      ref={canvasRef}
      className={`absolute inset-0 z-0 transition-opacity duration-1000 ${
        isInitialized ? 'opacity-100' : 'opacity-0'
      }`}
      style={{ background: 'transparent' }}
    />
  );
}
