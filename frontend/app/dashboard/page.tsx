'use client'

import React, { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import MapComponent from '../../components/MapComponent'
import AgentDebate from '../../components/AgentDebate'
import SimulationRunner from '../../components/SimulationRunner'
import HypothesisPanel from '../../components/HypothesisPanel'
import { 
  Globe, Play, Award, Layers, MessageSquare, 
  Settings, LogOut, ChevronRight, Calendar, AlertCircle, Sparkles
} from 'lucide-react'

interface Job {
  id: number
  goal: string
  region_name: string
  scientific_question: string
  status: string
  created_at: string
  results?: any
  hypotheses?: any[]
  experiments?: any[]
  simulations?: any[]
}

export default function Dashboard() {
  const router = useRouter()
  const [username, setUsername] = useState('Dr. Clara')
  const [role, setRole] = useState('Scientist')
  const [jobs, setJobs] = useState<Job[]>([])
  const [activeJob, setActiveJob] = useState<Job | null>(null)
  const [activeTab, setActiveTab] = useState<'map' | 'debate' | 'simulations' | 'hypotheses'>('map')
  
  // Job Form Inputs
  const [goal, setGoal] = useState('Assess aquifer recharge partitions')
  const [regionName, setRegionName] = useState('San Andreas Valley')
  const [scientificQuestion, setScientificQuestion] = useState('Does fault-induced recharge partition trigger seismic slippage?')
  const [running, setRunning] = useState(false)

  // Seed default data on load
  useEffect(() => {
    if (typeof window !== 'undefined') {
      const storedUser = localStorage.getItem('username')
      const storedRole = localStorage.getItem('role')
      if (storedUser) setUsername(storedUser)
      if (storedRole) setRole(storedRole)
    }

    const defaultJobs: Job[] = [
      {
        id: 101,
        goal: "Evaluate landslide vulnerability and shallow seismic activity",
        region_name: "San Andreas Valley",
        scientific_question: "Are accelerated evapotranspiration cycles cracking slopes and raising slip hazards?",
        status: "completed",
        created_at: "2026-06-16T14:30:00Z",
        results: {
          remote_sensing: {
            bounds: { west: -122.0, east: -121.9, south: 37.0, north: 37.1 },
            mean_ndvi: 0.52,
            mean_ndwi: 0.18,
            max_slope_deg: 32.4
          }
        },
        hypotheses: [
          {
            id: 1,
            title: "Evapotranspiration acceleration landslide triggering",
            description: "Increased PET leads to soil cracking during dry periods, followed by rapid infiltration during flash rainfall events, triggering slip along LS slopes.",
            domain: "Climatology & Soil Mechanics",
            confidence_score: 0.82,
            supporting_evidence: [
              { source: "Dr. Fiona Temp (Climate)", excerpt: "PET increased by 25%, drying soils and accelerating cracking." }
            ],
            assumptions: ["Soil clay content is high (smectite/montmorillonite) allowing swell-shrink behavior."],
            experiments_needed: ["Core drill samples to analyze clay mineralogy on the hazard slope."],
            citations: ["doi:10.1111/j.1752-1688.2001.tb03623.x"]
          }
        ],
        experiments: [
          {
            id: 1,
            hypothesis_id: 1,
            title: "Validation Survey: Evapotranspiration acceleration landslide triggering",
            gps_targets: [
              { name: "Slope displacement inclinometer site", latitude: 37.06, longitude: -121.94 }
            ],
            equipment: ["TDR Soil Moisture Probe", "Datalogger CR1000X", "Inclinometers"],
            sampling_frequency: "Daily logs + Event-based runoff measurement",
            budget_usd: 8400.0,
            risk_assessment: [
              { hazard: "Sensor exposure to landslides", hazard_level: "High", mitigation: "Encase sensors in steel reinforcement boxes" }
            ]
          }
        ]
      }
    ]

    setJobs(defaultJobs)
    setActiveJob(defaultJobs[0])
  }, [])

  const handleCreateJob = (e: React.FormEvent) => {
    e.preventDefault()
    const newId = Date.now()
    const newJob: Job = {
      id: newId,
      goal,
      region_name: regionName,
      scientific_question: scientificQuestion,
      status: 'pending',
      created_at: new Date().toISOString()
    }
    setJobs([newJob, ...jobs])
    setActiveJob(newJob)
  }

  const handleStartJob = () => {
    if (!activeJob) return
    setRunning(true)
    
    // Simulate multi-agent workflow state transition updates
    const stateTransitions = ['running', 'debate', 'simulating', 'synthesis', 'completed']
    let currentStepIdx = 0
    
    const interval = setInterval(() => {
      const currentStatus = stateTransitions[currentStepIdx]
      
      setJobs(prevJobs => prevJobs.map(j => {
        if (j.id === activeJob.id) {
          const updated = { ...j, status: currentStatus }
          if (currentStatus === 'completed') {
            updated.results = {
              remote_sensing: {
                bounds: { west: -122.0, east: -121.9, south: 37.0, north: 37.1 },
                mean_ndvi: 0.45,
                mean_ndwi: 0.22,
                max_slope_deg: 26.5
              }
            }
            updated.hypotheses = [
              {
                id: 2,
                title: "Subsurface fault-controlled aquifer recharge partitioning",
                description: "Recharge flow is diverted along strike-slip fault joint networks, leading to localized water level drops and surface drying in outer zones.",
                domain: "Hydrology & Structural Geology",
                confidence_score: 0.78,
                supporting_evidence: [
                  { source: "Dr. Clara Stone (Geology)", excerpt: "Citations support high hydraulic conductivity along fault zones." },
                  { source: "Dr. Marcus Wave (Geophysics)", excerpt: "Low-velocity zone at 35m indicates saturated gravel below clay cap." }
                ],
                assumptions: ["Fault joints are hydrologically conductive rather than sealing clay smears."],
                citations: ["doi:10.1029/98WR02213", "doi:10.1016/j.jhydrol.2005.03.011"]
              }
            ]
            updated.experiments = [
              {
                id: 2,
                hypothesis_id: 2,
                title: "Validation Survey: Subsurface fault-controlled aquifer recharge partitioning",
                gps_targets: [
                  { name: "Fault core piezometer location", latitude: 37.05, longitude: -121.95 }
                ],
                equipment: ["Solinst Piezometers", "Dye Tracer (Rhodamine WT)"],
                sampling_frequency: "Hourly automated loggers + Weekly grab sampling",
                budget_usd: 14500.0,
                risk_assessment: [
                  { hazard: "Tracer dilution", mitigation: "Increase dye concentration based on flow measurements" }
                ]
              }
            ]
          }
          return updated
        }
        return j
      }))

      // Sync activeJob
      setActiveJob(prev => {
        if (!prev) return null
        const updated = { ...prev, status: currentStatus }
        if (currentStatus === 'completed') {
          updated.results = {
            remote_sensing: {
              bounds: { west: -122.0, east: -121.9, south: 37.0, north: 37.1 },
              mean_ndvi: 0.45,
              mean_ndwi: 0.22,
              max_slope_deg: 26.5
            }
          }
          updated.hypotheses = [
            {
              id: 2,
              title: "Subsurface fault-controlled aquifer recharge partitioning",
              description: "Recharge flow is diverted along strike-slip fault joint networks, leading to localized water level drops and surface drying in outer zones.",
              domain: "Hydrology & Structural Geology",
              confidence_score: 0.78,
              supporting_evidence: [
                { source: "Dr. Clara Stone (Geology)", excerpt: "Citations support high hydraulic conductivity along fault zones." },
                { source: "Dr. Marcus Wave (Geophysics)", excerpt: "Low-velocity zone at 35m indicates saturated gravel below clay cap." }
              ],
              assumptions: ["Fault joints are hydrologically conductive rather than sealing clay smears."],
              citations: ["doi:10.1029/98WR02213", "doi:10.1016/j.jhydrol.2005.03.011"]
            }
          ]
          updated.experiments = [
            {
              id: 2,
              hypothesis_id: 2,
              title: "Validation Survey: Subsurface fault-controlled aquifer recharge partitioning",
              gps_targets: [
                { name: "Fault core piezometer location", latitude: 37.05, longitude: -121.95 }
              ],
              equipment: ["Solinst Piezometers", "Dye Tracer (Rhodamine WT)"],
              sampling_frequency: "Hourly automated loggers + Weekly grab sampling",
              budget_usd: 14500.0,
              risk_assessment: [
                { hazard: "Tracer dilution", mitigation: "Increase dye concentration based on flow measurements" }
              ]
            }
          ]
        }
        return updated
      })

      currentStepIdx++
      if (currentStepIdx >= stateTransitions.length) {
        clearInterval(interval)
        setRunning(false)
      }
    }, 2000)
  }

  const handleLogout = () => {
    localStorage.clear()
    router.push('/')
  }

  const mockDebate = [
    { round: 1, agent: "Dr. Clara Stone (Geology)", domain: "Geology", argument: "Geological maps indicate Dolomite faults intersecting regional shales. Fracturing around coordinates is highly conductive." },
    { round: 1, agent: "Dr. Wade Brooks (Hydrology)", domain: "Hydrology", argument: "Agreed. Groundwater extraction logs show accelerated decline. Drawdown points correspond to fault strike intersections." },
    { round: 1, agent: "Dr. Veritas (Skeptic)", domain: "Skeptic", argument: "If conductivity is fault-controlled, why do distant wells report parallel drawdown profiles?" },
    { round: 2, agent: "Dr. Marcus Wave (Geophysics)", domain: "Geophysics", argument: "Subsurface ray-tracing identifies a low-velocity gravel lens connecting both zones at 35m." }
  ]

  return (
    <div className="flex min-h-screen bg-slate-950 text-slate-100">
      {/* Sidebar navigation */}
      <aside className="w-80 border-r border-slate-800 bg-slate-900/40 p-6 flex flex-col justify-between shrink-0">
        <div className="space-y-6">
          <div className="flex items-center gap-2 pb-4 border-b border-slate-800">
            <Globe className="w-6 h-6 text-emerald-400 animate-spin-slow" />
            <span className="font-extrabold text-base tracking-tight">Earth Science AGI</span>
          </div>

          {/* Create Job Form */}
          <form onSubmit={handleCreateJob} className="bg-slate-900/60 border border-slate-800/80 p-4 rounded-xl space-y-3">
            <h3 className="text-xs font-bold text-slate-400 uppercase tracking-wider flex items-center gap-1.5">
              <Sparkles className="w-3.5 h-3.5 text-emerald-400" />
              New Research Job
            </h3>
            
            <div>
              <label className="block text-[10px] text-slate-400 uppercase tracking-wider mb-1">Scientific Goal</label>
              <input 
                type="text" 
                value={goal} 
                onChange={(e) => setGoal(e.target.value)}
                className="w-full bg-slate-950 border border-slate-800 rounded px-2.5 py-1.5 text-xs text-white outline-none focus:border-emerald-500/50" 
              />
            </div>
            
            <div>
              <label className="block text-[10px] text-slate-400 uppercase tracking-wider mb-1">Region of Interest</label>
              <input 
                type="text" 
                value={regionName} 
                onChange={(e) => setRegionName(e.target.value)}
                className="w-full bg-slate-950 border border-slate-800 rounded px-2.5 py-1.5 text-xs text-white outline-none focus:border-emerald-500/50" 
              />
            </div>

            <div>
              <label className="block text-[10px] text-slate-400 uppercase tracking-wider mb-1">Research Question</label>
              <textarea 
                rows={2}
                value={scientificQuestion} 
                onChange={(e) => setScientificQuestion(e.target.value)}
                className="w-full bg-slate-950 border border-slate-800 rounded px-2.5 py-1.5 text-xs text-white outline-none focus:border-emerald-500/50 resize-none" 
              />
            </div>

            <button 
              type="submit" 
              className="w-full py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white rounded font-medium text-xs transition-colors"
            >
              Initialize Job
            </button>
          </form>

          {/* Job History */}
          <div className="space-y-3">
            <h3 className="text-xs font-bold text-slate-400 uppercase tracking-wider">Active Workspace Files</h3>
            <div className="space-y-2 max-h-[200px] overflow-y-auto pr-1">
              {jobs.map((job) => (
                <div 
                  key={job.id}
                  onClick={() => setActiveJob(job)}
                  className={`p-3 border rounded-lg cursor-pointer transition-all ${activeJob?.id === job.id ? 'bg-slate-900 border-emerald-500/50' : 'bg-slate-950/40 border-slate-850 hover:bg-slate-900'}`}
                >
                  <div className="flex justify-between items-start mb-1">
                    <span className="text-xs font-bold truncate max-w-[150px]">{job.goal}</span>
                    <span className={`text-[8px] px-1.5 py-0.5 rounded font-mono uppercase ${job.status === 'completed' ? 'bg-emerald-950 text-emerald-400 border border-emerald-900' : 'bg-yellow-950 text-yellow-400 border border-yellow-900'}`}>
                      {job.status}
                    </span>
                  </div>
                  <div className="flex justify-between items-center text-[9px] text-slate-500">
                    <span className="truncate">{job.region_name}</span>
                    <span className="font-mono">ID: {job.id.toString().slice(-4)}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* User Card footer */}
        <div className="pt-4 border-t border-slate-800 flex items-center justify-between">
          <div>
            <div className="text-xs font-bold text-white">{username}</div>
            <div className="text-[10px] text-slate-400 capitalize">{role} Account</div>
          </div>
          <button 
            onClick={handleLogout}
            className="p-1.5 bg-slate-950 hover:bg-slate-800 rounded text-rose-400 hover:text-rose-300 transition-colors"
          >
            <LogOut className="w-4 h-4" />
          </button>
        </div>
      </aside>

      {/* Main Workspace */}
      <main className="flex-1 p-8 overflow-y-auto space-y-6">
        {activeJob ? (
          <>
            {/* Header info */}
            <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 bg-slate-900/40 border border-slate-800/80 p-6 rounded-xl">
              <div>
                <span className="text-[10px] uppercase font-mono tracking-wider text-slate-400">Selected Autonomous Investigation</span>
                <h1 className="text-xl font-black mt-1 text-white">{activeJob.goal}</h1>
                <p className="text-xs text-slate-300 mt-1.5">Question: {activeJob.scientific_question}</p>
              </div>

              <div className="flex items-center gap-3 shrink-0">
                <div className="text-right">
                  <span className="text-[9px] text-slate-500 uppercase tracking-wide block">Agent State</span>
                  <span className="font-mono text-xs text-emerald-400 font-bold capitalize">{activeJob.status}</span>
                </div>
                {activeJob.status === 'pending' && (
                  <button 
                    onClick={handleStartJob}
                    disabled={running}
                    className="py-2 px-4 bg-emerald-600 hover:bg-emerald-500 active:bg-emerald-700 text-white rounded-lg text-xs font-semibold flex items-center gap-2 shadow-lg shadow-emerald-950/40"
                  >
                    <Play className="w-3.5 h-3.5" />
                    Trigger Agent Loop
                  </button>
                )}
              </div>
            </div>

            {/* Ingress status message */}
            {running && (
              <div className="bg-slate-900 border border-slate-800 p-4 rounded-xl flex items-center gap-3 animate-pulse">
                <div className="w-2.5 h-2.5 bg-yellow-500 rounded-full animate-ping" />
                <div className="text-xs text-slate-300">
                  {activeJob.status === 'running' && 'Ingesting Sentinel Multi-spectral tiles...'}
                  {activeJob.status === 'debate' && 'Debating hypothesis formulations among Earth science personas...'}
                  {activeJob.status === 'simulating' && 'Solving diffusivity flow equations and USLE erodibility grids...'}
                  {activeJob.status === 'synthesis' && 'Synthesizing recommendations and spatial GPS sampling targets...'}
                </div>
              </div>
            )}

            {/* Workspace tab views */}
            <div className="space-y-4">
              <div className="flex border-b border-slate-800 gap-4">
                <button 
                  onClick={() => setActiveTab('map')}
                  className={`pb-3 font-semibold text-xs border-b-2 transition-colors ${activeTab === 'map' ? 'border-emerald-500 text-emerald-400' : 'border-transparent text-slate-400 hover:text-slate-200'}`}
                >
                  Satellite Map
                </button>
                <button 
                  onClick={() => setActiveTab('debate')}
                  className={`pb-3 font-semibold text-xs border-b-2 transition-colors ${activeTab === 'debate' ? 'border-emerald-500 text-emerald-400' : 'border-transparent text-slate-400 hover:text-slate-200'}`}
                >
                  Multi-Agent Debate
                </button>
                <button 
                  onClick={() => setActiveTab('simulations')}
                  className={`pb-3 font-semibold text-xs border-b-2 transition-colors ${activeTab === 'simulations' ? 'border-emerald-500 text-emerald-400' : 'border-transparent text-slate-400 hover:text-slate-200'}`}
                >
                  Physical Models
                </button>
                <button 
                  onClick={() => setActiveTab('hypotheses')}
                  className={`pb-3 font-semibold text-xs border-b-2 transition-colors ${activeTab === 'hypotheses' ? 'border-emerald-500 text-emerald-400' : 'border-transparent text-slate-400 hover:text-slate-200'}`}
                >
                  Hypotheses & Surveys
                </button>
              </div>

              <div>
                {activeTab === 'map' && (
                  <MapComponent targets={activeJob.experiments?.[0]?.gps_targets || []} />
                )}

                {activeTab === 'debate' && (
                  <AgentDebate debate={activeJob.status === 'completed' ? mockDebate : []} />
                )}

                {activeTab === 'simulations' && (
                  <SimulationRunner />
                )}

                {activeTab === 'hypotheses' && (
                  <HypothesisPanel 
                    hypotheses={activeJob.hypotheses || []} 
                    experiments={activeJob.experiments || []} 
                  />
                )}
              </div>
            </div>
          </>
        ) : (
          <div className="flex flex-col items-center justify-center h-[60vh] text-slate-500 text-xs">
            <Globe className="w-12 h-12 text-slate-700 mb-2" />
            No investigation loaded. Create a job or select a file in the sidebar.
          </div>
        )}
      </main>
    </div>
  )
}
