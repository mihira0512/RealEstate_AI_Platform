import React from 'react';

interface PropertyCardProps {
  property: any;
}

export default function PropertyCard({ property }: PropertyCardProps) {
  const priceChange = property.prediction - property.price;
  const priceChangePercent = ((priceChange / property.price) * 100).toFixed(1);

  return (
    <div className="p-6 bg-gray-800 border-b border-gray-700">
      <h2 className="text-2xl font-bold text-white mb-2">{property.name}</h2>
      <p className="text-gray-400 text-sm mb-4">{property.address}</p>

      <div className="space-y-4 mb-6">
        <div className="flex justify-between items-center">
          <span className="text-gray-300">Current Price:</span>
          <span className="text-xl font-bold text-white">${property.price.toLocaleString()}</span>
        </div>

        <div className="flex justify-between items-center">
          <span className="text-gray-300">Predicted Price:</span>
          <span className="text-xl font-bold text-blue-400">${property.prediction.toLocaleString()}</span>
        </div>

        <div className="flex justify-between items-center">
          <span className="text-gray-300">Price Difference:</span>
          <span className={`text-xl font-bold ${priceChange > 0 ? 'text-green-400' : 'text-red-400'}`}>
            {priceChange > 0 ? '+' : ''}{priceChange.toLocaleString()} ({priceChangePercent}%)
          </span>
        </div>

        <div className="flex justify-between items-center">
          <span className="text-gray-300">Confidence:</span>
          <div className="flex items-center gap-2">
            <div className="w-24 h-2 bg-gray-700 rounded overflow-hidden">
              <div
                className="h-full bg-blue-500"
                style={{ width: `${property.confidence * 100}%` }}
              ></div>
            </div>
            <span className="text-white font-semibold">{(property.confidence * 100).toFixed(0)}%</span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4 mb-6">
        <div className="bg-gray-700 p-3 rounded">
          <p className="text-gray-400 text-sm">Bedrooms</p>
          <p className="text-2xl font-bold text-white">{property.bedrooms}</p>
        </div>
        <div className="bg-gray-700 p-3 rounded">
          <p className="text-gray-400 text-sm">Bathrooms</p>
          <p className="text-2xl font-bold text-white">{property.bathrooms}</p>
        </div>
      </div>

      <button className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-4 rounded transition-colors mb-2">
        View Details
      </button>

      <button className="w-full bg-green-600 hover:bg-green-700 text-white font-semibold py-2 px-4 rounded transition-colors">
        Get Full Analysis
      </button>
    </div>
  );
}
