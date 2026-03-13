'use client';

import { useState, useEffect } from 'react';
import { SwarmSocketManager } from '../lib/swarmSocket';

export function useSwarmSocket(url: string) {
  const [socket, setSocket] = useState<SwarmSocketManager | null>(null);
  const [connectionStatus, setConnectionStatus] = useState<'connecting' | 'connected' | 'disconnected' | 'error'>('disconnected');

  useEffect(() => {
    const socketManager = new SwarmSocketManager(url);
    setSocket(socketManager);

    const connect = async () => {
      setConnectionStatus('connecting');
      try {
        await socketManager.connect();
        setConnectionStatus('connected');
      } catch (error) {
        console.error('Failed to connect to swarm socket:', error);
        setConnectionStatus('error');
      }
    };

    connect();

    return () => {
      socketManager.disconnect();
    };
  }, [url]);

  return { socket, connectionStatus };
}
