import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        // Agent identity colors
        "agent-scheduler": "#00E5FF",
        "agent-email": "#A855F7",
        "agent-social": "#3B82F6",
        "agent-volunteer": "#10B981",
        "agent-risk": "#F59E0B",
        "agent-analytics": "#F472B6",
        // Background layers
        "bg-void": "#060912",
        "bg-base": "#0A0E17",
        "bg-surface": "#0F1623",
        "bg-elevated": "#151D2E",
        "bg-overlay": "#1A2336",
        // Borders
        "border-subtle": "#1C2537",
        "border-dim": "#243044",
        "border-accent": "#2A3F5F",
        // Status
        "status-success": "#00FFA3",
        "status-warning": "#FFB020",
        "status-error": "#FF4D4D",
        "status-idle": "#374151",
        "status-waiting": "#F59E0B",
        // Text
        "text-primary": "#F0F4FF",
        "text-secondary": "#8B9AB8",
        "text-muted": "#4B5A72",
        "text-accent": "#00E5FF",
        "text-code": "#7DD3FC",
      },
      fontFamily: {
        display: ["Syne", "sans-serif"],
        body: ["DM Sans", "sans-serif"],
        mono: ["Fira Code", "monospace"],
      },
      animation: {
        "node-heartbeat": "node-heartbeat 2s ease-in-out infinite",
        "approval-glow": "approval-glow 2s ease-in-out infinite",
        "log-enter": "log-enter 300ms cubic-bezier(0.16,1,0.3,1)",
        "ripple-out": "ripple-out 600ms ease-out forwards",
        "conflict-flash": "conflict-flash 500ms ease-in-out 3",
        "swarm-boot": "swarm-boot 1200ms cubic-bezier(0.16,1,0.3,1)",
      },
      keyframes: {
        "node-heartbeat": {
          "0%, 100%": { transform: "scale(1)", opacity: "1" },
          "50%": { transform: "scale(1.08)", opacity: "0.85" },
        },
        "approval-glow": {
          "0%, 100%": { boxShadow: "0 0 10px rgba(255,176,32,0.3)" },
          "50%": { boxShadow: "0 0 30px rgba(255,176,32,0.7), 0 0 60px rgba(255,176,32,0.3)" },
        },
        "log-enter": {
          "0%": { transform: "translateX(-12px)", opacity: "0" },
          "100%": { transform: "translateX(0)", opacity: "1" },
        },
        "ripple-out": {
          "0%": { transform: "scale(0.8)", opacity: "0.8" },
          "100%": { transform: "scale(2.5)", opacity: "0" },
        },
        "conflict-flash": {
          "0%, 100%": { borderColor: "#243044" },
          "25%, 75%": { borderColor: "#FF4D4D" },
        },
        "swarm-boot": {
          "0%": { opacity: "0", transform: "scale(0.95)", filter: "blur(8px)" },
          "60%": { filter: "blur(0)" },
          "100%": { opacity: "1", transform: "scale(1)" },
        },
      },
      boxShadow: {
        "glow-cyan": "0 0 20px rgba(0,229,255,0.35), 0 0 60px rgba(0,229,255,0.15)",
        "glow-violet": "0 0 20px rgba(138,43,226,0.35), 0 0 60px rgba(138,43,226,0.15)",
        "glow-success": "0 0 20px rgba(0,255,163,0.35)",
        "glow-warning": "0 0 20px rgba(255,176,32,0.35)",
        "glow-error": "0 0 20px rgba(255,77,77,0.35)",
      },
    },
  },
  plugins: [],
};

export default config;
