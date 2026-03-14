/**
 * Enhanced Swarm Graph Component - Neural Cartography Design
 * Advanced visualization with animated nodes, bio-electrical effects, and real-time data flow
 */

'use client';

import { useEffect, useRef, useState, useCallback } from 'react';
import { motion } from 'framer-motion';
import NeuralSwarmGraph from './NeuralSwarmGraph';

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

export default function SwarmGraph({ 
  agents, 
  selectedAgentId, 
  onAgentSelect, 
  swarmStatus = 'idle' 
}: SwarmGraphProps) {
  return (
    <div className="relative w-full h-full">
      <NeuralSwarmGraph
        agents={agents}
        selectedAgentId={selectedAgentId}
        onAgentSelect={onAgentSelect}
        swarmStatus={swarmStatus}
      />
      
      {/* Graph toolbar */}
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
