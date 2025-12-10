import React from 'react';

interface FilterPanelProps {
  filters: any;
  setFilters: (filters: any) => void;
}

export default function FilterPanel({ filters, setFilters }: FilterPanelProps) {
  const handleFilterChange = (key: string, value: any) => {
    setFilters({ ...filters, [key]: value });
  };

  return (
    <div className="p-6 bg-gray-800">
      <h2 className="text-2xl font-bold text-white mb-6">Filters</h2>

      <div className="space-y-4">
        {/* State Selection */}
        <div>
          <label className="block text-gray-300 text-sm font-semibold mb-2">State</label>
          <select
            value={filters.state}
            onChange={(e) => handleFilterChange('state', e.target.value)}
            className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded text-white focus:outline-none focus:border-blue-500"
          >
            <option>VIC</option>
            <option>NSW</option>
            <option>QLD</option>
            <option>WA</option>
            <option>SA</option>
            <option>TAS</option>
            <option>ACT</option>
            <option>NT</option>
          </select>
        </div>

        {/* City Selection */}
        <div>
          <label className="block text-gray-300 text-sm font-semibold mb-2">City</label>
          <input
            type="text"
            value={filters.city}
            onChange={(e) => handleFilterChange('city', e.target.value)}
            className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded text-white placeholder-gray-400 focus:outline-none focus:border-blue-500"
            placeholder="Enter city name"
          />
        </div>

        {/* Property Type */}
        <div>
          <label className="block text-gray-300 text-sm font-semibold mb-2">Property Type</label>
          <select
            value={filters.propertyType}
            onChange={(e) => handleFilterChange('propertyType', e.target.value)}
            className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded text-white focus:outline-none focus:border-blue-500"
          >
            <option value="house">House</option>
            <option value="apartment">Apartment</option>
            <option value="townhouse">Townhouse</option>
            <option value="land">Land</option>
            <option value="commercial">Commercial</option>
          </select>
        </div>

        {/* Bedrooms */}
        <div>
          <label className="block text-gray-300 text-sm font-semibold mb-2">
            Minimum Bedrooms: {filters.bedrooms}
          </label>
          <input
            type="range"
            min="0"
            max="6"
            value={filters.bedrooms}
            onChange={(e) => handleFilterChange('bedrooms', parseInt(e.target.value))}
            className="w-full"
          />
        </div>

        {/* Price Range */}
        <div>
          <label className="block text-gray-300 text-sm font-semibold mb-2">Price Range</label>
          <div className="flex gap-2 mb-2">
            <input
              type="number"
              value={filters.priceMin}
              onChange={(e) => handleFilterChange('priceMin', parseInt(e.target.value))}
              className="flex-1 px-3 py-2 bg-gray-700 border border-gray-600 rounded text-white placeholder-gray-400 focus:outline-none focus:border-blue-500"
              placeholder="Min price"
            />
            <input
              type="number"
              value={filters.priceMax}
              onChange={(e) => handleFilterChange('priceMax', parseInt(e.target.value))}
              className="flex-1 px-3 py-2 bg-gray-700 border border-gray-600 rounded text-white placeholder-gray-400 focus:outline-none focus:border-blue-500"
              placeholder="Max price"
            />
          </div>
          <div className="text-gray-400 text-sm">
            ${filters.priceMin.toLocaleString()} - ${filters.priceMax.toLocaleString()}
          </div>
        </div>

        {/* Size Selection */}
        <div>
          <label className="block text-gray-300 text-sm font-semibold mb-2">Size Category</label>
          <select
            className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded text-white focus:outline-none focus:border-blue-500"
          >
            <option>All Sizes</option>
            <option>Under 200 m²</option>
            <option>200 - 400 m²</option>
            <option>400 - 600 m²</option>
            <option>Over 600 m²</option>
          </select>
        </div>

        {/* Apply Button */}
        <button className="w-full mt-6 bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-4 rounded transition-colors">
          Apply Filters
        </button>

        <button className="w-full bg-gray-700 hover:bg-gray-600 text-white font-semibold py-2 px-4 rounded transition-colors">
          Reset Filters
        </button>
      </div>
    </div>
  );
}
