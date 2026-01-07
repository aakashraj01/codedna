/**
 * React Query Hooks for Projects
 */

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { projectsApi, Project } from '@/lib/api';
import { useStore } from '@/lib/store';

// Get all projects
export function useProjects() {
  const setProjects = useStore((state) => state.setProjects);
  
  return useQuery({
    queryKey: ['projects'],
    queryFn: async () => {
      const data = await projectsApi.list();
      setProjects(data.projects);
      return data;
    },
    refetchInterval: 30000, // Refetch every 30 seconds
  });
}

// Get single project
export function useProject(id: string) {
  const setCurrentProject = useStore((state) => state.setCurrentProject);
  
  return useQuery({
    queryKey: ['project', id],
    queryFn: async () => {
      const project = await projectsApi.get(id);
      setCurrentProject(project);
      return project;
    },
    enabled: !!id,
  });
}

// Create project
export function useCreateProject() {
  const queryClient = useQueryClient();
  const addProject = useStore((state) => state.addProject);
  
  return useMutation({
    mutationFn: (data: Partial<Project>) => projectsApi.create(data),
    onSuccess: (project) => {
      queryClient.invalidateQueries({ queryKey: ['projects'] });
      addProject(project);
    },
  });
}

// Update project
export function useUpdateProject() {
  const queryClient = useQueryClient();
  const updateProject = useStore((state) => state.updateProject);
  
  return useMutation({
    mutationFn: ({ id, updates }: { id: string; updates: Partial<Project> }) =>
      projectsApi.update(id, updates),
    onSuccess: (project) => {
      queryClient.invalidateQueries({ queryKey: ['projects'] });
      queryClient.invalidateQueries({ queryKey: ['project', project.id] });
      updateProject(project.id, project);
    },
  });
}

// Delete project
export function useDeleteProject() {
  const queryClient = useQueryClient();
  const removeProject = useStore((state) => state.removeProject);
  
  return useMutation({
    mutationFn: (id: string) => projectsApi.delete(id),
    onSuccess: (_, id) => {
      queryClient.invalidateQueries({ queryKey: ['projects'] });
      removeProject(id);
    },
  });
}

