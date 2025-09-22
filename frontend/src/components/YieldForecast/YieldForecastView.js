import React, { useState } from 'react';
import { Search, TrendingUp, Calendar, Target, AlertTriangle, CheckCircle } from 'lucide-react';
import { apiService } from '../../services/api';
import LoadingSpinner from '../Common/LoadingSpinner';
import ErrorMessage from '../Common/ErrorMessage';
import GrowingConditionsForm from '../Forms/GrowingConditionsForm';

const YieldForecastView = () => {
  const [genotype, setGenotype] = useState('');
  const [forecast, setForecast] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  
  const [growingConditions, setGrowingConditions] = useState({
    environment: 'outdoor',
    climate_zone: 'temperate',
    space_available: 10,
    experience_level: 'intermediate',
    available_time: 'medium'
  });

  const handleGetForecast = async () => {
    if (!genotype.trim()) {
      setError('Please enter a genotype');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      
      const data = await apiService.getYieldForecast({
        genotype,
        ...growingConditions
      });
      setForecast(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getProductivityColor = (gain) => {
    if (gain >= 20) return 'text-green-600 bg-green-100';
    if (gain >= 10) return 'text-green-600 bg-green-50';
    if (gain >= 0) return 'text-yellow-600 bg-yellow-50';
    if (gain >= -10) return 'text-orange-600 bg-orange-50';
    return 'text-red-600 bg-red-50';
  };

  const getProductivityIcon = (gain) => {
    if (gain >= 10) return <TrendingUp className="w-5 h-5 text-green-600" />;
    if (gain >= 0) return <Target className="w-5 h-5 text-yellow-600" />;
    return <AlertTriangle className="w-5 h-5 text-red-600" />;
  };

  const renderForecastMetrics = () => {
    if (!forecast?.yield_forecast) return null;

    const yf = forecast.yield_forecast;
    
    return (
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
        {/* Estimated Yield */}
        <div className="bg-white rounded-lg border border-gray-200 p-6 text-center">
          <div className="flex items-center justify-center mb-3">
            <div className="p-3 bg-blue-100 rounded-full">
              <Target className="w-6 h-6 text-blue-600" />
            </div>
          </div>
          <div className="text-3xl font-bold text-gray-900 mb-1">
            {yf.estimated_yield?.toFixed(2) || 'N/A'}
          </div>
          <div className="text-sm text-gray-600">Estimated Yield</div>
          <div className="text-xs text-gray-500 mt-1">Units based on trait analysis</div>
        </div>

        {/* Productivity Gain */}
        <div className="bg-white rounded-lg border border-gray-200 p-6 text-center">
          <div className="flex items-center justify-center mb-3">
            <div className={`p-3 rounded-full ${getProductivityColor(yf.productivity_gain_percent).split(' ')[1]}`}>
              {getProductivityIcon(yf.productivity_gain_percent)}
            </div>
          </div>
          <div className={`text-3xl font-bold mb-1 ${getProductivityColor(yf.productivity_gain_percent).split(' ')[0]}`}>
            {yf.productivity_gain_percent >= 0 ? '+' : ''}
            {yf.productivity_gain_percent?.toFixed(1) || 'N/A'}%
          </div>
          <div className="text-sm text-gray-600">Productivity Gain</div>
          <div className="text-xs text-gray-500 mt-1">vs. baseline varieties</div>
        </div>

        {/* Harvest Time */}
        <div className="bg-white rounded-lg border border-gray-200 p-6 text-center">
          <div className="flex items-center justify-center mb-3">
            <div className="p-3 bg-purple-100 rounded-full">
              <Calendar className="w-6 h-6 text-purple-600" />
            </div>
          </div>
          <div className="text-3xl font-bold text-gray-900 mb-1">
            {Array.isArray(yf.harvest_time_months) 
              ? `${yf.harvest_time_months[0].toFixed(1)}-${yf.harvest_time_months[1].toFixed(1)}`
              : yf.harvest_time_months?.toFixed(1) || 'N/A'
            }
          </div>
          <div className="text-sm text-gray-600">Months to Harvest</div>
          <div className="text-xs text-gray-500 mt-1">Estimated time range</div>
        </div>
      </div>
    );
  };

  const renderConfidenceInterval = () => {
    if (!forecast?.yield_forecast?.confidence_interval) return null;

    const ci = forecast.yield_forecast.confidence_interval;
    const range = Array.isArray(ci) ? ci : [ci.min, ci.max];
    
    return (
      <div className="bg-gray-50 rounded-lg border border-gray-200 p-4 mb-6">
        <h3 className="text-sm font-medium text-gray-700 mb-2 flex items-center">
          <CheckCircle className="w-4 h-4 mr-2 text-green-500" />
          Confidence Interval
        </h3>
        <div className="flex items-center justify-between">
          <div className="text-sm text-gray-600">
            Forecast confidence range: {(range[0] * 100).toFixed(1)}% - {(range[1] * 100).toFixed(1)}%
          </div>
          <div className="w-32 bg-gray-200 rounded-full h-2">
            <div 
              className="bg-green-500 h-2 rounded-full" 
              style={{ width: `${((range[0] + range[1]) / 2) * 100}%` }}
            ></div>
          </div>
        </div>
      </div>
    );
  };

  const renderAssumptions = () => {
    if (!forecast?.yield_forecast?.assumptions || forecast.yield_forecast.assumptions.length === 0) return null;

    return (
      <div className="bg-yellow-50 rounded-lg border border-yellow-200 p-4 mb-6">
        <h3 className="text-sm font-medium text-yellow-800 mb-2 flex items-center">
          <AlertTriangle className="w-4 h-4 mr-2" />
          Forecast Assumptions
        </h3>
        <ul className="space-y-1">
          {forecast.yield_forecast.assumptions.map((assumption, index) => (
            <li key={index} className="text-sm text-yellow-700 flex items-start">
              <span className="w-1.5 h-1.5 bg-yellow-500 rounded-full mt-2 mr-2 flex-shrink-0"></span>
              {assumption}
            </li>
          ))}
        </ul>
      </div>
    );
  };

  const renderGrowingConditionsUsed = () => {
    if (!forecast?.growing_conditions) return null;

    const conditions = forecast.growing_conditions;
    
    return (
      <div className="bg-blue-50 rounded-lg border border-blue-200 p-4">
        <h3 className="text-sm font-medium text-blue-800 mb-3">Analysis Based On Your Growing Conditions:</h3>
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
          <div className="text-center">
            <div className="text-xs text-blue-600 mb-1">Environment</div>
            <div className="font-medium text-blue-800 capitalize">{conditions.environment}</div>
          </div>
          <div className="text-center">
            <div className="text-xs text-blue-600 mb-1">Climate</div>
            <div className="font-medium text-blue-800">{conditions.climate_zone}</div>
          </div>
          <div className="text-center">
            <div className="text-xs text-blue-600 mb-1">Space</div>
            <div className="font-medium text-blue-800">{conditions.space_available}m²</div>
          </div>
          <div className="text-center">
            <div className="text-xs text-blue-600 mb-1">Experience</div>
            <div className="font-medium text-blue-800 capitalize">{conditions.experience_level}</div>
          </div>
          <div className="text-center">
            <div className="text-xs text-blue-600 mb-1">Time Available</div>
            <div className="font-medium text-blue-800 capitalize">{conditions.available_time}</div>
          </div>
        </div>
      </div>
    );
  };

  const renderProductivityInsights = () => {
    if (!forecast?.yield_forecast) return null;

    const gain = forecast.yield_forecast.productivity_gain_percent;
    let insights = [];

    if (gain >= 20) {
      insights.push("Excellent productivity potential - this genotype shows outstanding performance");
      insights.push("Consider prioritizing this variety for commercial production");
    } else if (gain >= 10) {
      insights.push("Good productivity gains expected with proper care");
      insights.push("This genotype offers solid improvement over baseline varieties");
    } else if (gain >= 0) {
      insights.push("Moderate productivity - suitable for specific growing conditions");
      insights.push("Consider optimizing growing conditions for better results");
    } else if (gain >= -10) {
      insights.push("Below-average productivity - may need breeding improvements");
      insights.push("Consider cross-breeding with higher-performing varieties");
    } else {
      insights.push("Low productivity - significant breeding work needed");
      insights.push("This genotype may be better suited as breeding material rather than production");
    }

    return (
      <div className="bg-white rounded-lg border border-gray-200 p-6 mb-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
          <TrendingUp className="w-5 h-5 mr-2 text-green-600" />
          Productivity Insights
        </h3>
        <div className="space-y-3">
          {insights.map((insight, index) => (
            <div key={index} className="flex items-start">
              <CheckCircle className="w-4 h-4 text-green-500 mr-2 mt-0.5 flex-shrink-0" />
              <p className="text-sm text-gray-700">{insight}</p>
            </div>
          ))}
        </div>
      </div>
    );
  };

  return (
    <div className="p-6 max-w-6xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Yield Forecast</h1>
        <p className="text-gray-600">Get detailed yield predictions and productivity analysis for your genotype</p>
      </div>

      {/* Input Form */}
      <div className="bg-white rounded-lg shadow-sm border p-6 mb-6">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Genotype ID
            </label>
            <div className="flex gap-2">
              <input
                type="text"
                value={genotype}
                onChange={(e) => setGenotype(e.target.value)}
                placeholder="Enter genotype (e.g., 143934)"
                className="flex-1 border border-gray-300 rounded-lg px-4 py-2 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                onKeyPress={(e) => e.key === 'Enter' && handleGetForecast()}
              />
              <button
                onClick={handleGetForecast}
                disabled={loading}
                className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
              >
                {loading ? <LoadingSpinner size="small" /> : <Search className="w-4 h-4" />}
                Get Forecast
              </button>
            </div>
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Growing Conditions
            </label>
            <GrowingConditionsForm
              conditions={growingConditions}
              onChange={setGrowingConditions}
              compact={true}
            />
          </div>
        </div>
      </div>

      {/* Error State */}
      {error && (
        <ErrorMessage 
          message={error} 
          onRetry={handleGetForecast}
        />
      )}

      {/* Loading State */}
      {loading && (
        <div className="flex justify-center items-center py-12">
          <LoadingSpinner />
        </div>
      )}

      {/* Results */}
      {forecast && !loading && (
        <div className="space-y-6">
          <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg border border-blue-200 p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-2">
              Yield Forecast for Genotype {forecast.genotype}
            </h2>
            <p className="text-gray-600">
              Based on trait analysis and your specific growing conditions
            </p>
          </div>

          {renderForecastMetrics()}
          {renderConfidenceInterval()}
          {renderProductivityInsights()}
          {renderAssumptions()}
          {renderGrowingConditionsUsed()}
        </div>
      )}

      {/* Empty State */}
      {!forecast && !loading && !error && (
        <div className="text-center py-12">
          <TrendingUp className="w-16 h-16 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">Ready to Forecast Yield</h3>
          <p className="text-gray-600 mb-4">Enter a genotype and your growing conditions to get detailed yield predictions.</p>
          <div className="flex items-center justify-center gap-6 text-sm text-gray-500">
            <div className="flex items-center">
              <Target className="w-4 h-4 mr-1 text-blue-500" />
              Accurate predictions
            </div>
            <div className="flex items-center">
              <Calendar className="w-4 h-4 mr-1 text-purple-500" />
              Harvest timing
            </div>
            <div className="flex items-center">
              <TrendingUp className="w-4 h-4 mr-1 text-green-500" />
              Productivity analysis
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default YieldForecastView;