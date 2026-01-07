/**
 * Project Detail Page with Real-time Optimization Monitoring
 * CRED-Style Premium Design
 */

'use client';

import { useState, useEffect } from 'react';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { useProject } from '@/hooks/useProjects';
import { useStartOptimization, useLatestOptimization } from '@/hooks/useOptimization';
import { 
  Play, 
  Settings, 
  TrendingUp,
  Zap,
  ArrowLeft,
  Sparkles,
  Activity
} from 'lucide-react';
import Link from 'next/link';
import { OptimizationMonitor } from '@/components/optimization/OptimizationMonitor';
import { StartOptimizationModal } from '@/components/optimization/StartOptimizationModal';
import { LiveMetricsPanel } from '@/components/optimization/LiveMetricsPanel';

export default function ProjectDetailPage({ params }: { params: { id: string } }) {
  const { id } = params;
  const { data: project, isLoading } = useProject(id);
  const { data: latestOptimization } = useLatestOptimization(id);
  const startOptimization = useStartOptimization();
  
  const [showStartModal, setShowStartModal] = useState(false);
  const [currentOptimizationId, setCurrentOptimizationId] = useState<string | null>(null);

  // Auto-load latest optimization on mount
  useEffect(() => {
    if (latestOptimization && !currentOptimizationId) {
      // Show the latest optimization if it exists
      setCurrentOptimizationId(latestOptimization.optimization_id);
    }
  }, [latestOptimization, currentOptimizationId]);

  const handleStartOptimization = async (config: {
    population_size: number;
    max_generations: number;
    mutation_rate: number;
    crossover_rate: number;
  }) => {
    try {
      const result = await startOptimization.mutateAsync({
        project_id: id,
        ...config,
      });
      
      setCurrentOptimizationId(result.optimization_id);
      setShowStartModal(false);
    } catch (error) {
      console.error('Failed to start optimization:', error);
    }
  };

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="skeleton h-32 rounded-xl" />
        <div className="skeleton h-96 rounded-xl" />
      </div>
    );
  }

  if (!project) {
    return (
      <div className="text-center py-20">
        <h2 className="text-2xl font-bold mb-2">Project Not Found</h2>
        <p className="text-white/60 mb-6">The project you're looking for doesn't exist.</p>
        <Link href="/projects">
          <Button variant="primary">Back to Projects</Button>
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div>
        <Link href="/projects">
          <Button variant="ghost" icon={<ArrowLeft className="w-4 h-4" />} className="mb-4">
            Back to Projects
          </Button>
        </Link>

        <div className="relative overflow-hidden rounded-2xl glass-card p-8 border-2 border-neon-blue/20">
          <div className="absolute top-0 right-0 w-64 h-64 bg-neon-blue/10 rounded-full blur-3xl" />
          
          <div className="relative z-10">
            <div className="flex items-start justify-between mb-4">
              <div className="flex-1">
                <div className="flex items-center gap-3 mb-2">
                  <Sparkles className="w-8 h-8 text-neon-blue" />
                  <h1 className="text-4xl font-bold gradient-text">{project.name}</h1>
                  <Badge status={project.status} />
                </div>
                
                {project.description && (
                  <p className="text-white/70 text-lg">{project.description}</p>
                )}
              </div>
            </div>

            {/* Project Info */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-6">
              <div className="glass-card p-4 rounded-xl">
                <p className="text-sm text-white/60 mb-1">Service Name</p>
                <p className="text-white font-semibold">{project.target_service_name}</p>
              </div>
              
              <div className="glass-card p-4 rounded-xl">
                <p className="text-sm text-white/60 mb-1">Service URL</p>
                <p className="text-white font-mono text-sm truncate">{project.target_service_url}</p>
              </div>
              
              <div className="glass-card p-4 rounded-xl">
                <p className="text-sm text-white/60 mb-1">Status</p>
                <p className="text-white font-semibold capitalize">{project.status}</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Actions */}
      <div className="flex gap-4">
        <Button
          variant="primary"
          size="lg"
          icon={<Play className="w-5 h-5" />}
          onClick={() => setShowStartModal(true)}
        >
          Start New Optimization
        </Button>
        
        {project.best_configuration_id && (
          <Button
            variant="secondary"
            size="lg"
            icon={<TrendingUp className="w-5 h-5" />}
          >
            View Best Configuration
          </Button>
        )}
      </div>

      {/* Current Optimization Monitor */}
      {currentOptimizationId && (
        <OptimizationMonitor optimizationId={currentOptimizationId} />
      )}

      {/* Live Performance Metrics */}
      <LiveMetricsPanel projectId={id} />

      {/* Previous Optimizations */}
      {!currentOptimizationId && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Activity className="w-6 h-6 text-neon-blue" />
              Optimization History
            </CardTitle>
            <CardDescription>
              View past optimization runs for this project
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="text-center py-12 text-white/60">
              <Zap className="w-12 h-12 mx-auto mb-4 opacity-50" />
              <p>No optimizations run yet.</p>
              <p className="text-sm mt-2">Start your first optimization to see results here.</p>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Start Optimization Modal */}
      {showStartModal && (
        <StartOptimizationModal
          projectId={id}
          onClose={() => setShowStartModal(false)}
          onStart={handleStartOptimization}
          isLoading={startOptimization.isPending}
        />
      )}
    </div>
  );
}

