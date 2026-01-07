/**
 * CRED-Style Premium Navbar
 */

'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { Dna, LayoutDashboard, FolderKanban, Settings, Sparkles } from 'lucide-react';
import { cn } from '@/lib/utils';

export function Navbar() {
  const pathname = usePathname();

  const navItems = [
    { href: '/', label: 'Dashboard', icon: LayoutDashboard },
    { href: '/projects', label: 'Projects', icon: FolderKanban },
  ];

  return (
    <nav className="sticky top-0 z-50 w-full glass-card border-b border-white/10 backdrop-blur-xl">
      <div className="container mx-auto px-4">
        <div className="flex h-16 items-center justify-between">
          {/* Logo */}
          <Link href="/" className="flex items-center gap-3 group">
            <div className="relative">
              <div className="absolute inset-0 bg-neon-blue/20 blur-xl rounded-full group-hover:bg-neon-purple/20 transition-all duration-300" />
              <Dna className="w-8 h-8 text-neon-blue group-hover:text-neon-purple transition-colors duration-300 relative z-10 animate-float" />
            </div>
            <span className="text-2xl font-bold gradient-text">
              Code<span className="text-neon-purple">DNA</span>
            </span>
          </Link>

          {/* Navigation Links */}
          <div className="flex items-center gap-2">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = pathname === item.href;

              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={cn(
                    'flex items-center gap-2 px-4 py-2 rounded-lg font-medium transition-all duration-300',
                    isActive
                      ? 'bg-gradient-to-r from-neon-blue/20 to-neon-purple/20 text-white border border-neon-blue/30'
                      : 'text-white/60 hover:text-white hover:bg-white/5'
                  )}
                >
                  <Icon className="w-4 h-4" />
                  {item.label}
                </Link>
              );
            })}
          </div>

          {/* Right side - Status indicator */}
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2 glass-card px-3 py-1.5 rounded-lg">
              <span className="relative flex h-2 w-2">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2 w-2 bg-green-400"></span>
              </span>
              <span className="text-sm text-white/80">System Online</span>
            </div>

            {/* <button className="glass-card p-2 rounded-lg hover:bg-white/10 transition-all">
              <Settings className="w-5 h-5 text-white/60" />
            </button> */}
          </div>
        </div>
      </div>
    </nav>
  );
}

