/**
 * Start Optimization Modal - CRED-Style
 */

'use client';

import { useState } from 'react';
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Input } from '@/components/ui/Input';
import { X, Play, Settings } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

interface StartOptimizationModalProps {
  projectId: string;
  onClose: () => void;
  onStart: (config: {
    population_size: number;
    max_generations: number;
    mutation_rate: number;
    crossover_rate: number;
  }) => void;
  isLoading: boolean;
}

export function StartOptimizationModal({
  projectId,
  onClose,
  onStart,
  isLoading,
}: StartOptimizationModalProps) {
  const [config, setConfig] = useState({
    population_size: 20,
    max_generations: 50,
    mutation_rate: 0.15,
    crossover_rate: 0.7,
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onStart(config);
  };

  return (
    <AnimatePresence>
      <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
        {/* Backdrop */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="absolute inset-0 bg-black/80 backdrop-blur-sm"
          onClick={onClose}
        />

        {/* Modal */}
        <motion.div
          initial={{ scale: 0.95, opacity: 0, y: 20 }}
          animate={{ scale: 1, opacity: 1, y: 0 }}
          exit={{ scale: 0.95, opacity: 0, y: 20 }}
          transition={{ type: 'spring', damping: 25, stiffness: 300 }}
          className="relative z-10 w-full max-w-2xl"
        >
          <Card className="border-2 border-neon-blue/30 shadow-glow-lg">
            <CardHeader>
              <div className="flex items-start justify-between">
                <div className="flex items-center gap-3">
                  <div className="p-3 glass-card rounded-xl">
                    <Settings className="w-6 h-6 text-neon-blue" />
                  </div>
                  <div>
                    <CardTitle>Start New Optimization</CardTitle>
                    <CardDescription>
                      Configure genetic algorithm parameters
                    </CardDescription>
                  </div>
                </div>
                
                <button
                  onClick={onClose}
                  className="p-2 hover:bg-white/10 rounded-lg transition-colors"
                >
                  <X className="w-5 h-5 text-white/60" />
                </button>
              </div>
            </CardHeader>

            <form onSubmit={handleSubmit}>
              <CardContent className="space-y-6">
                {/* Population Size */}
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <label className="text-sm font-medium text-white/80">
                      Population Size
                    </label>
                    <span className="text-sm text-neon-blue font-semibold">
                      {config.population_size} configurations
                    </span>
                  </div>
                  <input
                    type="range"
                    min="5"
                    max="50"
                    step="5"
                    value={config.population_size}
                    onChange={(e) => setConfig({ ...config, population_size: parseInt(e.target.value) })}
                    className="w-full h-2 bg-white/10 rounded-lg appearance-none cursor-pointer accent-neon-blue"
                  />
                  <p className="text-xs text-white/40 mt-1">
                    Higher = more exploration, but slower
                  </p>
                </div>

                {/* Max Generations */}
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <label className="text-sm font-medium text-white/80">
                      Max Generations
                    </label>
                    <span className="text-sm text-neon-blue font-semibold">
                      {config.max_generations} generations
                    </span>
                  </div>
                  <input
                    type="range"
                    min="10"
                    max="100"
                    step="10"
                    value={config.max_generations}
                    onChange={(e) => setConfig({ ...config, max_generations: parseInt(e.target.value) })}
                    className="w-full h-2 bg-white/10 rounded-lg appearance-none cursor-pointer accent-neon-purple"
                  />
                  <p className="text-xs text-white/40 mt-1">
                    More generations = better results, but takes longer
                  </p>
                </div>

                {/* Advanced Settings */}
                <div className="pt-4 border-t border-white/10">
                  <p className="text-sm font-medium text-white/80 mb-4">Advanced Parameters</p>
                  
                  <div className="grid grid-cols-2 gap-4">
                    <Input
                      label="Mutation Rate"
                      type="number"
                      step="0.01"
                      min="0"
                      max="1"
                      value={config.mutation_rate}
                      onChange={(e) => setConfig({ ...config, mutation_rate: parseFloat(e.target.value) })}
                    />
                    
                    <Input
                      label="Crossover Rate"
                      type="number"
                      step="0.01"
                      min="0"
                      max="1"
                      value={config.crossover_rate}
                      onChange={(e) => setConfig({ ...config, crossover_rate: parseFloat(e.target.value) })}
                    />
                  </div>
                </div>

                {/* Estimated Time */}
                <div className="p-4 glass-card rounded-lg border border-neon-blue/20">
                  <div className="flex items-start gap-3">
                    <Play className="w-5 h-5 text-neon-blue mt-0.5" />
                    <div className="text-sm">
                      <p className="text-white/80 font-medium mb-1">Estimated Duration</p>
                      <p className="text-white/60">
                        ~{Math.ceil((config.population_size * config.max_generations * 60) / 60)} minutes
                        <span className="text-white/40"> (based on 1 min per generation)</span>
                      </p>
                    </div>
                  </div>
                </div>
              </CardContent>

              <CardFooter>
                <div className="flex gap-3 w-full">
                  <Button
                    type="button"
                    variant="ghost"
                    onClick={onClose}
                    className="flex-1"
                  >
                    Cancel
                  </Button>
                  <Button
                    type="submit"
                    variant="primary"
                    className="flex-1"
                    loading={isLoading}
                    icon={<Play className="w-4 h-4" />}
                  >
                    Start Optimization
                  </Button>
                </div>
              </CardFooter>
            </form>
          </Card>
        </motion.div>
      </div>
    </AnimatePresence>
  );
}

