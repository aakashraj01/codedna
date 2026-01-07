/**
 * Hook for live performance metrics from Prometheus
 * Updates every 5 seconds via WebSocket
 */

import { useState, useEffect } from 'react';

export interface LiveMetrics {
  latency_p95: number;
  latency_p50: number;
  throughput: number;
  error_rate: number;
  cpu_usage: number;
  memory_usage: number;
  daily_cost: number;
}

export function useLiveMetrics(projectId: string | undefined) {
  const [metrics, setMetrics] = useState<LiveMetrics>({
    latency_p95: 0,
    latency_p50: 0,
    throughput: 0,
    error_rate: 0,
    cpu_usage: 0,
    memory_usage: 0,
    daily_cost: 0
  });
  
  const [connected, setConnected] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!projectId) return;

    // WebSocket connection (no /api/v1 prefix for WebSocket routes)
    const wsUrl = `ws://localhost:8000/ws/live-metrics/${projectId}`;
    let ws: WebSocket | null = null;
    let reconnectTimeout: NodeJS.Timeout;

    const connect = () => {
      try {
        ws = new WebSocket(wsUrl);
        
        ws.onopen = () => {
          console.log('📊 Live metrics WebSocket connected');
          setConnected(true);
          setError(null);
        };
        
        ws.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data);
            
            if (data.type === 'live_metrics') {
              setMetrics(data.metrics);
              console.log('📈 Metrics updated:', data.metrics);
            } else if (data.error) {
              setError(data.error);
            }
          } catch (err) {
            console.error('Failed to parse WebSocket message:', err);
          }
        };
        
        ws.onerror = (error) => {
          console.error('❌ WebSocket error:', error);
          setConnected(false);
          setError('Connection error');
        };
        
        ws.onclose = () => {
          console.log('🔌 WebSocket disconnected, reconnecting in 5s...');
          setConnected(false);
          
          // Auto-reconnect after 5 seconds
          reconnectTimeout = setTimeout(() => {
            connect();
          }, 5000);
        };
      } catch (err) {
        console.error('Failed to create WebSocket:', err);
        setError('Failed to connect');
      }
    };

    connect();

    // Cleanup
    return () => {
      if (reconnectTimeout) clearTimeout(reconnectTimeout);
      if (ws) {
        ws.close();
      }
    };
  }, [projectId]);

  return { metrics, connected, error };
}

