'use client';

import { useCallback } from 'react';
import DeckGL from '@deck.gl/react';
import { ColumnLayer, HeatmapLayer } from '@deck.gl/layers';
import { LinearInterpolator } from '@deck.gl/core';

interface Map3DProps {
  onPropertySelect?: (propertyId: number) => void;
}

const INITIAL_VIEW_STATE = {
  longitude: 144.9631,
  latitude: -37.8136,
  zoom: 12,
  pitch: 45,
  bearing: 0,
};

export default function Map3D({ onPropertySelect }: Map3DProps) {
  const handleClick = useCallback((info: any) => {
    if (info.object && onPropertySelect) {
      onPropertySelect(info.object.property_id);
    }
  }, [onPropertySelect]);

  // Mock layer data
  const mockData = [
    {
      position: [144.9631, -37.8136],
      property_id: 1,
      elevation: 850000 / 100000,
      value: 850000,
    },
    {
      position: [144.9733, -37.8150],
      property_id: 2,
      elevation: 750000 / 100000,
      value: 750000,
    },
  ];

  const layers = [
    new ColumnLayer({
      id: 'properties',
      data: mockData,
      getPosition: (d: any) => d.position,
      getElevation: (d: any) => d.elevation,
      getFillColor: (d: any) => [
        Math.min((d.value / 1000000) * 255, 255),
        100,
        100,
      ],
      radius: 100,
      pickable: true,
    }),
  ];

  return (
    <DeckGL
      initialViewState={INITIAL_VIEW_STATE}
      controller={true}
      layers={layers}
      onClick={handleClick}
      style={{
        width: '100%',
        height: '100%',
      }}
    />
  );
}
