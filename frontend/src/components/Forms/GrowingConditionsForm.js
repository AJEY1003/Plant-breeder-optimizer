import React from 'react';
import { MapPin, Home, Thermometer, Ruler, Clock, User } from 'lucide-react';

const GrowingConditionsForm = ({ conditions, onChange, className = '' }) => {
  const handleChange = (field, value) => {
    onChange({
      ...conditions,
      [field]: value
    });
  };

  return (
    <div className={`bg-white rounded-lg border border-green-200 p-6 ${className}`}>
      <div className="flex items-center mb-4">
        <Home className="h-5 w-5 text-green-600 mr-2" />
        <h3 className="text-lg font-semibold text-green-800">Growing Conditions</h3>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Environment */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            <Home className="h-4 w-4 inline mr-1" />
            Growing Environment
          </label>
          <select
            value={conditions.environment || 'outdoor'}
            onChange={(e) => handleChange('environment', e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-green-500"
          >
            <option value="outdoor">Outdoor Garden</option>
            <option value="indoor">Indoor Growing</option>
            <option value="greenhouse">Greenhouse</option>
          </select>
          <p className="text-xs text-gray-500 mt-1">Where will you grow your plants?</p>
        </div>

        {/* Climate Zone */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            <Thermometer className="h-4 w-4 inline mr-1" />
            Climate Zone
          </label>
          <select
            value={conditions.climate_zone || 'temperate'}
            onChange={(e) => handleChange('climate_zone', e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-green-500"
          >
            <option value="tropical">Tropical (Hot & Humid)</option>
            <option value="subtropical">Subtropical (Warm)</option>
            <option value="temperate">Temperate (Moderate)</option>
            <option value="mediterranean">Mediterranean (Dry Summer)</option>
            <option value="continental">Continental (Cold Winter)</option>
            <option value="arid">Arid (Very Dry)</option>
            <option value="cold">Cold (Short Growing Season)</option>
          </select>
          <p className="text-xs text-gray-500 mt-1">What's your local climate like?</p>
        </div>

        {/* Space Available */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            <Ruler className="h-4 w-4 inline mr-1" />
            Available Space (m²)
          </label>
          <input
            type="number"
            min="0.1"
            step="0.1"
            value={conditions.space_available || 10}
            onChange={(e) => handleChange('space_available', parseFloat(e.target.value) || 10)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-green-500"
            placeholder="10.0"
          />
          <p className="text-xs text-gray-500 mt-1">How much space do you have for growing?</p>
        </div>

        {/* Experience Level */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            <User className="h-4 w-4 inline mr-1" />
            Experience Level
          </label>
          <select
            value={conditions.experience_level || 'intermediate'}
            onChange={(e) => handleChange('experience_level', e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-green-500"
          >
            <option value="beginner">Beginner (New to plant breeding)</option>
            <option value="intermediate">Intermediate (Some experience)</option>
            <option value="advanced">Advanced (Experienced breeder)</option>
          </select>
          <p className="text-xs text-gray-500 mt-1">How experienced are you with plant breeding?</p>
        </div>

        {/* Available Time */}
        <div className="md:col-span-2">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            <Clock className="h-4 w-4 inline mr-1" />
            Time Availability
          </label>
          <div className="flex space-x-4">
            {[
              { value: 'low', label: 'Low (1-2 hours/week)', desc: 'Minimal maintenance' },
              { value: 'medium', label: 'Medium (3-5 hours/week)', desc: 'Regular care' },
              { value: 'high', label: 'High (6+ hours/week)', desc: 'Intensive management' }
            ].map((option) => (
              <label key={option.value} className="flex items-center cursor-pointer">
                <input
                  type="radio"
                  name="available_time"
                  value={option.value}
                  checked={conditions.available_time === option.value}
                  onChange={(e) => handleChange('available_time', e.target.value)}
                  className="h-4 w-4 text-green-600 focus:ring-green-500 border-gray-300"
                />
                <div className="ml-2">
                  <div className="text-sm font-medium text-gray-700">{option.label}</div>
                  <div className="text-xs text-gray-500">{option.desc}</div>
                </div>
              </label>
            ))}
          </div>
        </div>
      </div>

      {/* Summary */}
      <div className="mt-4 p-3 bg-green-50 rounded-md">
        <p className="text-sm text-green-700">
          <strong>Your Setup:</strong> {conditions.environment || 'outdoor'} growing in a {conditions.climate_zone || 'temperate'} climate 
          with {conditions.space_available || 10}m² of space. 
          {conditions.experience_level && ` Experience level: ${conditions.experience_level}.`}
          {conditions.available_time && ` Time commitment: ${conditions.available_time}.`}
        </p>
      </div>
    </div>
  );
};

export default GrowingConditionsForm;