/**
 * Configuration Display - Show best configuration with comparison
 */

'use client';

import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card';
import { Badge } from '@/components/ui/Badge';
import { 
  Cpu, 
  Database, 
  HardDrive, 
  Gauge,
  ArrowRight,
  TrendingUp,
  TrendingDown
} from 'lucide-react';

interface ConfigurationDisplayProps {
  configurationId: string;
  showComparison?: boolean;
}

export function ConfigurationDisplay({ 
  configurationId, 
  showComparison = false 
}: ConfigurationDisplayProps) {
  // Mock configuration data (in real implementation, fetch from API)
  const bestConfig = {
    thread_pool_size: 42,
    thread_pool_max_queue_size: 4500,
    db_connection_pool_size: 87,
    db_connection_timeout_ms: 5000,
    db_query_timeout_ms: 15000,
    db_batch_size: 1000,
    cache_ttl_seconds: 1800,
    cache_max_memory_mb: 1024,
    cache_strategy: 'ARC',
    cache_eviction_threshold: 0.85,
    api_rate_limit_per_minute: 5000,
    api_timeout_ms: 10000,
    api_retry_attempts: 3,
    api_circuit_breaker_threshold: 30,
  };

  const beforeConfig = {
    thread_pool_size: 10,
    db_connection_pool_size: 20,
    cache_strategy: 'LRU',
    cache_ttl_seconds: 3600,
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <TrendingUp className="w-6 h-6 text-green-400" />
          Optimized Configuration
        </CardTitle>
        <CardDescription>
          Best configuration found by genetic algorithm
        </CardDescription>
      </CardHeader>

      <CardContent className="space-y-6">
        {/* Thread Pool Section */}
        <ConfigSection
          icon={<Cpu className="w-5 h-5 text-neon-blue" />}
          title="Thread Pool"
          configs={[
            {
              label: 'Thread Pool Size',
              value: bestConfig.thread_pool_size,
              before: showComparison ? beforeConfig.thread_pool_size : undefined,
              unit: 'threads',
            },
            {
              label: 'Max Queue Size',
              value: bestConfig.thread_pool_max_queue_size,
              unit: 'requests',
            },
          ]}
        />

        {/* Database Section */}
        <ConfigSection
          icon={<Database className="w-5 h-5 text-neon-purple" />}
          title="Database"
          configs={[
            {
              label: 'Connection Pool',
              value: bestConfig.db_connection_pool_size,
              before: showComparison ? beforeConfig.db_connection_pool_size : undefined,
              unit: 'connections',
            },
            {
              label: 'Connection Timeout',
              value: bestConfig.db_connection_timeout_ms,
              unit: 'ms',
            },
            {
              label: 'Query Timeout',
              value: bestConfig.db_query_timeout_ms,
              unit: 'ms',
            },
            {
              label: 'Batch Size',
              value: bestConfig.db_batch_size,
              unit: 'records',
            },
          ]}
        />

        {/* Cache Section */}
        <ConfigSection
          icon={<HardDrive className="w-5 h-5 text-green-400" />}
          title="Cache"
          configs={[
            {
              label: 'Strategy',
              value: bestConfig.cache_strategy,
              before: showComparison ? beforeConfig.cache_strategy : undefined,
              isString: true,
            },
            {
              label: 'TTL',
              value: bestConfig.cache_ttl_seconds,
              before: showComparison ? beforeConfig.cache_ttl_seconds : undefined,
              unit: 'seconds',
            },
            {
              label: 'Max Memory',
              value: bestConfig.cache_max_memory_mb,
              unit: 'MB',
            },
            {
              label: 'Eviction Threshold',
              value: (bestConfig.cache_eviction_threshold * 100).toFixed(0),
              unit: '%',
            },
          ]}
        />

        {/* API Section */}
        <ConfigSection
          icon={<Gauge className="w-5 h-5 text-yellow-400" />}
          title="API Configuration"
          configs={[
            {
              label: 'Rate Limit',
              value: bestConfig.api_rate_limit_per_minute,
              unit: 'req/min',
            },
            {
              label: 'Timeout',
              value: bestConfig.api_timeout_ms,
              unit: 'ms',
            },
            {
              label: 'Retry Attempts',
              value: bestConfig.api_retry_attempts,
            },
            {
              label: 'Circuit Breaker',
              value: bestConfig.api_circuit_breaker_threshold,
              unit: 'failures',
            },
          ]}
        />
      </CardContent>
    </Card>
  );
}

function ConfigSection({ 
  icon, 
  title, 
  configs 
}: { 
  icon: React.ReactNode; 
  title: string; 
  configs: Array<{
    label: string;
    value: number | string;
    before?: number | string;
    unit?: string;
    isString?: boolean;
  }>;
}) {
  return (
    <div>
      <div className="flex items-center gap-2 mb-4">
        <div className="p-2 glass-card rounded-lg">
          {icon}
        </div>
        <h4 className="text-lg font-semibold">{title}</h4>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {configs.map((config, index) => (
          <ConfigRow key={index} {...config} />
        ))}
      </div>
    </div>
  );
}

function ConfigRow({ 
  label, 
  value, 
  before, 
  unit, 
  isString 
}: {
  label: string;
  value: number | string;
  before?: number | string;
  unit?: string;
  isString?: boolean;
}) {
  const hasImprovement = before !== undefined && before !== value;
  const improvement = hasImprovement && !isString
    ? ((Number(value) - Number(before)) / Number(before)) * 100
    : 0;
  const isPositive = improvement > 0;

  return (
    <div className="glass-card p-3 rounded-lg">
      <p className="text-xs text-white/60 mb-1">{label}</p>
      
      <div className="flex items-center gap-2">
        {hasImprovement && (
          <>
            <span className="text-white/40 line-through text-sm">
              {before}{unit ? ` ${unit}` : ''}
            </span>
            <ArrowRight className="w-3 h-3 text-white/40" />
          </>
        )}
        
        <span className="text-white font-semibold">
          {value}{unit ? ` ${unit}` : ''}
        </span>
        
        {hasImprovement && !isString && (
          <span className={`text-xs flex items-center gap-1 ${
            isPositive ? 'text-green-400' : 'text-red-400'
          }`}>
            {isPositive ? <TrendingUp className="w-3 h-3" /> : <TrendingDown className="w-3 h-3" />}
            {Math.abs(improvement).toFixed(0)}%
          </span>
        )}
      </div>
    </div>
  );
}

