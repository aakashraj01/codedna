/**
 * Live Performance Metrics Panel
 * Shows real-time metrics from Prometheus
 */

'use client';

import { useLiveMetrics } from '@/hooks/useLiveMetrics';
import { Activity, Zap, Shield, Cpu, Database, DollarSign } from 'lucide-react';

interface LiveMetricsPanelProps {
  projectId: string;
}

export function LiveMetricsPanel({ projectId }: LiveMetricsPanelProps) {
  const { metrics, connected, error } = useLiveMetrics(projectId);

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold gradient-text flex items-center gap-2">
          <Activity className="w-6 h-6" />
          Current Performance Metrics
        </h2>
        
        {/* Live Indicator */}
        <div className="flex items-center gap-2 glass-card px-3 py-1.5 rounded-lg">
          <span className="relative flex h-2 w-2">
            {connected ? (
              <>
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2 w-2 bg-green-400"></span>
              </>
            ) : (
              <span className="relative inline-flex rounded-full h-2 w-2 bg-red-400"></span>
            )}
          </span>
          <span className="text-sm text-white/80">
            {connected ? 'Live' : error || 'Connecting...'}
          </span>
        </div>
      </div>

      <p className="text-white/60 text-sm">
        Live metrics from the optimization target (updates every 5s)
      </p>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {/* Latency P95 */}
        <div className="glass-card p-6 relative overflow-hidden group hover-lift">
          <div className="absolute top-0 right-0 w-24 h-24 blur-2xl opacity-20 bg-gradient-to-br from-cyan-400 to-blue-600 group-hover:opacity-30 transition-opacity"></div>
          <div className="relative z-10">
            <div className="flex items-center gap-2 text-white/60 mb-2">
              <Zap className="w-5 h-5 text-cyan-400" />
              <span className="text-sm">Latency (P95)</span>
            </div>
            <div className="text-4xl font-bold text-cyan-400">
              {metrics.latency_p95 > 0 ? Math.round(metrics.latency_p95) : '--'}ms
            </div>
            <div className="text-xs text-white/40 mt-1">95th percentile response time</div>
          </div>
        </div>

        {/* Throughput */}
        <div className="glass-card p-6 relative overflow-hidden group hover-lift">
          <div className="absolute top-0 right-0 w-24 h-24 blur-2xl opacity-20 bg-gradient-to-br from-purple-400 to-purple-600 group-hover:opacity-30 transition-opacity"></div>
          <div className="relative z-10">
            <div className="flex items-center gap-2 text-white/60 mb-2">
              <Activity className="w-5 h-5 text-purple-400" />
              <span className="text-sm">Throughput</span>
            </div>
            <div className="text-4xl font-bold text-purple-400">
              {metrics.throughput > 0 ? metrics.throughput.toFixed(1) : '--'} <span className="text-2xl">req/s</span>
            </div>
            <div className="text-xs text-white/40 mt-1">Requests per second</div>
          </div>
        </div>

        {/* Error Rate */}
        <div className="glass-card p-6 relative overflow-hidden group hover-lift">
          <div className="absolute top-0 right-0 w-24 h-24 blur-2xl opacity-20 bg-gradient-to-br from-green-400 to-green-600 group-hover:opacity-30 transition-opacity"></div>
          <div className="relative z-10">
            <div className="flex items-center gap-2 text-white/60 mb-2">
              <Shield className="w-5 h-5 text-green-400" />
              <span className="text-sm">Error Rate</span>
            </div>
            <div className="text-4xl font-bold text-green-400">
              {metrics.error_rate > 0 ? metrics.error_rate.toFixed(3) : '0.000'}%
            </div>
            <div className="text-xs text-white/40 mt-1">Failed requests percentage</div>
          </div>
        </div>

        {/* CPU Usage */}
        <div className="glass-card p-6 relative overflow-hidden group hover-lift">
          <div className="absolute top-0 right-0 w-24 h-24 blur-2xl opacity-20 bg-gradient-to-br from-yellow-400 to-orange-500 group-hover:opacity-30 transition-opacity"></div>
          <div className="relative z-10">
            <div className="flex items-center gap-2 text-white/60 mb-2">
              <Cpu className="w-5 h-5 text-yellow-400" />
              <span className="text-sm">CPU Usage</span>
            </div>
            <div className="text-4xl font-bold text-yellow-400">
              {metrics.cpu_usage > 0 ? metrics.cpu_usage.toFixed(1) : '--'}%
            </div>
            <div className="text-xs text-white/40 mt-1">Current CPU utilization</div>
          </div>
        </div>

        {/* Memory */}
        <div className="glass-card p-6 relative overflow-hidden group hover-lift">
          <div className="absolute top-0 right-0 w-24 h-24 blur-2xl opacity-20 bg-gradient-to-br from-orange-400 to-red-500 group-hover:opacity-30 transition-opacity"></div>
          <div className="relative z-10">
            <div className="flex items-center gap-2 text-white/60 mb-2">
              <Database className="w-5 h-5 text-orange-400" />
              <span className="text-sm">Memory</span>
            </div>
            <div className="text-4xl font-bold text-orange-400">
              {metrics.memory_usage > 0 ? metrics.memory_usage.toFixed(1) : '--'}%
            </div>
            <div className="text-xs text-white/40 mt-1">Memory utilization</div>
          </div>
        </div>

        {/* Estimated Cost */}
        <div className="glass-card p-6 relative overflow-hidden group hover-lift">
          <div className="absolute top-0 right-0 w-24 h-24 blur-2xl opacity-20 bg-gradient-to-br from-pink-400 to-purple-600 group-hover:opacity-30 transition-opacity"></div>
          <div className="relative z-10">
            <div className="flex items-center gap-2 text-white/60 mb-2">
              <DollarSign className="w-5 h-5 text-pink-400" />
              <span className="text-sm">Est. Daily Cost</span>
            </div>
            <div className="text-4xl font-bold text-pink-400">
              ${metrics.daily_cost > 0 ? metrics.daily_cost.toFixed(2) : '--'}
            </div>
            <div className="text-xs text-white/40 mt-1">Estimated infrastructure cost</div>
          </div>
        </div>
      </div>

      {/* Connection Error */}
      {error && !connected && (
        <div className="glass-card p-4 border border-red-500/30 bg-red-500/10">
          <div className="flex items-center gap-2 text-red-400">
            <span>⚠️</span>
            <span>Live metrics unavailable: {error}</span>
          </div>
        </div>
      )}
    </div>
  );
}


