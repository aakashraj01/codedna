/**
 * Live Metrics Display - Real-time Performance Stats
 */

'use client';

import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card';
import { Activity, Zap, DollarSign, Shield, Cpu, Database } from 'lucide-react';
import { useOptimizationStatus } from '@/hooks/useOptimization';
import { formatLatency, formatPercentage, formatCost } from '@/lib/utils';

interface LiveMetricsProps {
  optimizationId: string;
}

export function LiveMetrics({ optimizationId }: LiveMetricsProps) {
  const { data: optimization } = useOptimizationStatus(optimizationId);

  // Mock current metrics (in real implementation, fetch from API)
  const currentMetrics = {
    latency_p95: 85.2,
    requests_per_second: 1250,
    error_rate: 0.002,
    cpu_usage: 0.45,
    memory_usage: 0.62,
    estimated_daily_cost: 12.50,
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Activity className="w-6 h-6 text-neon-blue" />
          Current Performance Metrics
        </CardTitle>
        <CardDescription>
          Live metrics from the optimization target
        </CardDescription>
      </CardHeader>

      <CardContent>
        <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
          <MetricCard
            icon={<Zap className="w-5 h-5" />}
            label="Latency (P95)"
            value={formatLatency(currentMetrics.latency_p95)}
            color="text-neon-blue"
            bgColor="bg-neon-blue/10"
          />
          
          <MetricCard
            icon={<Activity className="w-5 h-5" />}
            label="Throughput"
            value={`${currentMetrics.requests_per_second.toFixed(0)} req/s`}
            color="text-neon-purple"
            bgColor="bg-neon-purple/10"
          />
          
          <MetricCard
            icon={<Shield className="w-5 h-5" />}
            label="Error Rate"
            value={formatPercentage(currentMetrics.error_rate, 3)}
            color="text-green-400"
            bgColor="bg-green-400/10"
          />
          
          <MetricCard
            icon={<Cpu className="w-5 h-5" />}
            label="CPU Usage"
            value={formatPercentage(currentMetrics.cpu_usage)}
            color="text-yellow-400"
            bgColor="bg-yellow-400/10"
          />
          
          <MetricCard
            icon={<Database className="w-5 h-5" />}
            label="Memory"
            value={formatPercentage(currentMetrics.memory_usage)}
            color="text-orange-400"
            bgColor="bg-orange-400/10"
          />
          
          <MetricCard
            icon={<DollarSign className="w-5 h-5" />}
            label="Est. Daily Cost"
            value={formatCost(currentMetrics.estimated_daily_cost)}
            color="text-pink-400"
            bgColor="bg-pink-400/10"
          />
        </div>
      </CardContent>
    </Card>
  );
}

function MetricCard({ 
  icon, 
  label, 
  value, 
  color, 
  bgColor 
}: { 
  icon: React.ReactNode; 
  label: string; 
  value: string; 
  color: string;
  bgColor: string;
}) {
  return (
    <div className="glass-card p-4 rounded-xl hover:bg-white/10 transition-all duration-300">
      <div className={`inline-flex p-2 ${bgColor} rounded-lg mb-3`}>
        <div className={color}>{icon}</div>
      </div>
      <p className="text-sm text-white/60 mb-1">{label}</p>
      <p className={`text-2xl font-bold ${color}`}>{value}</p>
    </div>
  );
}

