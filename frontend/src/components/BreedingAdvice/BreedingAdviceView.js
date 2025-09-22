import React, { useState } from 'react';
import { Search, Lightbulb, TrendingUp, Clock, AlertCircle, CheckCircle } from 'lucide-react';
import { apiService } from '../../services/api';
import LoadingSpinner from '../Common/LoadingSpinner';
import ErrorMessage from '../Common/ErrorMessage';
import GrowingConditionsForm from '../Forms/GrowingConditionsForm';

const BreedingAdviceView = () => {
  const [genotype, setGenotype] = useState('');
  const [advice, setAdvice] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  
  const [growingConditions, setGrowingConditions] = useState({
    environment: 'outdoor',
    climate_zone: 'temperate',
    space_available: 10,
    experience_level: 'intermediate',
    available_time: 'medium'
  });

  const handleGetAdvice = async () => {
    if (!genotype.trim()) {
      setError('Please enter a genotype');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      
      const data = await apiService.getBreedingAdvice(genotype, growingConditions);
      setAdvice(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const renderRecommendation = (rec, index) => (
    <div key={index} className="bg-white rounded-lg border border-gray-200 p-6 hover:shadow-md transition-shadow">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-gray-900 capitalize">
          {rec.technique.replace('_', ' ')}
        </h3>
        <div className="flex items-center bg-green-100 text-green-800 px-3 py-1 rounded-full text-sm">
          <CheckCircle className="w-4 h-4 mr-1" />
          {(rec.confidence * 100).toFixed(0)}% confidence
        </div>
      </div>
      
      <p className="text-gray-600 mb-4">{rec.reasoning}</p>
      
      <div className="grid grid-cols-2 gap-4 mb-4">
        <div className="bg-blue-50 p-3 rounded">
          <div className="text-sm text-blue-600 font-medium">Success Rate</div>
          <div className="text-xl font-bold text-blue-800">{(rec.success_rate * 100).toFixed(0)}%</div>
        </div>
        <div className="bg-purple-50 p-3 rounded">
          <div className="text-sm text-purple-600 font-medium">Time to Results</div>
          <div className="text-lg font-semibold text-purple-800">{rec.time_to_results}</div>
        </div>
      </div>
    </div>
  );

  const renderYieldForecast = (forecast) => {
    if (!forecast) return null;

    return (
      <div className="bg-gradient-to-r from-yellow-50 to-orange-50 rounded-lg border border-yellow-200 p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
          <TrendingUp className="w-5 h-5 mr-2 text-yellow-600" />
          Yield Forecast
        </h3>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="text-center">
            <div className="text-2xl font-bold text-gray-900">
              {forecast.estimated_yield?.toFixed(2) || 'N/A'}
            </div>
            <div className="text-sm text-gray-600">Estimated Yield</div>
          </div>
          
          <div className="text-center">
            <div className={`text-2xl font-bold ${
              forecast.productivity_gain_percent >= 0 ? 'text-green-600' : 'text-red-600'
            }`}>
              {forecast.productivity_gain_percent >= 0 ? '+' : ''}
              {forecast.productivity_gain_percent?.toFixed(1) || 'N/A'}%
            </div>
            <div className="text-sm text-gray-600">Productivity Gain</div>
          </div>
          
          <div className="text-center">
            <div className="text-2xl font-bold text-gray-900">
              {Array.isArray(forecast.harvest_time_months) 
                ? `${forecast.harvest_time_months[0].toFixed(1)}-${forecast.harvest_time_months[1].toFixed(1)}`
                : forecast.harvest_time_months?.toFixed(1) || 'N/A'
              }
            </div>
            <div className="text-sm text-gray-600">Months to Harvest</div>
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="p-6 max-w-6xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Breeding Advice</h1>
        <p className="text-gray-600">Get personalized breeding recommendations for your specific genotype and growing conditions</p>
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
                onKeyPress={(e) => e.key === 'Enter' && handleGetAdvice()}
              />
              <button
                onClick={handleGetAdvice}
                disabled={loading}
                className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
              >
                {loading ? <LoadingSpinner size="small" /> : <Search className="w-4 h-4" />}
                Get Advice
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
          onRetry={handleGetAdvice}
        />
      )}

      {/* Results */}
      {advice && !loading && (
        <div className="space-y-6">
          {/* Summary */}
          {advice.breeding_advice?.user_friendly_advice && (
            <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg border border-blue-200 p-6">
              <h2 className="text-xl font-semibold text-gray-900 mb-3 flex items-center">
                <Lightbulb className="w-5 h-5 mr-2 text-blue-600" />
                Expert Summary
              </h2>
              <p className="text-gray-700 leading-relaxed">
                {advice.breeding_advice.user_friendly_advice}
              </p>
            </div>
          )}

          {/* Yield Forecast */}
          {advice.breeding_advice?.yield_forecast && 
            renderYieldForecast(advice.breeding_advice.yield_forecast)
          }

          {/* Trait Analysis */}
          {advice.breeding_advice?.trait_analysis && (
            <div className="bg-white rounded-lg border border-gray-200 p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Trait Analysis</h3>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="text-center p-3 bg-gray-50 rounded">
                  <div className="text-xl font-bold text-gray-900">
                    {advice.breeding_advice.trait_analysis.composite_score?.toFixed(3) || 'N/A'}
                  </div>
                  <div className="text-sm text-gray-600">Composite Score</div>
                </div>
                <div className="text-center p-3 bg-gray-50 rounded">
                  <div className="text-xl font-bold text-gray-900">
                    {(advice.breeding_advice.trait_analysis.breeding_potential * 100)?.toFixed(1) || 'N/A'}%
                  </div>
                  <div className="text-sm text-gray-600">Breeding Potential</div>
                </div>
                <div className="text-center p-3 bg-green-50 rounded">
                  <div className="text-sm font-medium text-green-800 mb-1">Dominant Traits</div>
                  <div className="text-xs text-green-600">
                    {advice.breeding_advice.trait_analysis.dominant_traits?.join(', ') || 'None'}
                  </div>
                </div>
                <div className="text-center p-3 bg-orange-50 rounded">
                  <div className="text-sm font-medium text-orange-800 mb-1">Improvement Areas</div>
                  <div className="text-xs text-orange-600">
                    {advice.breeding_advice.trait_analysis.improvement_areas?.join(', ') || 'None'}
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Recommendations */}
          {advice.breeding_advice?.recommendations && advice.breeding_advice.recommendations.length > 0 && (
            <div>
              <h2 className="text-xl font-semibold text-gray-900 mb-4">Recommended Breeding Techniques</h2>
              <div className="space-y-4">
                {advice.breeding_advice.recommendations.map((rec, index) => 
                  renderRecommendation(rec, index)
                )}
              </div>
            </div>
          )}

          {/* Growing Conditions Used */}
          <div className="bg-gray-50 rounded-lg border border-gray-200 p-4">
            <h3 className="text-sm font-medium text-gray-700 mb-2">Analysis Based On:</h3>
            <div className="grid grid-cols-2 md:grid-cols-5 gap-4 text-sm">
              <div>
                <span className="text-gray-500">Environment:</span>
                <div className="font-medium capitalize">{advice.growing_conditions?.environment}</div>
              </div>
              <div>
                <span className="text-gray-500">Climate:</span>
                <div className="font-medium">{advice.growing_conditions?.climate_zone}</div>
              </div>
              <div>
                <span className="text-gray-500">Space:</span>
                <div className="font-medium">{advice.growing_conditions?.space_available}m²</div>
              </div>
              <div>
                <span className="text-gray-500">Experience:</span>
                <div className="font-medium capitalize">{advice.growing_conditions?.experience_level}</div>
              </div>
              <div>
                <span className="text-gray-500">Time:</span>
                <div className="font-medium capitalize">{advice.growing_conditions?.available_time}</div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Empty State */}
      {!advice && !loading && !error && (
        <div className="text-center py-12">
          <Lightbulb className="w-16 h-16 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">Ready to Get Breeding Advice</h3>
          <p className="text-gray-600 mb-4">Enter a genotype and your growing conditions to receive personalized breeding recommendations.</p>
          <div className="flex items-center justify-center gap-4 text-sm text-gray-500">
            <div className="flex items-center">
              <CheckCircle className="w-4 h-4 mr-1 text-green-500" />
              AI-powered recommendations
            </div>
            <div className="flex items-center">
              <Clock className="w-4 h-4 mr-1 text-blue-500" />
              Instant results
            </div>
            <div className="flex items-center">
              <AlertCircle className="w-4 h-4 mr-1 text-yellow-500" />
              Expert guidance
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default BreedingAdviceView;