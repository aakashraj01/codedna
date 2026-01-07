/**
 * Root Layout - CRED-Style Premium Theme
 */

import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';
import { Providers } from './providers';
import { Navbar } from '@/components/layout/Navbar';

const inter = Inter({ subsets: ['latin'] });

export const metadata: Metadata = {
  title: 'CodeDNA - Self-Optimizing Backend Platform',
  description: 'Your backend that evolves itself using genetic algorithms',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className={inter.className}>
        <Providers>
          {/* Premium gradient background */}
          <div className="fixed inset-0 bg-gradient-to-br from-dark-50 via-dark-100 to-dark-200 -z-10" />
          
          {/* Animated gradient orbs */}
          <div className="fixed top-0 left-0 w-96 h-96 bg-neon-blue/20 rounded-full blur-3xl -z-10 animate-pulse-slow" />
          <div className="fixed bottom-0 right-0 w-96 h-96 bg-neon-purple/20 rounded-full blur-3xl -z-10 animate-pulse-slow" style={{ animationDelay: '1s' }} />
          
          {/* Grid pattern overlay */}
          <div className="fixed inset-0 premium-grid opacity-20 -z-10" />
          
          <div className="min-h-screen flex flex-col">
            <Navbar />
            <main className="flex-1 container mx-auto px-4 py-8">
              {children}
            </main>
          </div>
        </Providers>
      </body>
    </html>
  );
}

