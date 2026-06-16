'use client'

import React, { useState } from 'react'
import { useRouter } from 'next/navigation'
import { Disc, Lock, User, Mail, Database, Globe } from 'lucide-react'

export default function Home() {
  const router = useRouter()
  const [isLogin, setIsLogin] = useState(true)
  const [username, setUsername] = useState('dr_clara')
  const [email, setEmail] = useState('clara@earthagi.org')
  const [password, setPassword] = useState('password123')
  const [role, setRole] = useState('scientist')

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    // Simulated token generation for immediate frontend routing
    localStorage.setItem('token', 'mock_jwt_token_secret_123')
    localStorage.setItem('username', username)
    localStorage.setItem('role', role)
    router.push('/dashboard')
  }

  return (
    <main className="relative min-h-screen flex items-center justify-center overflow-hidden bg-slate-950 px-4">
      {/* Decorative backgrounds */}
      <div className="absolute top-1/4 left-1/4 -translate-x-1/2 -translate-y-1/2 w-96 h-96 bg-emerald-950/20 rounded-full blur-3xl" />
      <div className="absolute bottom-1/4 right-1/4 translate-x-1/2 translate-y-1/2 w-96 h-96 bg-teal-950/20 rounded-full blur-3xl" />
      
      <div className="relative w-full max-w-md bg-slate-900/60 border border-slate-800/80 backdrop-blur-xl p-8 rounded-2xl shadow-2xl">
        <div className="text-center mb-8">
          <div className="inline-flex p-3 bg-emerald-950/50 border border-emerald-800/30 text-emerald-400 rounded-xl mb-3">
            <Globe className="w-8 h-8 animate-pulse" />
          </div>
          <h1 className="text-3xl font-extrabold tracking-tight text-white">Earth Science AGI</h1>
          <p className="text-sm text-slate-400 mt-1">Autonomous Scientific Operating System</p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">Username</label>
            <div className="relative">
              <User className="absolute left-3.5 top-3 w-4 h-4 text-slate-500" />
              <input 
                type="text" 
                value={username} 
                onChange={(e) => setUsername(e.target.value)}
                required
                className="w-full bg-slate-950/80 border border-slate-800 focus:border-emerald-500/50 focus:ring-1 focus:ring-emerald-500/20 text-white pl-10 pr-4 py-2.5 rounded-lg text-sm transition-all outline-none"
                placeholder="Enter username" 
              />
            </div>
          </div>

          {!isLogin && (
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">Email Address</label>
              <div className="relative">
                <Mail className="absolute left-3.5 top-3 w-4 h-4 text-slate-500" />
                <input 
                  type="email" 
                  value={email} 
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full bg-slate-950/80 border border-slate-800 focus:border-emerald-500/50 focus:ring-1 focus:ring-emerald-500/20 text-white pl-10 pr-4 py-2.5 rounded-lg text-sm transition-all outline-none"
                  placeholder="name@science.org" 
                />
              </div>
            </div>
          )}

          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">Security Password</label>
            <div className="relative">
              <Lock className="absolute left-3.5 top-3 w-4 h-4 text-slate-500" />
              <input 
                type="password" 
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                className="w-full bg-slate-950/80 border border-slate-800 focus:border-emerald-500/50 focus:ring-1 focus:ring-emerald-500/20 text-white pl-10 pr-4 py-2.5 rounded-lg text-sm transition-all outline-none"
                placeholder="••••••••" 
              />
            </div>
          </div>

          {!isLogin && (
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">Institutional Role</label>
              <select 
                value={role} 
                onChange={(e) => setRole(e.target.value)}
                className="w-full bg-slate-950/80 border border-slate-800 text-slate-300 py-2.5 px-3 rounded-lg text-sm outline-none focus:border-emerald-500/50"
              >
                <option value="scientist">Field Research Scientist</option>
                <option value="analyst">Geospatial Analyst</option>
                <option value="admin">System Architect / Admin</option>
              </select>
            </div>
          )}

          <button 
            type="submit" 
            className="w-full py-2.5 px-4 bg-emerald-600 hover:bg-emerald-500 active:bg-emerald-700 text-white font-medium rounded-lg text-sm transition-all shadow-lg shadow-emerald-950/50 mt-4 flex items-center justify-center gap-2"
          >
            <Database className="w-4 h-4" />
            {isLogin ? 'Establish Secure Session' : 'Create Scientific Profile'}
          </button>
        </form>

        <div className="text-center mt-6">
          <button 
            onClick={() => setIsLogin(!isLogin)}
            className="text-xs text-emerald-400 hover:text-emerald-300 transition-colors"
          >
            {isLogin ? "Need a research account? Sign up" : "Already have an account? Sign in"}
          </button>
        </div>
      </div>
    </main>
  )
}
