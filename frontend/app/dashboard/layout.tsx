export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="min-h-screen bg-bg-base">
      {/* Topbar */}
      <header className="fixed top-0 left-0 right-0 h-14 bg-bg-surface border-b border-border-dim flex items-center justify-between px-5 z-50">
        <div className="flex items-center gap-2">
          <span className="font-mono text-agent-scheduler font-semibold">ELS</span>
        </div>
        <div className="flex items-center gap-2 px-3 py-1 bg-agent-scheduler/10 border border-agent-scheduler/30 rounded-full">
          <span className="w-1.5 h-1.5 rounded-full bg-agent-scheduler animate-node-heartbeat" />
          <span className="font-mono text-xs text-agent-scheduler">SWARM ACTIVE</span>
        </div>
      </header>

      {/* Main content */}
      <main className="pt-14 min-h-screen">
        {children}
      </main>
    </div>
  );
}
