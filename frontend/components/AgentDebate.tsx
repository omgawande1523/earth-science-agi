import React from 'react'
import { Droplet, Compass, Thermometer, Radio, Eye, AlertTriangle } from 'lucide-react'

interface DebateMessage {
  round: number
  agent: string
  domain: string
  argument: string
}

interface AgentDebateProps {
  debate?: DebateMessage[]
}

export default function AgentDebate({ debate = [] }: AgentDebateProps) {
  const getDomainStyles = (domain: string) => {
    switch (domain) {
      case 'Geology':
        return {
          bg: 'bg-amber-950/20 border-amber-800/40 text-amber-300',
          icon: <Compass className="w-4 h-4 text-amber-400" />
        }
      case 'Hydrology':
        return {
          bg: 'bg-blue-950/20 border-blue-800/40 text-blue-300',
          icon: <Droplet className="w-4 h-4 text-blue-400" />
        }
      case 'Climate':
        return {
          bg: 'bg-rose-950/20 border-rose-800/40 text-rose-300',
          icon: <Thermometer className="w-4 h-4 text-rose-400" />
        }
      case 'Geophysics':
        return {
          bg: 'bg-indigo-950/20 border-indigo-800/40 text-indigo-300',
          icon: <Radio className="w-4 h-4 text-indigo-400" />
        }
      case 'Skeptic':
        return {
          bg: 'bg-yellow-950/20 border-yellow-800/40 text-yellow-300',
          icon: <Eye className="w-4 h-4 text-yellow-400" />
        }
      case 'Uncertainty':
        return {
          bg: 'bg-purple-950/20 border-purple-800/40 text-purple-300',
          icon: <AlertTriangle className="w-4 h-4 text-purple-400" />
        }
      default:
        return {
          bg: 'bg-slate-800/20 border-slate-700/40 text-slate-300',
          icon: null
        }
    }
  }

  return (
    <div className="space-y-4 max-h-[500px] overflow-y-auto pr-2">
      {debate.length === 0 ? (
        <div className="text-center py-12 text-slate-500 border border-dashed border-slate-800 rounded-xl">
          Start execution to watch the agents analyze and debate parameters.
        </div>
      ) : (
        debate.map((msg, idx) => {
          const styles = getDomainStyles(msg.domain)
          return (
            <div 
              key={idx} 
              className={`p-4 border rounded-xl backdrop-blur-sm transition-all hover:scale-[1.01] ${styles.bg}`}
            >
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-2">
                  {styles.icon}
                  <span className="font-bold text-sm">{msg.agent}</span>
                  <span className="text-[10px] uppercase tracking-wider px-2 py-0.5 bg-slate-900 border border-slate-800 rounded text-slate-400">
                    {msg.domain}
                  </span>
                </div>
                <div className="text-[10px] font-mono text-slate-500">
                  Round {msg.round}
                </div>
              </div>
              <p className="text-xs leading-relaxed text-slate-300">{msg.argument}</p>
            </div>
          )
        })
      )}
    </div>
  )
}
