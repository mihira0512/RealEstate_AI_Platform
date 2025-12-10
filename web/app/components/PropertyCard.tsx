'use client';

import { useEffect, useState } from 'react';
import axios from 'axios';

interface PropertyDetailsProps {
  propertyId: number;
}

export default function PropertyCard({ propertyId }: PropertyDetailsProps) {
  const [property, setProperty] = useState<any>(null);
  const [prediction, setPrediction] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [propRes, predRes] = await Promise.all([
          axios.get(`/api/v1/property/${propertyId}`),
          axios.post('/api/v1/predict', { property_id: propertyId }),
        ]);
        setProperty(propRes.data);
        setPrediction(predRes.data);
      } catch (error) {
        console.error('Error fetching data:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [propertyId]);

  if (loading) return <div className="text-slate-400">Loading...</div>;
  if (!property || !prediction) return <div className="text-red-400">Error loading property</div>;

  return (
    <div className="space-y-4">
      <div>
        <h2 className="text-xl font-bold text-white">{property.address}</h2>
        <p className="text-slate-400">{property.suburb}, {property.state}</p>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div className="bg-slate-700 p-3 rounded">
          <p className="text-slate-400 text-sm">Bedrooms</p>
          <p className="text-white text-lg font-semibold">{property.bedrooms}</p>
        </div>
        <div className="bg-slate-700 p-3 rounded">
          <p className="text-slate-400 text-sm">Bathrooms</p>
          <p className="text-white text-lg font-semibold">{property.bathrooms}</p>
        </div>
      </div>

      <div className="bg-emerald-900 p-4 rounded">
        <p className="text-slate-400 text-sm">Predicted Price</p>
        <p className="text-white text-2xl font-bold">
          ${prediction.predicted_price?.toLocaleString()}
        </p>
        <p className="text-slate-400 text-xs">
          ±${(prediction.lower_bound * 0.05)?.toLocaleString()}
        </p>
      </div>

      <div className="space-y-2 text-sm">
        <div className="flex justify-between text-slate-400">
          <span>12-Month Growth</span>
          <span className="text-emerald-400">{(prediction.predicted_growth_12m * 100)?.toFixed(2)}%</span>
        </div>
        <div className="flex justify-between text-slate-400">
          <span>Risk Score</span>
          <span className="text-orange-400">{(prediction.risk_score * 100)?.toFixed(0)}</span>
        </div>
        <div className="flex justify-between text-slate-400">
          <span>Liquidity</span>
          <span className="text-blue-400">{(prediction.liquidity_score * 100)?.toFixed(0)}</span>
        </div>
      </div>

      <button className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 rounded">
        View Details
      </button>
    </div>
  );
}
