export default function LandingPage() {
  return (
    <main className="min-h-screen bg-bg-base">
      {/* Hero Section */}
      <section className="relative flex min-h-screen flex-col items-center justify-center overflow-hidden">
        {/* Background Grid */}
        <div className="absolute inset-0 bg-grid opacity-50" />
        
        {/* Content */}
        <div className="relative z-10 text-center px-4">
          <p className="font-mono text-sm text-text-accent mb-4 tracking-widest">
            MULTI-AGENT AI ORCHESTRATION PLATFORM
          </p>
          <h1 className="font-display text-5xl md:text-7xl font-bold text-text-primary mb-6 tracking-tight">
            THE SWARM
            <br />
            INTELLIGENCE
            <br />
            NETWORK.
          </h1>
          <p className="font-body text-lg text-text-secondary max-w-2xl mx-auto mb-8">
            Automate the entire operational lifecycle of large-scale technical events.
            Eight specialized AI agents, one unified command center.
          </p>
          <div className="flex gap-4 justify-center">
            <a
              href="/dashboard"
              className="font-display text-sm font-semibold tracking-wider uppercase px-8 py-4 bg-agent-scheduler text-bg-void rounded-md hover:shadow-glow-cyan transition-all"
            >
              Initialize Swarm
            </a>
            <a
              href="/docs"
              className="font-display text-sm font-semibold tracking-wider uppercase px-8 py-4 border border-border-dim text-text-primary rounded-md hover:border-agent-scheduler transition-all"
            >
              Developer API
            </a>
          </div>
        </div>
      </section>
    </main>
  );
}
