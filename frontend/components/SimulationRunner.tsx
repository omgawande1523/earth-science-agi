'use client'

import React, { useState } from 'react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { Sliders, RefreshCw, BarChart2 } from 'lucide-react'

export default function SimulationRunner() {
  const [simType, setSimType] = useState<'groundwater' | 'erosion' | 'seismic'>('groundwater')
  const [loading, setLoading] = useState(false)
  const [output, setOutput] = useState<any>(null)

  // Simulation Parameters state
  const [gwTrans, setGwTrans] = useState(0.04)
  const [gwPump, setGwPump] = useState(0.02)
  const [erRain, setErRain] = useState(150.0)
  const [seismicV2, setSeismicV2] = useState(3200.0)

  const handleRun = async () => {
    setLoading(true)
    // Simulating quick compute response mimicking python calculations
    setTimeout(() => {
      if (simType === 'groundwater') {
        // Generate head profile across a grid center row (nx = 30)
        // Drawdown will dip in the middle near the well field (index 15)
        const profile = []
        for (let i = 0; i < 30; i++) {
          const distance = i * 10
          const drawdown = 100 - (gwPump * 200) / (2 * Math.PI * gwTrans) * Math.log(Math.max(2, Math.abs(15 - i)))
          profile.push({ x: distance, head: parseFloat(drawdown.toFixed(2)) })
        }
        setOutput({
          type: 'groundwater',
          mean_head: 96.4,
          max_drawdown: 8.2,
          chartData: profile
        })
      } else if (simType === 'erosion') {
        // Generate erosion rate profile over a hillslope profile (nx = 30)
        const profile = []
        for (let i = 0; i < 30; i++) {
          const dist = i * 30
          // Slope increases then levels out
          const slope = Math.sin((i / 30) * Math.PI) * 20.0
          const soilLoss = (erRain * 0.28 * (slope / 9.0) * 0.15 * 0.5) * 1.5
          profile.push({ x: dist, soil_loss: parseFloat(Math.max(0.05, soilLoss).toFixed(2)) })
        }
        setOutput({
          type: 'erosion',
          mean_soil_loss: 4.8,
          max_soil_loss: 11.2,
          chartData: profile
        })
      } else {
        // Seismic travel-times vs offset (nx = 10)
        const profile = []
        for (let i = 1; i <= 10; i++) {
          const dist = i * 10
          const direct = dist / 1500.0
          const reflected = 2.0 * Math.sqrt((dist / 2) ** 2 + 30 ** 2) / 1500.0
          const sin_crit = 1500.0 / seismicV2
          const cos_crit = Math.sqrt(1 - sin_crit ** 2)
          const refracted = dist / seismicV2 + (2.0 * 30 * cos_crit) / 1500.0
          
          profile.push({
            x: dist,
            direct: parseFloat((direct * 1000).toFixed(1)), // ms
            reflected: parseFloat((reflected * 1000).toFixed(1)),
            refracted: dist >= 2.0 * 30.0 * (sin_crit / cos_crit) ? parseFloat((refracted * 1000).toFixed(1)) : null
          })
        }
        setOutput({
          type: 'seismic',
          critical_distance: (2.0 * 30.0 * (1500.0 / seismicV2) / Math.sqrt(1 - (1500.0 / seismicV2) ** 2)).toFixed(1),
          chartData: profile
        })
      }
      setLoading(false)
    }, 600)
  }

  return (
    <div className="bg-slate-900 border border-slate-800 p-6 rounded-xl space-y-6">
      <div className="flex items-center justify-between border-b border-slate-800 pb-4">
        <div className="flex items-center gap-2">
          <Sliders className="w-5 h-5 text-emerald-400" />
          <h2 className="text-lg font-bold">Scientific Simulation Engine</h2>
        </div>
        <div className="flex gap-2">
          <button 
            onClick={() => setSimType('groundwater')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold border transition-all ${simType === 'groundwater' ? 'bg-emerald-950 border-emerald-500/50 text-emerald-400' : 'bg-slate-950 border-slate-800 text-slate-400'}`}
          >
            Groundwater Flow
          </button>
          <button 
            onClick={() => setSimType('erosion')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold border transition-all ${simType === 'erosion' ? 'bg-emerald-950 border-emerald-500/50 text-emerald-400' : 'bg-slate-950 border-slate-800 text-slate-400'}`}
          >
            Soil Erosion USLE
          </button>
          <button 
            onClick={() => setSimType('seismic')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold border transition-all ${simType === 'seismic' ? 'bg-emerald-950 border-emerald-500/50 text-emerald-400' : 'bg-slate-950 border-slate-800 text-slate-400'}`}
          >
            Seismic Ray Tracer
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Sliders Input Form */}
        <div className="space-y-4">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">Simulation Variables</h3>
          
          {simType === 'groundwater' && (
            <>
              <div>
                <label className="flex justify-between text-xs text-slate-300 mb-1.5">
                  <span>Transmissivity (m²/s)</span>
                  <span className="font-mono text-emerald-400 font-bold">{gwTrans}</span>
                </label>
                <input 
                  type="range" min="0.01" max="0.1" step="0.01" 
                  value={gwTrans} onChange={(e) => setGwTrans(parseFloat(e.target.value))}
                  className="w-full h-1 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-emerald-500"
                />
              </div>
              <div>
                <label className="flex justify-between text-xs text-slate-300 mb-1.5">
                  <span>Pumping Extraction Rate (m³/s)</span>
                  <span className="font-mono text-emerald-400 font-bold">{gwPump}</span>
                </label>
                <input 
                  type="range" min="0.005" max="0.05" step="0.005" 
                  value={gwPump} onChange={(e) => setGwPump(parseFloat(e.target.value))}
                  className="w-full h-1 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-emerald-500"
                />
              </div>
            </>
          )}

          {simType === 'erosion' && (
            <>
              <div>
                <label className="flex justify-between text-xs text-slate-300 mb-1.5">
                  <span>Rainfall Erosivity Index (R)</span>
                  <span className="font-mono text-emerald-400 font-bold">{erRain}</span>
                </label>
                <input 
                  type="range" min="50" max="300" step="10" 
                  value={erRain} onChange={(e) => setErRain(parseFloat(e.target.value))}
                  className="w-full h-1 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-emerald-500"
                />
              </div>
            </>
          )}

          {simType === 'seismic' && (
            <>
              <div>
                <label className="flex justify-between text-xs text-slate-300 mb-1.5">
                  <span>Subsurface Velocity V2 (m/s)</span>
                  <span className="font-mono text-emerald-400 font-bold">{seismicV2}</span>
                </label>
                <input 
                  type="range" min="2000" max="4500" step="100" 
                  value={seismicV2} onChange={(e) => setSeismicV2(parseFloat(e.target.value))}
                  className="w-full h-1 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-emerald-500"
                />
              </div>
            </>
          )}

          <button 
            onClick={handleRun}
            disabled={loading}
            className="w-full py-2 bg-emerald-600 hover:bg-emerald-500 active:bg-emerald-700 text-white font-medium rounded-lg text-xs transition-all flex items-center justify-center gap-2 mt-4"
          >
            {loading ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <BarChart2 className="w-3.5 h-3.5" />}
            {loading ? 'Solving PDEs...' : 'Compute Physical Model'}
          </button>
        </div>

        {/* Dynamic Charts View */}
        <div className="col-span-2 bg-slate-950/80 border border-slate-850 p-4 rounded-lg flex flex-col justify-between min-h-[250px]">
          {output ? (
            <div className="space-y-4 w-full">
              <div className="flex justify-between items-center text-xs text-slate-400">
                <span>Output Profile Plot</span>
                <span className="font-mono text-emerald-500 font-semibold">
                  {output.type === 'groundwater' && `Mean Head: ${output.mean_head}m | Max Drawdown: ${output.max_drawdown}m`}
                  {output.type === 'erosion' && `Mean Loss: ${output.mean_soil_loss} t/ha | Max Loss: ${output.max_soil_loss} t/ha`}
                  {output.type === 'seismic' && `Critical Head Distance: ${output.critical_distance}m`}
                </span>
              </div>
              
              <div className="w-full h-[200px]">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={output.chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                    <XAxis dataKey="x" stroke="#64748b" fontSize={10} label={{ value: 'Distance (meters)', position: 'insideBottom', offset: -5, fill: '#64748b' }} />
                    <YAxis stroke="#64748b" fontSize={10} />
                    <Tooltip contentStyle={{ backgroundColor: '#020617', borderColor: '#1e293b', fontSize: 10 }} />
                    
                    {output.type === 'groundwater' && (
                      <Line type="monotone" dataKey="head" stroke="#10b981" strokeWidth={2} name="Hydraulic Head (m)" dot={false} />
                    )}
                    {output.type === 'erosion' && (
                      <Line type="monotone" dataKey="soil_loss" stroke="#f59e0b" strokeWidth={2} name="Erosion Loss (t/ha/y)" dot={false} />
                    )}
                    {output.type === 'seismic' && (
                      <>
                        <Line type="monotone" dataKey="direct" stroke="#10b981" strokeWidth={1.5} name="Direct Wave (ms)" dot={false} />
                        <Line type="monotone" dataKey="reflected" stroke="#3b82f6" strokeWidth={1.5} name="Reflected Wave (ms)" dot={false} />
                        <Line type="monotone" dataKey="refracted" stroke="#8b5cf6" strokeWidth={1.5} name="Head Wave (ms)" dot={false} />
                      </>
                    )}
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>
          ) : (
            <div className="w-full h-full flex flex-col items-center justify-center text-slate-500 py-12 text-xs">
              <BarChart2 className="w-8 h-8 text-slate-700 mb-2" />
              Adjust parameters and click compute to visualize simulated physical grid.
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
