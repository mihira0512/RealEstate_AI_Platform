'use client';

import { useState } from 'react';
import Map3D from '../components/Map3D';
import PropertyCard from '../components/PropertyCard';

export default function Home() {
  const [selectedProperty, setSelectedProperty] = useState<number | null>(null);

  return (
    <div className="flex h-screen bg-slate-900">
      {/* Map View */}
      <div className="flex-1">
        <Map3D onPropertySelect={setSelectedProperty} />
      </div>

      {/* Property Details Panel */}
      <div className="w-80 bg-slate-800 border-l border-slate-700 overflow-y-auto">
        <div className="p-6">
          <h1 className="text-3xl font-bold text-white mb-4">
            MHPP-Upgrade
          </h1>
          <p className="text-slate-400 mb-6">
            Multimodal Real Estate AI Platform
          </p>

          {selectedProperty ? (
            <PropertyCard propertyId={selectedProperty} />
          ) : (
            <div className="text-center text-slate-400">
              <p>Select a property on the map</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
