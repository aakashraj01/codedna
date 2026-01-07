/**
 * CRED-Style Badge Component
 */

import { HTMLAttributes } from 'react';
import { cn, getStatusColor } from '@/lib/utils';

interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  status?: string;
  variant?: 'default' | 'outline';
  pulse?: boolean;
}

export function Badge({ 
  status, 
  variant = 'default', 
  pulse = false,
  className, 
  children, 
  ...props 
}: BadgeProps) {
  const statusColor = status ? getStatusColor(status) : '';
  
  return (
    <span
      className={cn(
        'inline-flex items-center gap-2 px-3 py-1 rounded-full text-sm font-medium',
        variant === 'outline' && 'border',
        statusColor || 'bg-white/10 text-white/80 border-white/20',
        className
      )}
      {...props}
    >
      {pulse && (
        <span className="relative flex h-2 w-2">
          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-current opacity-75"></span>
          <span className="relative inline-flex rounded-full h-2 w-2 bg-current"></span>
        </span>
      )}
      {children || status}
    </span>
  );
}

