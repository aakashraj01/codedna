/**
 * Evolution Chart - Real-time Fitness Visualization
 * CRED-Style with smooth animations
 */

'use client';

import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

interface EvolutionChartProps {
  data: Array<{
    generation: number;
    avg: number;
    max: number;
    min: number;
  }>;
}

export function EvolutionChart({ data }: EvolutionChartProps) {
  // Custom tooltip
  const CustomTooltip = ({ active, payload }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="glass-card p-4 rounded-xl border border-white/20">
          <p className="text-white font-semibold mb-2">
            Generation {payload[0].payload.generation}
          </p>
          {payload.map((entry: any, index: number) => (
            <div key={index} className="flex items-center gap-2 text-sm">
              <div 
                className="w-3 h-3 rounded-full" 
                style={{ backgroundColor: entry.color }}
              />
              <span className="text-white/60">{entry.name}:</span>
              <span className="text-white font-semibold">
                {entry.value.toFixed(4)}
              </span>
            </div>
          ))}
        </div>
      );
    }
    return null;
  };

  return (
    <div className="w-full h-96">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart
          data={data}
          margin={{ top: 5, right: 30, left: 20, bottom: 5 }}
        >
          <defs>
            <linearGradient id="colorMax" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#00F0FF" stopOpacity={0.8}/>
              <stop offset="95%" stopColor="#00F0FF" stopOpacity={0.1}/>
            </linearGradient>
            <linearGradient id="colorAvg" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#A855F7" stopOpacity={0.8}/>
              <stop offset="95%" stopColor="#A855F7" stopOpacity={0.1}/>
            </linearGradient>
            <linearGradient id="colorMin" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#EC4899" stopOpacity={0.6}/>
              <stop offset="95%" stopColor="#EC4899" stopOpacity={0.1}/>
            </linearGradient>
          </defs>
          
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255, 255, 255, 0.05)" />
          
          <XAxis 
            dataKey="generation" 
            stroke="rgba(255, 255, 255, 0.4)"
            style={{ fontSize: '12px' }}
            label={{ value: 'Generation', position: 'insideBottom', offset: -5, fill: 'rgba(255, 255, 255, 0.6)' }}
          />
          
          <YAxis 
            stroke="rgba(255, 255, 255, 0.4)"
            style={{ fontSize: '12px' }}
            label={{ value: 'Fitness Score', angle: -90, position: 'insideLeft', fill: 'rgba(255, 255, 255, 0.6)' }}
            domain={[0, 1]}
          />
          
          <Tooltip content={<CustomTooltip />} />
          
          <Legend 
            wrapperStyle={{ paddingTop: '20px' }}
            iconType="circle"
          />
          
          <Line 
            type="monotone" 
            dataKey="max" 
            stroke="#00F0FF" 
            strokeWidth={3}
            name="Best Fitness"
            dot={{ fill: '#00F0FF', r: 4 }}
            activeDot={{ r: 6, fill: '#00F0FF' }}
            animationDuration={500}
            fill="url(#colorMax)"
          />
          
          <Line 
            type="monotone" 
            dataKey="avg" 
            stroke="#A855F7" 
            strokeWidth={2}
            name="Average Fitness"
            dot={{ fill: '#A855F7', r: 3 }}
            animationDuration={500}
            fill="url(#colorAvg)"
          />
          
          <Line 
            type="monotone" 
            dataKey="min" 
            stroke="#EC4899" 
            strokeWidth={1}
            strokeDasharray="5 5"
            name="Worst Fitness"
            dot={false}
            animationDuration={500}
            fill="url(#colorMin)"
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

