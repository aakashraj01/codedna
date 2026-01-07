/**
 * WebSocket Hook for Real-time Updates
 */

import { useEffect, useRef, useState } from 'react';
import { io, Socket } from 'socket.io-client';

const WS_URL = process.env.NEXT_PUBLIC_WS_URL || 'http://localhost:8000';

interface UseWebSocketOptions {
  onMessage?: (data: any) => void;
  onConnect?: () => void;
  onDisconnect?: () => void;
  onError?: (error: Error) => void;
}

export function useWebSocket(
  optimizationId?: string,
  options: UseWebSocketOptions = {}
) {
  const [isConnected, setIsConnected] = useState(false);
  const [lastMessage, setLastMessage] = useState<any>(null);
  const socketRef = useRef<Socket | null>(null);

  useEffect(() => {
    if (!optimizationId) return;

    // Create socket connection
    const socket = io(WS_URL, {
      transports: ['websocket', 'polling'],
      reconnection: true,
      reconnectionAttempts: 5,
      reconnectionDelay: 1000,
    });

    socketRef.current = socket;

    // Connection events
    socket.on('connect', () => {
      console.log('WebSocket connected');
      setIsConnected(true);
      
      // Join room for this optimization
      socket.emit('join_optimization', { optimization_id: optimizationId });
      
      options.onConnect?.();
    });

    socket.on('disconnect', () => {
      console.log('WebSocket disconnected');
      setIsConnected(false);
      options.onDisconnect?.();
    });

    socket.on('error', (error: Error) => {
      console.error('WebSocket error:', error);
      options.onError?.(error);
    });

    // Optimization updates
    socket.on('optimization_update', (data: any) => {
      console.log('Optimization update:', data);
      setLastMessage(data);
      options.onMessage?.(data);
    });

    // Generation complete
    socket.on('generation_complete', (data: any) => {
      console.log('Generation complete:', data);
      setLastMessage(data);
      options.onMessage?.(data);
    });

    // Optimization complete
    socket.on('optimization_complete', (data: any) => {
      console.log('Optimization complete:', data);
      setLastMessage(data);
      options.onMessage?.(data);
    });

    // Cleanup
    return () => {
      if (socket) {
        socket.emit('leave_optimization', { optimization_id: optimizationId });
        socket.disconnect();
      }
    };
  }, [optimizationId]);

  const sendMessage = (event: string, data: any) => {
    if (socketRef.current?.connected) {
      socketRef.current.emit(event, data);
    }
  };

  return {
    isConnected,
    lastMessage,
    sendMessage,
  };
}

