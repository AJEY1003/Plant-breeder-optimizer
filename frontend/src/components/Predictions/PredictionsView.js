import React, { useState, useEffect } from 'react';
import { Search, Filter, TrendingUp, Sprout, Star } from 'lucide-react';
import { apiService } from '../../services/api';
import LoadingSpinner from '../Common/LoadingSpinner';
import ErrorMessage from '../Common/ErrorMessage';
import GrowingConditionsForm from '../Forms/GrowingConditionsForm';

const PredictionsView = () => {
  const [predictions, setPredictions] = useState([]);
  const [multiTraitData, setMultiTraitData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [showFilters, setShowFilters] = useState(false);
  const [includeRecommendations, setIncludeRecommendations] = useState(true);
  const [topK, setTopK] = useState(10);
  const [viewMode, setViewMode] = useState('single'); // 'single' or 'multi'

  const [growingConditions, setGrowingConditions] = useState({
    environment: 'outdoor',
    climate_zone: 'temperate',
    space_available: 10,
    experience_level: 'intermediate',
    available_time: 'medium',
  });

  useEffect(() => {
    loadPredictions();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [viewMode, topK, includeRecommendations, growingConditions]);

  const loadPredictions = async () => {
    try {
      setLoading(true);
      setError(null);

      if (viewMode === 'single') {
        const data = await apiService.getPredictions({
          top_k: topK,
          include_breeding_recommendations: includeRecommendations,
          ...growingConditions,
        });
        setPredictions(data);
      } else {
        const data = await apiService.getMultiTraitPredictions({
          top_k: topK,
          include_breeding_recommendations: includeRecommendations,
          ...growingConditions,
        });
        setMultiTraitData(data);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const formatPredictionValue = (value) =>
    typeof value === 'number' ? value.toFixed(3) : value;

  const renderBreedingRecommendations = (recommendations) => {
    if (!recommendations || !recommendations.recommendations) return null;

    return (
      <div className="mt-4 p-4 bg-green-50 rounded-lg border border-green-200">
        <h4 className="font-semibold text-green-800 mb-2 flex items-center">
          <Sprout className="w-4 h-4 mr-2" />
          Breeding Recommendations
        </h4>

        {recommendations.user_friendly_advice && (
          <p className="text-green-700 mb-3 text-sm">
            {recommendations.user_friendly_advice}
          </p>
        )}

        <div className="space-y-2">
          {recommendations.recommendations.map((rec, index) => (
            <div key={index} className="bg-white p-3 rounded border">
              <div className="flex justify-between items-start mb-2">
                <span className="font-medium text-gray-800 capitalize">
                  {rec.technique.replace('_', ' ')}
                </span>
                <div className="flex items-center">
                  <Star className="w-4 h-4 text-yellow-500 mr-1" />
                  <span className="text-sm text-gray-600">
                    {(rec.confidence * 100).toFixed(0)}%
                  </span>
                </div>
              </div>
              <p className="text-sm text-gray-600 mb-2">{rec.reasoning}</p>
              <div className="flex justify-between text-xs text-gray-500">
                <span>Success Rate: {(rec.success_rate * 100).toFixed(0)}%</span>
                <span>Time: {rec.time_to_results}</span>
              </div>
            </div>
          ))}
        </div>

        {recommendations.yield_forecast && (
          <div className="mt-3 p-3 bg-blue-50 rounded border border-blue-200">
            <h5 className="font-medium text-blue-800 mb-2 flex items-center">
              <TrendingUp className="w-4 h-4 mr-2" />
              Yield Forecast
            </h5>
            <div className="grid grid-cols-2 gap-2 text-sm">
              <div>
                <span className="text-blue-600">Estimated Yield:</span>
                <span className="ml-2 font-medium">
                  {recommendations.yield_forecast.estimated_yield?.toFixed(2)}
                </span>
              </div>
              <div>
                <span className="text-blue-600">Productivity Gain:</span>
                <span className="ml-2 font-medium">
                  {recommendations.yield_forecast.productivity_gain_percent?.toFixed(1)}%
                </span>
              </div>
            </div>
          </div>
        )}
      </div>
    );
  };

  const renderSingleTraitPredictions = () => (
    <div className="space-y-4">
      {predictions.map((prediction, index) => (
        <div
          key={index}
          className="bg-white rounded-lg shadow-md p-6 border border-gray-200"
        >
          <div className="flex justify-between items-start mb-4">
            <div>
              <h3 className="text-lg font-semibold text-gray-800">
                Genotype: {prediction.Genotype}
              </h3>
              <div className="flex items-center mt-2">
                <TrendingUp className="w-5 h-5 text-blue-500 mr-2" />
                <span className="text-xl font-bold text-blue-600">
                  {formatPredictionValue(prediction.prediction)}
                </span>
              </div>
            </div>
            <div className="text-right">
              <span className="text-sm text-gray-500">Rank #{index + 1}</span>
            </div>
          </div>

          {includeRecommendations &&
            renderBreedingRecommendations(prediction.breeding_recommendations)}
        </div>
      ))}
    </div>
  );

  const renderMultiTraitPredictions = () => {
    if (!multiTraitData || !multiTraitData.rows) return null;

    return (
      <div className="space-y-4">
        <div className="bg-white rounded-lg shadow-md p-4 border border-gray-200">
          <h3 className="text-lg font-semibold text-gray-800 mb-3">
            Multi-Trait Analysis
          </h3>
          <div className="flex flex-wrap gap-2 mb-4">
            {multiTraitData.traits.map((trait, index) => (
              <span
                key={index}
                className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm"
              >
                {trait.replace('pred_', '').replace('_', ' ')}
              </span>
            ))}
          </div>
        </div>

        {multiTraitData.rows.map((row, index) => (
          <div
            key={index}
            className="bg-white rounded-lg shadow-md p-6 border border-gray-200"
          >
            <div className="flex justify-between items-start mb-4">
              <div>
                <h3 className="text-lg font-semibold text-gray-800">
                  Genotype: {row.Genotype}
                </h3>
                <div className="grid grid-cols-2 md:grid-cols-3 gap-4 mt-3">
                  {multiTraitData.traits.map((trait, traitIndex) => (
                    <div key={traitIndex} className="text-sm">
                      <span className="text-gray-600 capitalize">
                        {trait.replace('pred_', '').replace('_', ' ')}:
                      </span>
                      <span className="ml-2 font-medium text-gray-800">
                        {formatPredictionValue(row[trait])}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
              <div className="text-right">
                <span className="text-sm text-gray-500">Rank #{index + 1}</span>
              </div>
            </div>

            {includeRecommendations &&
              renderBreedingRecommendations(row.breeding_recommendations)}
          </div>
        ))}
      </div>
    );
  };

  return (
    <div className="max-w-7xl mx-auto p-6">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          Plant Breeding Predictions
        </h1>
        <p className="text-gray-600">
          Discover the best performing genotypes with AI-powered breeding
          recommendations
        </p>
      </div>

      {/* Controls */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-6 border border-gray-200">
        <div className="flex flex-wrap items-center justify-between gap-4 mb-4">
          <div className="flex items-center space-x-4">
            <div className="flex bg-gray-100 rounded-lg p-1">
              <button
                onClick={() => setViewMode('single')}
                className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                  viewMode === 'single'
                    ? 'bg-white text-blue-600 shadow-sm'
                    : 'text-gray-600 hover:text-gray-800'
                }`}
              >
                Single Trait
              </button>
              <button
                onClick={() => setViewMode('multi')}
                className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                  viewMode === 'multi'
                    ? 'bg-white text-blue-600 shadow-sm'
                    : 'text-gray-600 hover:text-gray-800'
                }`}
              >
                Multi-Trait
              </button>
            </div>

            <div className="flex items-center space-x-2">
              <label className="text-sm font-medium text-gray-700">
                Results:
              </label>
              <select
                value={topK}
                onChange={(e) => setTopK(parseInt(e.target.value))}
                className="border border-gray-300 rounded-md px-3 py-1 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value={5}>Top 5</option>
                <option value={10}>Top 10</option>
                <option value={20}>Top 20</option>
                <option value={50}>Top 50</option>
              </select>
            </div>
          </div>

          <div className="flex items-center space-x-4">
            <label className="flex items-center space-x-2">
              <input
                type="checkbox"
                checked={includeRecommendations}
                onChange={(e) => setIncludeRecommendations(e.target.checked)}
                className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
              />
              <span className="text-sm font-medium text-gray-700">
                Include Breeding Recommendations
              </span>
            </label>

            <button
              onClick={() => setShowFilters(!showFilters)}
              className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 transition-colors"
            >
              <Filter className="w-4 h-4" />
              <span>Filters</span>
            </button>
          </div>
        </div>

        {/* Growing Conditions Form */}
        {showFilters && (
          <div className="border-t pt-4">
            <GrowingConditionsForm
              conditions={growingConditions}
              onChange={setGrowingConditions}
            />
          </div>
        )}
      </div>

      {/* Loading State */}
      {loading && (
        <div className="flex justify-center items-center py-12">
          <LoadingSpinner />
        </div>
      )}

      {/* Error State */}
      {error && <ErrorMessage message={error} onRetry={loadPredictions} />}

      {/* Results */}
      {!loading && !error && (
        <div>
          {viewMode === 'single'
            ? renderSingleTraitPredictions()
            : renderMultiTraitPredictions()}
        </div>
      )}

      {/* Empty State */}
      {!loading && !error && predictions.length === 0 && viewMode === 'single' && (
        <div className="text-center py-12">
          <Search className="w-12 h-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            No predictions found
          </h3>
          <p className="text-gray-600">
            Try adjusting your filters or check your connection.
          </p>
        </div>
      )}
    </div>
  );
};

export default PredictionsView;
