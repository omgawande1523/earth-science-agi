'use client'

import React, { useEffect } from 'react'

interface MapProps {
  targets?: Array<{ name: string; latitude: number; longitude: number }>
}

export default function MapComponent({ targets = [] }: MapProps) {
  useEffect(() => {
    // Dynamically loading Leaflet inside browser environment to prevent Next.js SSR document reference errors
    if (typeof window !== 'undefined') {
      const L = require('leaflet')
      
      // Fix default leaflet icon paths
      delete L.Icon.Default.prototype._getIconUrl
      L.Icon.Default.mergeOptions({
        iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
        iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
        shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
      })

      const mapContainer = document.getElementById('leaflet-map-element')
      if (mapContainer && !mapContainer.classList.contains('leaflet-container')) {
        const map = L.map('leaflet-map-element').setView([37.05, -121.95], 11)
        
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
          attribution: '© OpenStreetMap contributors'
        }).addTo(map)

        // Draw region bounding box
        L.polygon([
          [37.0, -122.0],
          [37.1, -122.0],
          [37.1, -121.9],
          [37.0, -121.9]
        ], {
          color: '#10b981',
          fillColor: '#10b981',
          fillOpacity: 0.1,
          weight: 2
        }).addTo(map)

        // Plot pins
        targets.forEach((t) => {
          L.marker([t.latitude, t.longitude])
            .addTo(map)
            .bindPopup(`<b>${t.name}</b><br/>Lat: ${t.latitude.toFixed(4)}, Lon: ${t.longitude.toFixed(4)}`)
        })
      }
    }
  }, [targets])

  return (
    <div className="relative w-full h-[450px] bg-slate-900 border border-slate-800 rounded-xl overflow-hidden">
      <div id="leaflet-map-element" className="w-full h-full z-0" />
      <div className="absolute top-4 right-4 bg-slate-950/90 border border-slate-800/80 px-3 py-2 rounded-lg text-xs font-semibold backdrop-blur text-emerald-400 z-10 flex items-center gap-2">
        <span className="w-2.5 h-2.5 bg-emerald-500 rounded-full animate-pulse" />
        Geospatial Spatial Bounds Active (San Andreas Valley)
      </div>
    </div>
  )
}
