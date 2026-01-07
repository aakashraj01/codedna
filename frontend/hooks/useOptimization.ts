/**
 * React Query Hooks for Optimization
 */

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { optimizationApi } from '@/lib/api';
import { useStore } from '@/lib/store';

// Get optimization status
export function useOptimizationStatus(id: string, enabled = true) {
  const setOptimization = useStore((state) => state.setOptimization);
  
  return useQuery({
    queryKey: ['optimization', id],
    queryFn: async () => {
      const data = await optimizationApi.getStatus(id);
      setOptimization(id, data);
      return data;
    },
    enabled: enabled && !!id,
    refetchInterval: (query) => {
      // Refetch every 2 seconds if running or queued, otherwise stop
      const data = query.state.data;
      if (data?.status === 'running' || data?.status === 'queued') {
        return 2000; // Poll every 2 seconds
      }
      return false; // Stop polling when completed/failed
    },
    refetchIntervalInBackground: true,
    gcTime: 0, // Don't cache
    staleTime: 0, // Always fetch fresh
  });
}

// Get evolution history
export function useEvolutionHistory(id: string) {
  return useQuery({
    queryKey: ['evolution-history', id],
    queryFn: () => optimizationApi.getHistory(id),
    enabled: !!id,
    refetchInterval: 3000, // Refetch every 3 seconds (less aggressive than status)
    refetchIntervalInBackground: true,
    gcTime: 0, // Don't cache old data
    staleTime: 0, // Always fetch fresh data
  });
}

// Start optimization
export function useStartOptimization() {
  const queryClient = useQueryClient();
  const setOptimization = useStore((state) => state.setOptimization);
  
  return useMutation({
    mutationFn: (params: {
      project_id: string;
      population_size?: number;
      max_generations?: number;
      mutation_rate?: number;
      crossover_rate?: number;
    }) => optimizationApi.start(params),
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['optimizations'] });
      if (data.optimization_id) {
        setOptimization(data.optimization_id, {
          optimization_id: data.optimization_id,
          project_id: data.project_id,
          status: data.status,
          current_generation: 0,
          max_generations: 50,
        });
      }
    },
  });
}

// Stop optimization
export function useStopOptimization() {
  const queryClient = useQueryClient();
  const updateOptimization = useStore((state) => state.updateOptimization);
  
  return useMutation({
    mutationFn: (id: string) => optimizationApi.stop(id),
    onSuccess: (_, id) => {
      queryClient.invalidateQueries({ queryKey: ['optimization', id] });
      updateOptimization(id, { status: 'cancelled' });
    },
  });
}

// Deploy configuration
export function useDeployConfiguration() {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (optimizationId: string) => optimizationApi.deploy(optimizationId),
    onSuccess: (_, optimizationId) => {
      queryClient.invalidateQueries({ queryKey: ['optimization', optimizationId] });
    },
  });
}

// Get latest optimization for project
export function useLatestOptimization(projectId: string, enabled = true) {
  return useQuery({
    queryKey: ['latest-optimization', projectId],
    queryFn: () => optimizationApi.getLatestForProject(projectId),
    enabled: enabled && !!projectId,
    retry: false, // Don't retry if no optimizations exist
  });
}

