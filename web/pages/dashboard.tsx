import React, { useState } from 'react';
import Head from 'next/head';
import MapContainer from '@/components/Map/MapContainer';
import PropertyCard from '@/components/PropertyCard/PropertyCard';
import FilterPanel from '@/components/FilterPanel';

export default function Dashboard() {
  const [selectedProperty, setSelectedProperty] = useState(null);
  const [filters, setFilters] = useState({
    state: 'VIC',
    city: 'Melbourne',
    priceMin: 300000,
    priceMax: 1000000,
    propertyType: 'house',
    bedrooms: 0
  });

  return (
    <>
      <Head>
        <title>MHPP Dashboard - Property Price Predictions</title>
        <meta name="description" content="Multimodal Housing Price Predictor" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </Head>

      <main className="h-screen w-full flex bg-gray-900">
        {/* Left Sidebar - Filters */}
        <div className="w-80 bg-gray-800 border-r border-gray-700 overflow-y-auto">
          <FilterPanel filters={filters} setFilters={setFilters} />
        </div>

        {/* Center - Map */}
        <div className="flex-1 relative">
          <MapContainer
            selectedProperty={selectedProperty}
            onPropertySelect={setSelectedProperty}
            filters={filters}
          />
        </div>

        {/* Right Sidebar - Property Details */}
        {selectedProperty && (
          <div className="w-96 bg-gray-800 border-l border-gray-700 overflow-y-auto">
            <PropertyCard property={selectedProperty} />
          </div>
        )}
      </main>
    </>
  );
}
