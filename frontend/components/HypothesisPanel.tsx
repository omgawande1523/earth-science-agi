import React from 'react'
import { Sparkles, HelpCircle, CheckCircle, MapPin, Tool, DollarSign, ShieldAlert } from 'lucide-react'

interface Evidence {
  source: string
  excerpt: string
}

interface Hypothesis {
  id?: number
  title: string
  description: string
  domain: string
  confidence_score: number
  supporting_evidence?: Evidence[]
  contradictory_evidence?: Evidence[]
  assumptions?: string[]
  experiments_needed?: string[]
  data_gaps?: string[]
  citations?: string[]
}

interface Experiment {
  id?: number
  title: string
  gps_targets?: Array<{ name: string; latitude: number; longitude: number }>
  equipment?: string[]
  sampling_frequency?: string
  budget_usd?: number
  risk_assessment?: Array<{ hazard: string; probability: string; impact: string; mitigation: string }>
}

interface HypothesisPanelProps {
  hypotheses?: Hypothesis[]
  experiments?: Experiment[]
}

export default function HypothesisPanel({ hypotheses = [], experiments = [] }: HypothesisPanelProps) {
  const getConfidenceColor = (score: number) => {
    if (score >= 0.75) return 'text-emerald-400 bg-emerald-950/40 border-emerald-800/40'
    if (score >= 0.5) return 'text-yellow-400 bg-yellow-950/40 border-yellow-800/40'
    return 'text-rose-400 bg-rose-950/40 border-rose-800/40'
  }

  return (
    <div className="space-y-6">
      {hypotheses.length === 0 ? (
        <div className="text-center py-12 text-slate-500 border border-dashed border-slate-800 rounded-xl text-sm">
          No generated hypotheses available yet. Run a research job to see results.
        </div>
      ) : (
        hypotheses.map((hyp, index) => {
          // Find matching experiment design
          const exp = experiments[index]
          return (
            <div key={hyp.id || index} className="bg-slate-900 border border-slate-850 p-6 rounded-xl space-y-4 transition-all hover:border-slate-750">
              {/* Header */}
              <div className="flex justify-between items-start gap-4">
                <div>
                  <div className="flex items-center gap-2 mb-1.5">
                    <span className="text-[10px] font-mono uppercase tracking-wider text-slate-400 px-2 py-0.5 bg-slate-950 border border-slate-850 rounded">
                      {hyp.domain}
                    </span>
                  </div>
                  <h3 className="text-base font-bold text-white flex items-center gap-2">
                    <Sparkles className="w-4 h-4 text-emerald-400" />
                    {hyp.title}
                  </h3>
                </div>
                <div className={`px-2.5 py-1 text-xs font-bold font-mono border rounded-lg ${getConfidenceColor(hyp.confidence_score)}`}>
                  Confidence: {Math.round(hyp.confidence_score * 100)}%
                </div>
              </div>

              {/* Description */}
              <p className="text-xs text-slate-300 leading-relaxed">{hyp.description}</p>

              {/* Citations & Evidence */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2 border-t border-slate-850">
                <div>
                  <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2 flex items-center gap-1.5">
                    <CheckCircle className="w-3.5 h-3.5 text-emerald-500" />
                    Evidence Summary
                  </h4>
                  <ul className="space-y-1.5 text-[11px] text-slate-400">
                    {hyp.supporting_evidence?.map((e, idx) => (
                      <li key={idx}>
                        <span className="font-semibold text-slate-300">{e.source}:</span> "{e.excerpt}"
                      </li>
                    ))}
                    {hyp.citations && (
                      <li className="mt-2 text-emerald-400 font-mono text-[10px]">
                        Literature Citations: {hyp.citations.join(', ')}
                      </li>
                    )}
                  </ul>
                </div>
                
                <div>
                  <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2 flex items-center gap-1.5">
                    <HelpCircle className="w-3.5 h-3.5 text-yellow-500" />
                    Assumptions & Gaps
                  </h4>
                  <ul className="list-disc list-inside space-y-1 text-[11px] text-slate-400">
                    {hyp.assumptions?.map((a, idx) => (
                      <li key={idx} className="truncate">{a}</li>
                    ))}
                  </ul>
                </div>
              </div>

              {/* Linked Experiment Design */}
              {exp && (
                <div className="bg-slate-950 border border-slate-850 p-4 rounded-lg mt-3 space-y-3">
                  <div className="flex items-center justify-between text-xs font-bold text-slate-200">
                    <span>Field Verification: {exp.title}</span>
                    <span className="flex items-center text-emerald-400 font-mono font-bold">
                      <DollarSign className="w-3.5 h-3.5" />
                      Budget: ${exp.budget_usd?.toLocaleString()} USD
                    </span>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-[11px] text-slate-400">
                    {/* Targets */}
                    <div>
                      <span className="text-[10px] uppercase font-semibold text-slate-500 block mb-1">GPS Sample Points</span>
                      <ul className="space-y-1">
                        {exp.gps_targets?.map((t, idx) => (
                          <li key={idx} className="flex items-center gap-1">
                            <MapPin className="w-3 h-3 text-rose-500 shrink-0" />
                            <span className="truncate">{t.name} ({t.latitude.toFixed(3)}, {t.longitude.toFixed(3)})</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                    {/* Equipment */}
                    <div>
                      <span className="text-[10px] uppercase font-semibold text-slate-500 block mb-1">Equipment Required</span>
                      <p className="truncate">{exp.equipment?.join(', ')}</p>
                      <span className="text-[10px] uppercase font-semibold text-slate-500 block mt-2 mb-0.5">Frequency</span>
                      <p>{exp.sampling_frequency}</p>
                    </div>
                    {/* Risks */}
                    <div>
                      <span className="text-[10px] uppercase font-semibold text-slate-500 block mb-1">Risk Mitigations</span>
                      <ul className="space-y-1">
                        {exp.risk_assessment?.map((r, idx) => (
                          <li key={idx} className="flex items-start gap-1">
                            <ShieldAlert className="w-3.5 h-3.5 text-yellow-500 shrink-0 mt-0.5" />
                            <span className="leading-tight"><span className="text-slate-350">{r.hazard}</span>: {r.mitigation}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )
        })
      )}
    </div>
  )
}
