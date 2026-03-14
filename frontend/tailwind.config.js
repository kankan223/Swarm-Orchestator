/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: 'class',
  content: [
    './pages/**/*.{js,ts,jsx,tsx}',
    './components/**/*.{js,ts,jsx,tsx}',
    './app/**/*.{js,ts,jsx,tsx}',
  ],
  theme: {
    extend: {
      colors: {
        // Agent identity colors
        'agent-scheduler': '#00E5FF',
        'agent-email': '#A855F7',
        'agent-social': '#3B82F6',
        'agent-volunteer': '#10B981',
        'agent-risk': '#F59E0B',
        'agent-analytics': '#F472B6',
        // Background layers
        'bg-void': '#060912',
        'bg-base': '#0A0E17',
        'bg-surface': '#0F1623',
        'bg-elevated': '#151D2E',
        'bg-overlay': '#1A2336',
        // Borders
        'border-subtle': '#1C2537',
        'border-dim': '#243044',
        'border-accent': '#2A3F5F',
        // Status
        'status-success': '#00FFA3',
        'status-warning': '#FFB020',
        'status-error': '#FF4D4D',
        'status-idle': '#374151',
        'status-waiting': '#F59E0B',
        // Text
        'text-primary': '#F0F4FF',
        'text-secondary': '#8B9AB8',
        'text-muted': '#4B5A72',
        'text-accent': '#00E5FF',
        'text-code': '#7DD3FC',
      },
      fontFamily: {
        display: ['Syne', 'sans-serif'],
        body: ['DM Sans', 'sans-serif'],
        mono: ['Fira Code', 'monospace'],
      },
      animation: {
        'node-heartbeat': 'node-heartbeat 2s ease-in-out infinite',
        'approval-glow': 'approval-glow 2s ease-in-out infinite',
        'log-enter': 'log-enter 300ms cubic-bezier(0.16,1,0.3,1)',
        'ripple-out': 'ripple-out 600ms ease-out forwards',
        'conflict-flash': 'conflict-flash 500ms ease-in-out 3',
        'swarm-boot': 'swarm-boot 1200ms cubic-bezier(0.16,1,0.3,1)',
        // Enhanced animations
        'slide-in-right': 'slide-in-right 0.3s ease-out',
        'slide-in-left': 'slide-in-left 0.3s ease-out',
        'fade-in': 'fade-in 0.5s ease-out',
        'scale-in': 'scale-in 0.2s ease-out',
        'pulse-glow': 'pulse-glow 2s ease-in-out infinite',
        'rotate-slow': 'rotate-slow 20s linear infinite',
        'bounce-in': 'bounce-in 0.6s cubic-bezier(0.68, -0.55, 0.265, 1.55)',
        'shimmer': 'shimmer 2s linear infinite',
      },
      keyframes: {
        'node-heartbeat': {
          '0%, 100%': { transform: 'scale(1)', opacity: '1' },
          '50%': { transform: 'scale(1.08)', opacity: '0.85' },
        },
        'approval-glow': {
          '0%, 100%': { boxShadow: '0 0 10px rgba(255,176,32,0.3)' },
          '50%': { boxShadow: '0 0 30px rgba(255,176,32,0.7), 0 0 60px rgba(255,176,32,0.3)' },
        },
        'log-enter': {
          '0%': { transform: 'translateX(-12px)', opacity: '0' },
          '100%': { transform: 'translateX(0)', opacity: '1' },
        },
        'ripple-out': {
          '0%': { transform: 'scale(0.8)', opacity: '0.8' },
          '100%': { transform: 'scale(2.5)', opacity: '0' },
        },
        'conflict-flash': {
          '0%, 100%': { borderColor: '#243044' },
          '25%, 75%': { borderColor: '#FF4D4D' },
        },
        'swarm-boot': {
          '0%': { opacity: '0', transform: 'scale(0.95)', filter: 'blur(8px)' },
          '60%': { filter: 'blur(0)' },
          '100%': { opacity: '1', transform: 'scale(1)' },
        },
        'slide-in-right': {
          '0%': { transform: 'translateX(100%)', opacity: '0' },
          '100%': { transform: 'translateX(0)', opacity: '1' },
        },
        'slide-in-left': {
          '0%': { transform: 'translateX(-100%)', opacity: '0' },
          '100%': { transform: 'translateX(0)', opacity: '1' },
        },
        'fade-in': {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        'scale-in': {
          '0%': { transform: 'scale(0.8)', opacity: '0' },
          '100%': { transform: 'scale(1)', opacity: '1' },
        },
        'pulse-glow': {
          '0%, 100%': { boxShadow: '0 0 20px rgba(0,229,255,0.7)' },
          '50%': { boxShadow: '0 0 40px rgba(0,229,255,0.9), 0 0 60px rgba(0,229,255,0.4)' },
        },
        'rotate-slow': {
          '0%': { transform: 'rotate(0deg)' },
          '100%': { transform: 'rotate(360deg)' },
        },
        'bounce-in': {
          '0%': { transform: 'scale(0.3)', opacity: '0' },
          '50%': { transform: 'scale(1.05)' },
          '75%': { transform: 'scale(0.95)' },
          '100%': { transform: 'scale(1)', opacity: '1' },
        },
        'shimmer': {
          '0%': { backgroundPosition: '-200% 0' },
          '100%': { backgroundPosition: '200% 0' },
        },
      },
      boxShadow: {
        'glow-cyan': '0 0 20px rgba(0,229,255,0.35), 0 0 60px rgba(0,229,255,0.15)',
        'glow-violet': '0 0 20px rgba(138,43,226,0.35), 0 0 60px rgba(138,43,226,0.15)',
        'glow-success': '0 0 20px rgba(0,255,163,0.35)',
        'glow-warning': '0 0 20px rgba(255,176,32,0.35)',
        'glow-error': '0 0 20px rgba(255,77,77,0.35)',
      },
      backdropBlur: {
        'xs': '2px',
        'sm': '4px',
        'md': '8px',
        'lg': '16px',
        'xl': '24px',
      },
      fontSize: {
        'hero': ['4rem', { lineHeight: '1.1', letterSpacing: '-0.02em' }],
        'h1': ['3rem', { lineHeight: '1.2', letterSpacing: '-0.01em' }],
        'h2': ['2rem', { lineHeight: '1.3' }],
        'h3': ['1.5rem', { lineHeight: '1.4' }],
        'h4': ['1.25rem', { lineHeight: '1.5' }],
        'label': ['0.875rem', { lineHeight: '1.5', letterSpacing: '0.05em' }],
        'body': ['1rem', { lineHeight: '1.6' }],
        'small': ['0.875rem', { lineHeight: '1.5' }],
      },
      borderRadius: {
        'none': '0',
        'sm': '0.125rem',
        'default': '0.25rem',
        'md': '0.375rem',
        'lg': '0.5rem',
        'xl': '0.75rem',
        'full': '9999px',
      },
      spacing: {
        '1': '0.25rem',
        '2': '0.5rem',
        '3': '0.75rem',
        '4': '1rem',
        '5': '1.25rem',
        '6': '1.5rem',
        '8': '2rem',
        '10': '2.5rem',
        '12': '3rem',
        '16': '4rem',
        '20': '5rem',
        '24': '6rem',
        '32': '8rem',
        '40': '10rem',
        '48': '12rem',
        '56': '14rem',
        '64': '16rem',
      },
      screens: {
        'xs': '475px',
        'sm': '640px',
        'md': '768px',
        'lg': '1024px',
        'xl': '1280px',
        '2xl': '1536px',
      },
      maxWidth: {
        'xs': '20rem',
        'sm': '24rem',
        'md': '28rem',
        'lg': '32rem',
        'xl': '36rem',
        '2xl': '42rem',
      },
    },
  },
  plugins: [
    // Add any Tailwind plugins here
  ],
}
