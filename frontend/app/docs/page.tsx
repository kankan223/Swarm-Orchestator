'use client';

import React from 'react';

export default function DocsPage() {
  return (
    <main className="min-h-screen bg-bg-base">
      <section className="py-20 px-6">
        <div className="max-w-4xl mx-auto">
          <div className="text-center mb-12">
            <h1 className="font-display text-4xl font-bold text-text-primary mb-6">
              Developer API
            </h1>
            <p className="text-body text-lg text-text-secondary max-w-3xl mx-auto mb-8">
              Complete API documentation for the Event Logistics Swarm platform.
            </p>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            <div className="feature-card rounded-2xl p-8">
              <h2 className="text-h2 text-text-primary mb-4">Authentication</h2>
              <p className="text-body text-text-secondary">
                Secure API access with JWT tokens and agent authentication.
              </p>
            </div>
            
            <div className="feature-card rounded-2xl p-8">
              <h2 className="text-h2 text-text-primary mb-4">Endpoints</h2>
              <p className="text-body text-text-secondary">
                RESTful API endpoints for agent orchestration and event management.
              </p>
            </div>
            
            <div className="feature-card rounded-2xl p-8">
              <h2 className="text-h2 text-text-primary mb-4">WebSocket Events</h2>
              <p className="text-body text-text-secondary">
                Real-time event streaming for live swarm coordination.
              </p>
            </div>
            
            <div className="feature-card rounded-2xl p-8">
              <h2 className="text-h2 text-text-primary mb-4">Error Handling</h2>
              <p className="text-body text-text-secondary">
                Standardized error responses and status codes for robust integration.
              </p>
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}
