import React from 'react';
import { DeckGL, Layer } from '@deck.gl/react';
import { ScatterplotLayer, HexagonLayer } from '@deck.gl/layers';

interface MapContainerProps {
  selectedProperty: any;
  onPropertySelect: (property: any) => void;
  filters: any;
}

export default function MapContainer({
  selectedProperty,
  onPropertySelect,
  filters
}: MapContainerProps) {
  // Mock property data
  const mockProperties = [
    {
      id: 1,
      name: 'Luxury Penthouse',
      lat: -37.8136,
      lng: 144.9631,
      price: 850000,
      bedrooms: 3,
      bathrooms: 2,
      address: '123 Main St, Melbourne, VIC',
      prediction: 875000,
      confidence: 0.92
    },
    {
      id: 2,
      name: 'Modern Apartment',
      lat: -37.8150,
      lng: 144.9650,
      price: 450000,
      bedrooms: 2,
      bathrooms: 1,
      address: '456 Park Ave, Melbourne, VIC',
      prediction: 465000,
      confidence: 0.88
    },
    {
      id: 3,
      name: 'Family Home',
      lat: -37.8100,
      lng: 144.9600,
      price: 650000,
      bedrooms: 4,
      bathrooms: 2,
      address: '789 Oak Rd, Melbourne, VIC',
      prediction: 680000,
      confidence: 0.91
    }
  ];

  const initialViewState = {
    latitude: -37.8136,
    longitude: 144.9631,
    zoom: 12,
    pitch: 45,
    bearing: 0
  };

  const layers: Layer[] = [
    new ScatterplotLayer({
      id: 'scatter-layer',
      data: mockProperties,
      pickable: true,
      radiusScale: 6,
      radiusMinPixels: 4,
      radiusMaxPixels: 100,
      getPosition: (d: any) => [d.lng, d.lat],
      getFillColor: (d: any) => {
        const diff = d.price - d.prediction;
        if (diff < -50000) return [255, 100, 100, 200]; // Red - overpriced
        if (diff > 50000) return [100, 255, 100, 200]; // Green - underpriced
        return [100, 150, 255, 200]; // Blue - fair price
      },
      getRadius: (d: any) => (d.id === selectedProperty?.id ? 25 : 15),
      onClick: (info) => {
        onPropertySelect(info.object);
      }
    })
  ];

  return (
    <div className="relative w-full h-full">
      <DeckGL
        initialViewState={initialViewState}
        controller={true}
        layers={layers}
      >
        <div className="absolute top-4 left-4 bg-gray-900 bg-opacity-70 text-white p-4 rounded border border-gray-700 z-10">
          <h2 className="text-lg font-bold mb-2">Map Legend</h2>
          <div className="flex items-center gap-2 mb-2">
            <div className="w-4 h-4 rounded-full bg-red-500"></div>
            <span className="text-sm">Overpriced (&gt; $50k above)</span>
          </div>
          <div className="flex items-center gap-2 mb-2">
            <div className="w-4 h-4 rounded-full bg-blue-500"></div>
            <span className="text-sm">Fair Price</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 rounded-full bg-green-500"></div>
            <span className="text-sm">Underpriced (&gt; $50k below)</span>
          </div>
        </div>
      </DeckGL>
    </div>
  );
}
