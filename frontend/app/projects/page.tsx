/**
 * Projects List Page - CRED-Style
 */

'use client';

import Link from 'next/link';
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { useProjects, useDeleteProject } from '@/hooks/useProjects';
import { 
  Plus, 
  Play, 
  Trash2, 
  ExternalLink,
  Calendar,
  Server,
  TrendingUp
} from 'lucide-react';
import { formatDateTime } from '@/lib/utils';
import { useState } from 'react';

export default function ProjectsPage() {
  const { data: projectsData, isLoading } = useProjects();
  const deleteProject = useDeleteProject();
  const [deletingId, setDeletingId] = useState<string | null>(null);

  const projects = projectsData?.projects || [];

  const handleDelete = async (id: string) => {
    if (confirm('Are you sure you want to delete this project?')) {
      setDeletingId(id);
      try {
        await deleteProject.mutateAsync(id);
      } finally {
        setDeletingId(null);
      }
    }
  };

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="skeleton h-32 rounded-xl" />
        <div className="skeleton h-32 rounded-xl" />
        <div className="skeleton h-32 rounded-xl" />
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-4xl font-bold gradient-text mb-2">
            Optimization Projects
          </h1>
          <p className="text-white/60">
            Manage and monitor your backend optimization projects
          </p>
        </div>
        
        <Link href="/projects/new">
          <Button variant="primary" icon={<Plus className="w-5 h-5" />}>
            New Project
          </Button>
        </Link>
      </div>

      {/* Projects Grid */}
      {projects.length > 0 ? (
        <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6">
          {projects.map((project) => (
            <Card key={project.id} hover glow className="flex flex-col">
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <CardTitle className="text-xl mb-2">{project.name}</CardTitle>
                    <CardDescription>{project.description}</CardDescription>
                  </div>
                  <Badge status={project.status} />
                </div>
              </CardHeader>

              <CardContent className="flex-1 space-y-4">
                {/* Service Info */}
                <div className="space-y-3">
                  <div className="flex items-center gap-3 text-sm">
                    <Server className="w-4 h-4 text-neon-blue" />
                    <span className="text-white/60">Service:</span>
                    <span className="text-white font-medium">{project.target_service_name}</span>
                  </div>
                  
                  <div className="flex items-center gap-3 text-sm">
                    <Calendar className="w-4 h-4 text-neon-purple" />
                    <span className="text-white/60">Created:</span>
                    <span className="text-white">{formatDateTime(project.created_at)}</span>
                  </div>

                  {project.best_configuration_id && (
                    <div className="flex items-center gap-3 text-sm">
                      <TrendingUp className="w-4 h-4 text-green-400" />
                      <span className="text-white/60">Optimized</span>
                      <span className="text-green-400 font-medium">✓</span>
                    </div>
                  )}
                </div>

                {/* URL */}
                <div className="p-3 glass-card rounded-lg">
                  <div className="flex items-center gap-2 text-sm">
                    <ExternalLink className="w-4 h-4 text-white/40" />
                    <span className="text-white/60 truncate">{project.target_service_url}</span>
                  </div>
                </div>
              </CardContent>

              <CardFooter>
                <div className="flex gap-2 w-full">
                  <Link href={`/projects/${project.id}`} className="flex-1">
                    <Button 
                      variant="primary" 
                      className="w-full"
                      icon={<Play className="w-4 h-4" />}
                    >
                      Optimize
                    </Button>
                  </Link>
                  
                  <Button
                    variant="ghost"
                    onClick={() => handleDelete(project.id)}
                    loading={deletingId === project.id}
                    icon={<Trash2 className="w-4 h-4" />}
                  />
                </div>
              </CardFooter>
            </Card>
          ))}
        </div>
      ) : (
        // Empty State
        <div className="text-center py-20 glass-card rounded-3xl">
          <div className="inline-flex p-8 glass-card rounded-full mb-6">
            <Plus className="w-16 h-16 text-neon-blue animate-pulse" />
          </div>
          <h3 className="text-2xl font-bold mb-2">No Projects Yet</h3>
          <p className="text-white/60 mb-8 max-w-md mx-auto">
            Create your first optimization project to start improving your backend performance
            with genetic algorithms.
          </p>
          <Link href="/projects/new">
            <Button variant="primary" size="lg" icon={<Plus className="w-5 h-5" />}>
              Create First Project
            </Button>
          </Link>
        </div>
      )}
    </div>
  );
}

