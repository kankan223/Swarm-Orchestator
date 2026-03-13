/**
 * ApprovalQueue Component - Neural Cartography Design
 * Handles human-in-the-loop approval for Email and Social Media agents
 */

'use client';

import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Check, X, Clock, Mail, Share2, AlertCircle, Eye, Loader2 } from 'lucide-react';

interface ApprovalItem {
  id: string;
  agentId: string;  // Changed from agent_id to match API
  actionType: string;  // Changed from action_type to match API
  payload: {
    subject?: string;
    recipient_preview?: string;
    preview?: string;
    platform?: string;
    post_type?: string;
    content_preview?: string;
    hashtags?: string[];
  };
  status: string;
  createdAt: string;  // Changed from created_at to match API
  reviewed_at?: string;
  decision?: string;
  reason?: string;
}

interface ApprovalQueueProps {
  eventId: string;
  onApprovalComplete?: (approvalId: string, decision: 'approve' | 'reject') => void;
}

export default function ApprovalQueue({ eventId, onApprovalComplete }: ApprovalQueueProps) {
  const [approvals, setApprovals] = useState<ApprovalItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [processing, setProcessing] = useState<string | null>(null);
  const [expandedItem, setExpandedItem] = useState<string | null>(null);

  // Poll for approvals every 2 seconds
  useEffect(() => {
    // Don't poll if no event ID is provided
    if (!eventId || eventId.trim() === '') {
      setLoading(false);
      return;
    }

    const fetchApprovals = async () => {
      try {
        const response = await fetch(`http://localhost:8000/api/approvals/${encodeURIComponent(eventId)}`);
        if (!response.ok) {
          if (response.status === 404) {
            // Return empty approvals for events that don't exist yet
            setApprovals([]);
            setError(null);
          } else {
            throw new Error(`Failed to fetch approvals: ${response.status}`);
          }
          return;
        }
        const data = await response.json();
        setApprovals(data.approvals || []);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Unknown error');
      } finally {
        setLoading(false);
      }
    };

    fetchApprovals();
    const interval = setInterval(fetchApprovals, 2000);
    return () => clearInterval(interval);
  }, [eventId]);

  const handleApproval = async (approvalId: string, decision: 'approve' | 'reject') => {
    setProcessing(approvalId);
    
    try {
      const response = await fetch(`http://localhost:8000/api/approvals/${approvalId}/${decision}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          reason: decision === 'reject' ? 'Rejected by organizer' : 'Approved by organizer'
        })
      });

      if (!response.ok) {
        throw new Error(`Failed to ${decision} approval`);
      }

      // Update local state
      setApprovals(prev => prev.map(approval => 
        approval.id === approvalId 
          ? { ...approval, status: decision === 'approve' ? 'approved' : 'rejected', reviewed_at: new Date().toISOString() }
          : approval
      ));

      // Notify parent
      onApprovalComplete?.(approvalId, decision);
      
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setProcessing(null);
    }
  };

  const getAgentIcon = (agentId: string) => {
    switch (agentId) {
      case 'email':
        return <Mail className="w-4 h-4" />;
      case 'social':
        return <Share2 className="w-4 h-4" />;
      default:
        return <AlertCircle className="w-4 h-4" />;
    }
  };

  const getAgentColor = (agentId: string) => {
    switch (agentId) {
      case 'email':
        return 'text-purple-400 border-purple-400/30 bg-purple-400/10';
      case 'social':
        return 'text-blue-400 border-blue-400/30 bg-blue-400/10';
      default:
        return 'text-gray-400 border-gray-400/30 bg-gray-400/10';
    }
  };

  const pendingApprovals = approvals.filter(a => a.status === 'pending');

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="w-6 h-6 animate-spin text-cyan-400" />
      </div>
    );
  }

  if (!eventId) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <p className="text-sm text-secondary">Please select an event to view approvals</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-semibold text-primary">Approval Queue</h3>
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 bg-amber-400 rounded-full animate-pulse" />
          <span className="text-sm text-secondary">
            {pendingApprovals.length} pending
          </span>
        </div>
      </div>

      {/* Error Display */}
      {error && (
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="p-3 rounded-lg border border-red-400/30 bg-red-400/10 text-red-400 text-sm"
        >
          {error}
        </motion.div>
      )}

      {/* Approval Items */}
      <div className="space-y-3">
        <AnimatePresence>
          {pendingApprovals.length === 0 ? (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="text-center py-8 text-secondary"
            >
              <Check className="w-8 h-8 mx-auto mb-2 text-green-400" />
              <p>No pending approvals</p>
            </motion.div>
          ) : (
            pendingApprovals.map((approval) => (
              <motion.div
                key={approval.id}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 20 }}
                className={`p-4 rounded-lg border transition-all hover:border-cyan-400/50 ${
                  getAgentColor(approval.agentId)
                }`}
              >
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    {/* Agent Info */}
                    <div className="flex items-center gap-2 mb-2">
                      {getAgentIcon(approval.agentId)}
                      <span className="text-sm font-medium text-primary capitalize">
                        {approval.agentId} Agent
                      </span>
                      <span className="text-xs text-secondary">
                        {approval.actionType.replace('_', ' ')}
                      </span>
                    </div>

                    {/* Content Preview */}
                    <div className="space-y-1">
                      {approval.payload.subject && (
                        <div>
                          <span className="text-xs text-secondary">Subject:</span>
                          <p className="text-sm text-primary">{approval.payload.subject}</p>
                        </div>
                      )}
                      
                      {approval.payload.recipient_preview && (
                        <div>
                          <span className="text-xs text-secondary">Recipient:</span>
                          <p className="text-sm text-primary">{approval.payload.recipient_preview}</p>
                        </div>
                      )}
                      
                      {approval.payload.platform && (
                        <div>
                          <span className="text-xs text-secondary">Platform:</span>
                          <p className="text-sm text-primary capitalize">{approval.payload.platform}</p>
                        </div>
                      )}
                      
                      {approval.payload.post_type && (
                        <div>
                          <span className="text-xs text-secondary">Post Type:</span>
                          <p className="text-sm text-primary capitalize">{approval.payload.post_type}</p>
                        </div>
                      )}
                      
                      {(approval.payload.preview || approval.payload.content_preview) && (
                        <div>
                          <span className="text-xs text-secondary">Preview:</span>
                          <p className="text-sm text-secondary">
                            {approval.payload.preview || approval.payload.content_preview}
                          </p>
                        </div>
                      )}
                    </div>

                    {/* Timestamp */}
                    <div className="flex items-center gap-1 mt-2">
                      <Clock className="w-3 h-3 text-secondary" />
                      <span className="text-xs text-secondary">
                        {new Date(approval.createdAt).toLocaleTimeString()}
                      </span>
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="flex items-center gap-2 ml-4">
                    <button
                      onClick={() => setExpandedItem(expandedItem === approval.id ? null : approval.id)}
                      className="p-1 rounded hover:bg-cyan-400/20 transition-colors"
                    >
                      <Eye className="w-4 h-4 text-cyan-400" />
                    </button>
                    
                    <button
                      onClick={() => handleApproval(approval.id, 'reject')}
                      disabled={processing === approval.id}
                      className="p-2 rounded-lg border border-red-400/30 bg-red-400/10 text-red-400 hover:bg-red-400/20 transition-colors disabled:opacity-50"
                    >
                      {processing === approval.id ? (
                        <Loader2 className="w-4 h-4 animate-spin" />
                      ) : (
                        <X className="w-4 h-4" />
                      )}
                    </button>
                    
                    <button
                      onClick={() => handleApproval(approval.id, 'approve')}
                      disabled={processing === approval.id}
                      className="p-2 rounded-lg border border-green-400/30 bg-green-400/10 text-green-400 hover:bg-green-400/20 transition-colors disabled:opacity-50"
                    >
                      {processing === approval.id ? (
                        <Loader2 className="w-4 h-4 animate-spin" />
                      ) : (
                        <Check className="w-4 h-4" />
                      )}
                    </button>
                  </div>
                </div>

                {/* Expanded View */}
                <AnimatePresence>
                  {expandedItem === approval.id && (
                    <motion.div
                      initial={{ height: 0, opacity: 0 }}
                      animate={{ height: 'auto', opacity: 1 }}
                      exit={{ height: 0, opacity: 0 }}
                      className="mt-3 pt-3 border-t border-current/20"
                    >
                      <div className="text-sm space-y-2">
                        <div>
                          <span className="text-secondary">Full Payload:</span>
                          <pre className="mt-1 p-2 rounded bg-surface text-xs overflow-x-auto">
                            {JSON.stringify(approval.payload, null, 2)}
                          </pre>
                        </div>
                        
                        <div>
                          <span className="text-secondary">Created:</span>
                          <p className="text-primary">
                            {new Date(approval.createdAt).toLocaleString()}
                          </p>
                        </div>
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>
              </motion.div>
            ))
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}
