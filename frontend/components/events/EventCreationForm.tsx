'use client';

import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { EventTypeConfig, GeneratedAgent, EVENT_TYPES, generateAgentsForEvent, validateEventConfiguration, AgentType, AGENT_TEMPLATES } from '../../lib/eventTypes';

interface EventCreationFormProps {
  onEventCreate?: (eventConfig: any) => void;
  onCancel?: () => void;
}

export default function EventCreationForm({ onEventCreate, onCancel }: EventCreationFormProps) {
  const [currentStep, setCurrentStep] = useState<'type' | 'details' | 'agents' | 'review'>('type');
  const [selectedEventType, setSelectedEventType] = useState<EventTypeConfig | null>(null);
  const [eventDetails, setEventDetails] = useState({
    eventName: '',
    participantCount: 100,
    duration: '',
    startDate: '',
    endDate: '',
    venue: '',
    description: ''
  });
  const [agentCustomizations, setAgentCustomizations] = useState<Partial<Record<AgentType, Record<string, any>>>>({});
  const [generatedAgents, setGeneratedAgents] = useState<GeneratedAgent[]>([]);
  const [validationErrors, setValidationErrors] = useState<string[]>([]);

  useEffect(() => {
    if (selectedEventType) {
      // Initialize customizations with default values
      const initialCustomizations: Record<AgentType, Record<string, any>> = {} as any;
      
      Object.entries(selectedEventType.customizations).forEach(([agentType, customizations]) => {
        initialCustomizations[agentType as AgentType] = {};
        customizations.forEach(custom => {
          initialCustomizations[agentType as AgentType][custom.parameter] = custom.defaultValue;
        });
      });
      
      setAgentCustomizations(initialCustomizations);
      
      // Generate initial agents
      const agents = generateAgentsForEvent(selectedEventType, initialCustomizations);
      setGeneratedAgents(agents);
    }
  }, [selectedEventType]);

  const handleEventTypeSelect = (eventType: EventTypeConfig) => {
    setSelectedEventType(eventType);
    setCurrentStep('details');
  };

  const handleDetailsSubmit = () => {
    setCurrentStep('agents');
  };

  const handleCustomizationChange = (agentType: AgentType, parameter: string, value: any) => {
    const newCustomizations = { ...agentCustomizations };
    if (!newCustomizations[agentType]) {
      newCustomizations[agentType] = {};
    }
    newCustomizations[agentType][parameter] = value;
    setAgentCustomizations(newCustomizations);
    
    // Regenerate agents with new customizations
    if (selectedEventType) {
      const agents = generateAgentsForEvent(selectedEventType, newCustomizations);
      setGeneratedAgents(agents);
    }
  };

  const handleEventCreate = () => {
    if (!selectedEventType) return;
    
    const eventConfig = {
      eventType: selectedEventType,
      agents: generatedAgents,
      customizations: agentCustomizations,
      metadata: {
        eventName: eventDetails.eventName,
        participantCount: eventDetails.participantCount,
        duration: eventDetails.duration,
        complexity: selectedEventType.complexity,
        riskLevel: selectedEventType.riskProfile
      }
    };
    
    const validation = validateEventConfiguration(eventConfig);
    
    if (!validation.valid) {
      setValidationErrors(validation.errors);
      return;
    }
    
    setValidationErrors([]);
    onEventCreate?.(eventConfig);
  };

  const renderEventTypeSelection = () => (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      className="space-y-6"
    >
      <h2 className="text-h1 text-text-primary mb-6">Select Event Type</h2>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {EVENT_TYPES.map((eventType, index) => (
          <motion.div
            key={eventType.id}
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.3, delay: index * 0.1 }}
            onClick={() => handleEventTypeSelect(eventType)}
            className="glass-panel rounded-xl p-6 cursor-pointer transition-all duration-300 hover:transform hover:-translate-y-2 hover:border-agent-scheduler"
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
          >
            <div className="flex items-start space-x-4">
              <div className="text-3xl">{eventType.icon}</div>
              <div className="flex-1">
                <h3 className="text-h2 text-text-primary mb-2">{eventType.name}</h3>
                <p className="text-body text-text-secondary mb-4">{eventType.description}</p>
                
                <div className="flex flex-wrap gap-2 mb-4">
                  <span className="text-xs px-2 py-1 bg-bg-elevated rounded text-text-muted">
                    {eventType.complexity}
                  </span>
                  <span className="text-xs px-2 py-1 bg-bg-elevated rounded text-text-muted">
                    {eventType.riskProfile} risk
                  </span>
                  <span className="text-xs px-2 py-1 bg-bg-elevated rounded text-text-muted">
                    {eventType.participantRange}
                  </span>
                </div>
                
                <div className="space-y-1">
                  <div className="text-xs text-text-muted">Required Agents:</div>
                  <div className="flex flex-wrap gap-1">
                    {eventType.requiredAgents.map(agentType => (
                      <span
                        key={agentType}
                        className="text-xs px-2 py-1 rounded"
                        style={{ backgroundColor: `${AGENT_TEMPLATES[agentType].color}20`, color: AGENT_TEMPLATES[agentType].color }}
                      >
                        {AGENT_TEMPLATES[agentType].icon} {AGENT_TEMPLATES[agentType].baseName}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </motion.div>
        ))}
      </div>
    </motion.div>
  );

  const renderEventDetails = () => (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      className="space-y-6"
    >
      <h2 className="text-h1 text-text-primary mb-6">Event Details</h2>
      
      <div className="glass-panel rounded-xl p-6 space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <label className="block text-label text-text-muted mb-2">Event Name *</label>
            <input
              type="text"
              value={eventDetails.eventName}
              onChange={(e) => setEventDetails({ ...eventDetails, eventName: e.target.value })}
              className="w-full p-3 bg-bg-elevated border border-border-dim rounded text-text-primary focus:border-agent-scheduler focus:outline-none transition-colors"
              placeholder="Enter event name"
            />
          </div>
          
          <div>
            <label className="block text-label text-text-muted mb-2">Expected Participants</label>
            <input
              type="number"
              value={eventDetails.participantCount}
              onChange={(e) => setEventDetails({ ...eventDetails, participantCount: parseInt(e.target.value) || 0 })}
              className="w-full p-3 bg-bg-elevated border border-border-dim rounded text-text-primary focus:border-agent-scheduler focus:outline-none transition-colors"
              min="1"
              max="10000"
            />
          </div>
          
          <div>
            <label className="block text-label text-text-muted mb-2">Start Date & Time</label>
            <input
              type="datetime-local"
              value={eventDetails.startDate}
              onChange={(e) => setEventDetails({ ...eventDetails, startDate: e.target.value })}
              className="w-full p-3 bg-bg-elevated border border-border-dim rounded text-text-primary focus:border-agent-scheduler focus:outline-none transition-colors"
            />
          </div>
          
          <div>
            <label className="block text-label text-text-muted mb-2">End Date & Time</label>
            <input
              type="datetime-local"
              value={eventDetails.endDate}
              onChange={(e) => setEventDetails({ ...eventDetails, endDate: e.target.value })}
              className="w-full p-3 bg-bg-elevated border border-border-dim rounded text-text-primary focus:border-agent-scheduler focus:outline-none transition-colors"
            />
          </div>
        </div>
        
        <div>
          <label className="block text-label text-text-muted mb-2">Venue</label>
          <input
            type="text"
            value={eventDetails.venue}
            onChange={(e) => setEventDetails({ ...eventDetails, venue: e.target.value })}
            className="w-full p-3 bg-bg-elevated border border-border-dim rounded text-text-primary focus:border-agent-scheduler focus:outline-none transition-colors"
            placeholder="Event venue or location"
          />
        </div>
        
        <div>
          <label className="block text-label text-text-muted mb-2">Description</label>
          <textarea
            value={eventDetails.description}
            onChange={(e) => setEventDetails({ ...eventDetails, description: e.target.value })}
            className="w-full p-3 bg-bg-elevated border border-border-dim rounded text-text-primary focus:border-agent-scheduler focus:outline-none transition-colors h-32 resize-none"
            placeholder="Event description and objectives"
          />
        </div>
      </div>
      
      <div className="flex justify-between">
        <button
          onClick={() => setCurrentStep('type')}
          className="px-6 py-3 border border-border-dim text-text-secondary rounded-lg hover:text-text-primary hover:border-border-accent transition-all"
        >
          Back
        </button>
        <button
          onClick={handleDetailsSubmit}
          disabled={!eventDetails.eventName}
          className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
        >
          Continue to Agent Configuration
        </button>
      </div>
    </motion.div>
  );

  const renderAgentCustomization = () => {
    if (!selectedEventType) return null;
    
    return (
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, y: -20 }}
        className="space-y-6"
      >
        <h2 className="text-h1 text-text-primary mb-6">Agent Configuration</h2>
        
        <div className="space-y-6">
          {Object.entries(selectedEventType.customizations).map(([agentType, customizations]) => {
            const template = AGENT_TEMPLATES[agentType as AgentType];
            const isOptional = selectedEventType.optionalAgents.includes(agentType as AgentType);
            const isEnabled = isOptional ? Object.values(agentCustomizations[agentType as AgentType] || {}).some(v => 
              typeof v === 'boolean' ? v : v !== undefined && v !== ''
            ) : true;
            
            return (
              <div key={agentType} className="glass-panel rounded-xl p-6">
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center space-x-3">
                    <div
                      className="w-10 h-10 rounded-lg flex items-center justify-center text-lg"
                      style={{ backgroundColor: `${template.color}20` }}
                    >
                      {template.icon}
                    </div>
                    <div>
                      <h3 className="text-h2 text-text-primary">{template.baseName}</h3>
                      <p className="text-body text-text-secondary text-sm">
                        {isOptional ? 'Optional' : 'Required'} • {template.capabilities.length} capabilities
                      </p>
                    </div>
                  </div>
                  
                  {isOptional && (
                    <button
                      onClick={() => {
                        if (isEnabled) {
                          // Disable this optional agent
                          const newCustomizations = { ...agentCustomizations };
                          delete newCustomizations[agentType as AgentType];
                          setAgentCustomizations(newCustomizations);
                        } else {
                          // Enable with defaults
                          const defaults: Record<string, any> = {};
                          customizations.forEach(custom => {
                            defaults[custom.parameter] = custom.defaultValue;
                          });
                          handleCustomizationChange(agentType as AgentType, '_enable', defaults);
                        }
                      }}
                      className={`px-4 py-2 rounded-lg border transition-all ${
                        isEnabled 
                          ? 'border-agent-scheduler text-agent-scheduler bg-agent-scheduler/10' 
                          : 'border-border-dim text-text-muted hover:border-border-accent'
                      }`}
                    >
                      {isEnabled ? 'Enabled' : 'Enable'}
                    </button>
                  )}
                </div>
                
                <AnimatePresence>
                  {isEnabled && (
                    <motion.div
                      initial={{ opacity: 0, height: 0 }}
                      animate={{ opacity: 1, height: 'auto' }}
                      exit={{ opacity: 0, height: 0 }}
                      className="space-y-4"
                    >
                      {customizations.map(customization => (
                        <div key={customization.parameter} className="grid grid-cols-1 md:grid-cols-2 gap-4">
                          <div>
                            <label className="block text-label text-text-muted mb-2">
                              {customization.parameter.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
                            </label>
                            <p className="text-xs text-text-muted mb-2">{customization.description}</p>
                            <p className="text-xs text-agent-scheduler mb-2">Impact: {customization.impact}</p>
                          </div>
                          
                          <div>
                            {customization.type === 'boolean' && (
                              <label className="flex items-center space-x-2 cursor-pointer">
                                <input
                                  type="checkbox"
                                  checked={agentCustomizations[agentType as AgentType]?.[customization.parameter] || false}
                                  onChange={(e) => handleCustomizationChange(agentType as AgentType, customization.parameter, e.target.checked)}
                                  className="w-4 h-4 text-agent-scheduler bg-bg-elevated border-border-dim rounded focus:ring-agent-scheduler focus:ring-2"
                                />
                                <span className="text-sm text-text-primary">
                                  {agentCustomizations[agentType as AgentType]?.[customization.parameter] ? 'Enabled' : 'Disabled'}
                                </span>
                              </label>
                            )}
                            
                            {customization.type === 'number' && (
                              <input
                                type="number"
                                value={agentCustomizations[agentType as AgentType]?.[customization.parameter] || customization.defaultValue}
                                onChange={(e) => handleCustomizationChange(agentType as AgentType, customization.parameter, parseInt(e.target.value))}
                                className="w-full p-2 bg-bg-elevated border border-border-dim rounded text-text-primary focus:border-agent-scheduler focus:outline-none transition-colors"
                                min={customization.min}
                                max={customization.max}
                              />
                            )}
                            
                            {customization.type === 'string' && customization.options && (
                              <select
                                value={agentCustomizations[agentType as AgentType]?.[customization.parameter] || customization.defaultValue}
                                onChange={(e) => handleCustomizationChange(agentType as AgentType, customization.parameter, e.target.value)}
                                className="w-full p-2 bg-bg-elevated border border-border-dim rounded text-text-primary focus:border-agent-scheduler focus:outline-none transition-colors"
                              >
                                {customization.options.map(option => (
                                  <option key={option} value={option}>{option}</option>
                                ))}
                              </select>
                            )}
                            
                            {customization.type === 'string' && !customization.options && (
                              <input
                                type="text"
                                value={agentCustomizations[agentType as AgentType]?.[customization.parameter] || customization.defaultValue}
                                onChange={(e) => handleCustomizationChange(agentType as AgentType, customization.parameter, e.target.value)}
                                className="w-full p-2 bg-bg-elevated border border-border-dim rounded text-text-primary focus:border-agent-scheduler focus:outline-none transition-colors"
                              />
                            )}
                            
                            {customization.type === 'array' && (
                              <div className="space-y-2">
                                {customization.options?.map(option => (
                                  <label key={option} className="flex items-center space-x-2 cursor-pointer">
                                    <input
                                      type="checkbox"
                                      checked={(agentCustomizations[agentType as AgentType]?.[customization.parameter] || []).includes(option)}
                                      onChange={(e) => {
                                        const current = agentCustomizations[agentType as AgentType]?.[customization.parameter] || [];
                                        const updated = e.target.checked 
                                          ? [...current, option]
                                          : current.filter((item: string) => item !== option);
                                        handleCustomizationChange(agentType as AgentType, customization.parameter, updated);
                                      }}
                                      className="w-4 h-4 text-agent-scheduler bg-bg-elevated border-border-dim rounded focus:ring-agent-scheduler focus:ring-2"
                                    />
                                    <span className="text-sm text-text-primary">{option}</span>
                                  </label>
                                ))}
                              </div>
                            )}
                          </div>
                        </div>
                      ))}
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>
            );
          })}
        </div>
        
        {/* Generated Agents Preview */}
        <div className="glass-panel rounded-xl p-6">
          <h3 className="text-h2 text-text-primary mb-4">Generated Agents ({generatedAgents.length})</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {generatedAgents.map(agent => (
              <div
                key={agent.type}
                className="p-4 bg-bg-elevated rounded-lg border border-border-dim"
                style={{ borderLeftColor: agent.color, borderLeftWidth: '3px' }}
              >
                <div className="flex items-center space-x-2 mb-2">
                  <div
                    className="w-6 h-6 rounded flex items-center justify-center text-xs"
                    style={{ backgroundColor: `${agent.color}20`, color: agent.color }}
                  >
                    {AGENT_TEMPLATES[agent.type].icon}
                  </div>
                  <span className="font-display text-sm text-text-primary">{agent.name}</span>
                </div>
                <div className="text-xs text-text-muted">
                  {agent.capabilities.slice(0, 2).join(', ')}
                  {agent.capabilities.length > 2 && '...'}
                </div>
              </div>
            ))}
          </div>
        </div>
        
        <div className="flex justify-between">
          <button
            onClick={() => setCurrentStep('details')}
            className="px-6 py-3 border border-border-dim text-text-secondary rounded-lg hover:text-text-primary hover:border-border-accent transition-all"
          >
            Back
          </button>
          <button
            onClick={() => setCurrentStep('review')}
            className="btn-primary"
          >
            Review Configuration
          </button>
        </div>
      </motion.div>
    );
  };

  const renderReview = () => (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      className="space-y-6"
    >
      <h2 className="text-h1 text-text-primary mb-6">Review Event Configuration</h2>
      
      {validationErrors.length > 0 && (
        <div className="glass-panel rounded-xl p-4 border-l-4 border-status-error">
          <h3 className="text-h2 text-status-error mb-2">Validation Errors</h3>
          <ul className="list-disc list-inside text-sm text-status-error">
            {validationErrors.map((error, index) => (
              <li key={index}>{error}</li>
            ))}
          </ul>
        </div>
      )}
      
      <div className="glass-panel rounded-xl p-6 space-y-6">
        <div>
          <h3 className="text-h2 text-text-primary mb-4">Event Summary</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <span className="text-label text-text-muted">Event Type:</span>
              <p className="text-text-primary">{selectedEventType?.name}</p>
            </div>
            <div>
              <span className="text-label text-text-muted">Event Name:</span>
              <p className="text-text-primary">{eventDetails.eventName}</p>
            </div>
            <div>
              <span className="text-label text-text-muted">Participants:</span>
              <p className="text-text-primary">{eventDetails.participantCount}</p>
            </div>
            <div>
              <span className="text-label text-text-muted">Duration:</span>
              <p className="text-text-primary">{eventDetails.duration || 'Not specified'}</p>
            </div>
            <div>
              <span className="text-label text-text-muted">Complexity:</span>
              <p className="text-text-primary">{selectedEventType?.complexity}</p>
            </div>
            <div>
              <span className="text-label text-text-muted">Risk Level:</span>
              <p className="text-text-primary">{selectedEventType?.riskProfile}</p>
            </div>
          </div>
        </div>
        
        <div>
          <h3 className="text-h2 text-text-primary mb-4">Agent Configuration</h3>
          <div className="space-y-3">
            {generatedAgents.map(agent => (
              <div key={agent.type} className="flex items-center justify-between p-3 bg-bg-elevated rounded-lg">
                <div className="flex items-center space-x-3">
                  <div
                    className="w-8 h-8 rounded flex items-center justify-center"
                    style={{ backgroundColor: `${agent.color}20`, color: agent.color }}
                  >
                    {AGENT_TEMPLATES[agent.type].icon}
                  </div>
                  <div>
                    <div className="font-display text-sm text-text-primary">{agent.name}</div>
                    <div className="text-xs text-text-muted">
                      {Object.keys(agent.customizations).length} customizations applied
                    </div>
                  </div>
                </div>
                <div className="text-xs text-agent-scheduler">
                  {agent.capabilities.length} capabilities
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
      
      <div className="flex justify-between">
        <button
          onClick={() => setCurrentStep('agents')}
          className="px-6 py-3 border border-border-dim text-text-secondary rounded-lg hover:text-text-primary hover:border-border-accent transition-all"
        >
          Back
        </button>
        <div className="space-x-4">
          <button
            onClick={onCancel}
            className="px-6 py-3 border border-border-dim text-text-secondary rounded-lg hover:text-text-primary hover:border-border-accent transition-all"
          >
            Cancel
          </button>
          <button
            onClick={handleEventCreate}
            className="btn-primary"
          >
            Create Event & Initialize Swarm
          </button>
        </div>
      </div>
    </motion.div>
  );

  return (
    <div className="min-h-screen bg-bg-base p-6">
      <div className="max-w-4xl mx-auto">
        <AnimatePresence mode="wait">
          {currentStep === 'type' && renderEventTypeSelection()}
          {currentStep === 'details' && renderEventDetails()}
          {currentStep === 'agents' && renderAgentCustomization()}
          {currentStep === 'review' && renderReview()}
        </AnimatePresence>
      </div>
    </div>
  );
}
