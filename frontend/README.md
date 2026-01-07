# 🎨 CodeDNA Frontend Dashboard

CRED-style premium UI for the CodeDNA self-optimizing backend platform.

## Features

- 🎨 Premium CRED-inspired design with glassmorphism
- 📊 Real-time evolution charts with Recharts
- ⚡ WebSocket integration for live updates
- 🔄 Smooth animations with Framer Motion
- 📱 Fully responsive design
- 🌙 Dark theme optimized

## Tech Stack

- **Next.js 14** - React framework with App Router
- **TypeScript** - Type safety
- **Tailwind CSS** - Utility-first styling
- **Framer Motion** - Smooth animations
- **Recharts** - Data visualization
- **TanStack Query** - Server state management
- **Zustand** - Client state management
- **Socket.io** - Real-time updates

## Getting Started

```bash
# Install dependencies
npm install

# Run development server
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

## Environment Variables

Create a `.env.local` file:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=http://localhost:8000
```

## Build for Production

```bash
npm run build
npm start
```

## Design System

### Colors
- **Neon Blue**: `#00F0FF` - Primary actions
- **Neon Purple**: `#A855F7` - Secondary
- **Neon Pink**: `#EC4899` - Accents
- **Dark Background**: `#0a0a0b` - Main bg

### Components
- Glassmorphic cards with backdrop blur
- Gradient text and buttons
- Animated progress bars
- Real-time updating charts
- Smooth page transitions

---

Built with ❤️ inspired by CRED's premium design

