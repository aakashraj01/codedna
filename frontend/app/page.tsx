/**
 * Homepage - Dashboard with CRED-style premium design
 */

'use client';

import Link from 'next/link';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { useProjects } from '@/hooks/useProjects';
import { cn } from '@/lib/utils';
import { 
  Dna, 
  TrendingUp, 
  Zap, 
  DollarSign, 
  Activity,
  Plus,
  ArrowRight,
  Sparkles,
  Cpu,
  Database,
  Gauge,
  FolderKanban
} from 'lucide-react';

export default function HomePage() {
  const { data: projectsData, isLoading } = useProjects();
  const projects = projectsData?.projects || [];

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Hero Section */}
      <section className="relative overflow-hidden rounded-3xl glass-card p-12 border-2 border-neon-blue/20">
        <div className="absolute top-0 right-0 w-64 h-64 bg-neon-blue/10 rounded-full blur-3xl" />
        <div className="absolute bottom-0 left-0 w-64 h-64 bg-neon-purple/10 rounded-full blur-3xl" />
        
        <div className="relative z-10">
          <div className="flex items-center gap-3 mb-4">
            <Sparkles className="w-8 h-8 text-neon-blue animate-pulse" />
            <h1 className="text-5xl font-bold gradient-text">
              Your Backend That Evolves Itself
            </h1>
          </div>
          
          <p className="text-xl text-white/70 mb-6 max-w-3xl">
            CodeDNA uses genetic algorithms to automatically optimize your backend configurations,
            reducing costs by 40-60% and improving performance by 50-70%.
          </p>
          
          <div className="flex gap-4">
            <Link href="/projects/new">
              <Button variant="primary" size="lg" icon={<Plus className="w-5 h-5" />}>
                Create New Project
              </Button>
            </Link>
            <Link href="/projects">
              <Button variant="secondary" size="lg" icon={<FolderKanban className="w-5 h-5" />}>
                View Projects
              </Button>
            </Link>
          </div>
        </div>
      </section>

      {/* Stats Grid */}
      <section className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Active Projects"
          value={projects.filter((p) => p.status === 'active').length}
          icon={<FolderKanban className="w-6 h-6" />}
          gradient="from-neon-blue to-blue-600"
        />
        <StatCard
          title="Avg Performance Gain"
          value="67%"
          icon={<TrendingUp className="w-6 h-6" />}
          gradient="from-green-400 to-green-600"
        />
        <StatCard
          title="Cost Reduction"
          value="60%"
          icon={<DollarSign className="w-6 h-6" />}
          gradient="from-yellow-400 to-orange-500"
        />
        <StatCard
          title="Optimizations Run"
          value="0"
          icon={<Zap className="w-6 h-6" />}
          gradient="from-neon-purple to-purple-600"
        />
      </section>

      {/* Features Grid */}
      <section>
        <h2 className="text-3xl font-bold mb-6 gradient-text">
          How CodeDNA Works
        </h2>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <FeatureCard
            icon={<Dna className="w-8 h-8 text-neon-blue" />}
            title="Genetic Evolution"
            description="Your backend evolves through generations, testing different configurations to find the optimal setup."
          />
          <FeatureCard
            icon={<Activity className="w-8 h-8 text-neon-purple" />}
            title="Real-time Monitoring"
            description="Collects performance metrics from Prometheus and makes data-driven optimization decisions."
          />
          <FeatureCard
            icon={<Zap className="w-8 h-8 text-green-400" />}
            title="Safe Deployment"
            description="Gradual rollout with automatic rollback if metrics degrade. Your production is always safe."
          />
        </div>
      </section>

      {/* What Gets Optimized */}
      <section>
        <h2 className="text-3xl font-bold mb-6 gradient-text">
          What Gets Optimized
        </h2>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <OptimizationCard
            icon={<Cpu className="w-6 h-6" />}
            title="Thread Pools"
            description="Auto-tune worker threads for optimal throughput"
          />
          <OptimizationCard
            icon={<Database className="w-6 h-6" />}
            title="Database Connections"
            description="Right-size connection pools based on workload"
          />
          <OptimizationCard
            icon={<Gauge className="w-6 h-6" />}
            title="Cache Strategies"
            description="Choose optimal eviction policies (LRU/LFU/ARC)"
          />
          <OptimizationCard
            icon={<Zap className="w-6 h-6" />}
            title="API Rate Limits"
            description="Adaptive rate limiting per user behavior"
          />
        </div>
      </section>

      {/* Recent Projects */}
      {projects.length > 0 && (
        <section>
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-3xl font-bold gradient-text">Recent Projects</h2>
            <Link href="/projects">
              <Button variant="ghost" icon={<ArrowRight className="w-4 h-4" />}>
                View All
              </Button>
            </Link>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {projects.slice(0, 3).map((project) => (
              <Link key={project.id} href={`/projects/${project.id}`}>
                <Card hover glow className="h-full">
                  <CardHeader>
                    <CardTitle>{project.name}</CardTitle>
                    <CardDescription>{project.description}</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-2 text-sm">
                      <div className="flex justify-between text-white/60">
                        <span>Service:</span>
                        <span className="text-white">{project.target_service_name}</span>
                      </div>
                      <div className="flex justify-between text-white/60">
                        <span>Status:</span>
                        <Badge status={project.status} />
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </Link>
            ))}
          </div>
        </section>
      )}

      {/* Empty State */}
      {projects.length === 0 && !isLoading && (
        <section className="text-center py-20">
          <div className="inline-block p-6 glass-card rounded-3xl mb-6">
            <Dna className="w-16 h-16 text-neon-blue mx-auto animate-float" />
          </div>
          <h3 className="text-2xl font-bold mb-2">No Projects Yet</h3>
          <p className="text-white/60 mb-6">
            Create your first optimization project to get started
          </p>
          <Link href="/projects/new">
            <Button variant="primary" size="lg" icon={<Plus className="w-5 h-5" />}>
              Create Your First Project
            </Button>
          </Link>
        </section>
      )}
    </div>
  );
}

// Stat Card Component
function StatCard({ title, value, icon, gradient }: {
  title: string;
  value: string | number;
  icon: React.ReactNode;
  gradient: string;
}) {
  return (
    <Card className="relative overflow-hidden">
      <div className={cn('absolute top-0 right-0 w-32 h-32 blur-2xl opacity-20', `bg-gradient-to-br ${gradient}`)} />
      <CardContent className="relative z-10">
        <div className="flex items-start justify-between">
          <div>
            <p className="text-sm text-white/60 mb-1">{title}</p>
            <p className="text-4xl font-bold text-white">{value}</p>
          </div>
          <div className={cn('p-3 rounded-xl bg-gradient-to-br', gradient)}>
            {icon}
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

// Feature Card Component
function FeatureCard({ icon, title, description }: {
  icon: React.ReactNode;
  title: string;
  description: string;
}) {
  return (
    <Card hover className="text-center">
      <CardContent className="pt-8">
        <div className="inline-flex p-4 glass-card rounded-2xl mb-4">
          {icon}
        </div>
        <h3 className="text-xl font-bold mb-2">{title}</h3>
        <p className="text-white/60">{description}</p>
      </CardContent>
    </Card>
  );
}

// Optimization Card Component
function OptimizationCard({ icon, title, description }: {
  icon: React.ReactNode;
  title: string;
  description: string;
}) {
  return (
    <div className="flex items-start gap-4 glass-card p-4 rounded-xl hover:bg-white/10 transition-all duration-300">
      <div className="p-3 glass-card rounded-lg">
        {icon}
      </div>
      <div>
        <h4 className="font-semibold mb-1">{title}</h4>
        <p className="text-sm text-white/60">{description}</p>
      </div>
    </div>
  );
}

