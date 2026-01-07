/**
 * Real-time Optimization Monitor
 * Shows live evolution progress with CRED-style design
 */

'use client';

import { useEffect } from 'react';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { useOptimizationStatus, useEvolutionHistory, useStopOptimization, useDeployConfiguration } from '@/hooks/useOptimization';
// import { useWebSocket } from '@/hooks/useWebSocket'; // Disabled: Using REST API instead of Socket.IO
import { EvolutionChart } from './EvolutionChart';
import { ConfigurationDisplay } from './ConfigurationDisplay';
import { 
  Activity, 
  StopCircle, 
  Rocket,
  TrendingUp,
  Clock,
  Zap
} from 'lucide-react';
import { formatDuration } from '@/lib/utils';
import { useStore } from '@/lib/store';

interface OptimizationMonitorProps {
  optimizationId: string;
}

export function OptimizationMonitor({ optimizationId }: OptimizationMonitorProps) {
  const { data: optimization } = useOptimizationStatus(optimizationId);
  const { data: history } = useEvolutionHistory(optimizationId);
  const stopOptimization = useStopOptimization();
  const deployConfig = useDeployConfiguration();
  const updateOptimization = useStore((state) => state.updateOptimization);

  // WebSocket for real-time updates (DISABLED - using polling instead)
  const isConnected = false; // Disabled Socket.IO
  const lastMessage = null;
  
  // const { isConnected, lastMessage } = useWebSocket(optimizationId, {
  //   onMessage: (data) => {
  //     console.log('Real-time update:', data);
  //     
  //     // Update optimization in store
  //     if (data.current_generation) {
  //       updateOptimization(optimizationId, {
  //         current_generation: data.current_generation,
  //         best_fitness_score: data.best_fitness,
  //       });
  //     }
  //   },
  // });

  const isRunning = optimization?.status === 'running';
  const isCompleted = optimization?.status === 'completed';
  const canDeploy = isCompleted && optimization?.best_configuration_id;

  const progress = optimization
    ? (optimization.current_generation / optimization.max_generations) * 100
    : 0;

  return (
    <div className="space-y-6 animate-slide-up">
      {/* Status Header */}
      <Card className="border-2 border-neon-blue/30">
        <CardContent className="pt-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="p-4 glass-card rounded-2xl">
                <Activity className="w-8 h-8 text-neon-blue animate-pulse" />
              </div>
              
              <div>
                <div className="flex items-center gap-3 mb-1">
                  <h3 className="text-2xl font-bold">Optimization in Progress</h3>
                  <Badge status={optimization?.status} pulse={isRunning} />
                </div>
                
                <div className="flex items-center gap-4 text-sm text-white/60">
                  <span className="flex items-center gap-2">
                    <Zap className="w-4 h-4" />
                    Generation {optimization?.current_generation || 0}/{optimization?.max_generations || 0}
                  </span>
                  
                  {optimization?.duration_seconds && (
                    <span className="flex items-center gap-2">
                      <Clock className="w-4 h-4" />
                      {formatDuration(optimization.duration_seconds)}
                    </span>
                  )}
                  
                  {/* Live updates indicator removed - using polling instead */}
                </div>
              </div>
            </div>

            <div className="flex gap-2">
              {isRunning && (
                <Button
                  variant="danger"
                  icon={<StopCircle className="w-4 h-4" />}
                  onClick={() => stopOptimization.mutate(optimizationId)}
                  loading={stopOptimization.isPending}
                >
                  Stop
                </Button>
              )}
              
              {canDeploy && (
                <Button
                  variant="primary"
                  icon={<Rocket className="w-4 h-4" />}
                  onClick={() => deployConfig.mutate(optimizationId)}
                  loading={deployConfig.isPending}
                >
                  Deploy Best Config
                </Button>
              )}
            </div>
          </div>

          {/* Progress Bar */}
          <div className="mt-6">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm text-white/60">Evolution Progress</span>
              <span className="text-sm font-semibold text-neon-blue">{progress.toFixed(0)}%</span>
            </div>
            
            <div className="relative h-3 bg-white/5 rounded-full overflow-hidden">
              <div
                className="absolute inset-y-0 left-0 bg-gradient-to-r from-neon-blue to-neon-purple rounded-full transition-all duration-500 shadow-glow"
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Evolution Chart */}
      {history && history.generations.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <TrendingUp className="w-6 h-6 text-neon-blue" />
              Evolution Progress
            </CardTitle>
            <CardDescription>
              Fitness scores improving over generations
            </CardDescription>
          </CardHeader>
          <CardContent>
            <EvolutionChart data={history.generations} />
          </CardContent>
        </Card>
      )}

      {/* Live Metrics moved to LiveMetricsPanel in project page */}

      {/* Best Configuration */}
      {isCompleted && optimization?.best_configuration_id && (
        <ConfigurationDisplay 
          configurationId={optimization.best_configuration_id}
          showComparison={true}
        />
      )}
    </div>
  );
}

