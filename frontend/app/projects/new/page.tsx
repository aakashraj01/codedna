/**
 * Create New Project Page - CRED-Style Form
 */

'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Input, Textarea } from '@/components/ui/Input';
import { useCreateProject } from '@/hooks/useProjects';
import { ArrowLeft, Sparkles, Server, Link as LinkIcon } from 'lucide-react';
import Link from 'next/link';

export default function NewProjectPage() {
  const router = useRouter();
  const createProject = useCreateProject();

  const [formData, setFormData] = useState({
    name: '',
    description: '',
    target_service_name: '',
    target_service_url: '',
  });

  const [errors, setErrors] = useState<Record<string, string>>({});

  const validate = () => {
    const newErrors: Record<string, string> = {};

    if (!formData.name.trim()) {
      newErrors.name = 'Project name is required';
    }

    if (!formData.target_service_name.trim()) {
      newErrors.target_service_name = 'Service name is required';
    }

    if (!formData.target_service_url.trim()) {
      newErrors.target_service_url = 'Service URL is required';
    } else if (!formData.target_service_url.startsWith('http')) {
      newErrors.target_service_url = 'URL must start with http:// or https://';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!validate()) return;

    try {
      const project = await createProject.mutateAsync(formData);
      router.push(`/projects/${project.id}`);
    } catch (error) {
      console.error('Failed to create project:', error);
    }
  };

  return (
    <div className="max-w-3xl mx-auto space-y-6 animate-fade-in">
      {/* Back Button */}
      <Link href="/projects">
        <Button variant="ghost" icon={<ArrowLeft className="w-4 h-4" />}>
          Back to Projects
        </Button>
      </Link>

      {/* Header */}
      <div className="relative overflow-hidden rounded-2xl glass-card p-8 border-2 border-neon-blue/20">
        <div className="absolute top-0 right-0 w-48 h-48 bg-neon-blue/10 rounded-full blur-3xl" />
        
        <div className="relative z-10 flex items-center gap-4">
          <div className="p-4 glass-card rounded-2xl">
            <Sparkles className="w-8 h-8 text-neon-blue" />
          </div>
          <div>
            <h1 className="text-3xl font-bold gradient-text mb-1">
              Create New Project
            </h1>
            <p className="text-white/60">
              Set up a new backend optimization project
            </p>
          </div>
        </div>
      </div>

      {/* Form */}
      <form onSubmit={handleSubmit}>
        <Card>
          <CardHeader>
            <CardTitle>Project Details</CardTitle>
            <CardDescription>
              Configure your optimization project
            </CardDescription>
          </CardHeader>

          <CardContent className="space-y-6">
            {/* Project Name */}
            <Input
              label="Project Name"
              placeholder="E-Commerce Backend Optimization"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              error={errors.name}
            />

            {/* Description */}
            <Textarea
              label="Description (Optional)"
              placeholder="Optimize our e-commerce backend for better performance and lower costs..."
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              rows={3}
            />

            {/* Divider */}
            <div className="border-t border-white/10 pt-6">
              <h4 className="text-lg font-semibold mb-4 flex items-center gap-2">
                <Server className="w-5 h-5 text-neon-blue" />
                Target Service
              </h4>
            </div>

            {/* Service Name */}
            <Input
              label="Service Name"
              placeholder="ecommerce-api"
              value={formData.target_service_name}
              onChange={(e) => setFormData({ ...formData, target_service_name: e.target.value })}
              error={errors.target_service_name}
            />

            {/* Service URL */}
            <Input
              label="Service URL"
              type="url"
              placeholder="http://localhost:8001"
              value={formData.target_service_url}
              onChange={(e) => setFormData({ ...formData, target_service_url: e.target.value })}
              error={errors.target_service_url}
            />

            {/* Info Box */}
            <div className="p-4 glass-card rounded-lg border border-neon-blue/20">
              <div className="flex items-start gap-3">
                <LinkIcon className="w-5 h-5 text-neon-blue mt-0.5" />
                <div className="text-sm">
                  <p className="text-white/80 font-medium mb-1">Service Requirements</p>
                  <p className="text-white/60">
                    Your service must expose a <code>/metrics</code> endpoint with Prometheus metrics
                    for CodeDNA to collect performance data.
                  </p>
                </div>
              </div>
            </div>
          </CardContent>

          <CardFooter>
            <div className="flex gap-3 w-full">
              <Link href="/projects" className="flex-1">
                <Button variant="ghost" className="w-full">
                  Cancel
                </Button>
              </Link>
              <Button
                type="submit"
                variant="primary"
                className="flex-1"
                loading={createProject.isPending}
                icon={<Sparkles className="w-4 h-4" />}
              >
                Create Project
              </Button>
            </div>
          </CardFooter>
        </Card>
      </form>
    </div>
  );
}

