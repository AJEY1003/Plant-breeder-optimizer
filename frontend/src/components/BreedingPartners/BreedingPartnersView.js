import React, { useState } from 'react';
import { Search, Users, TrendingUp, Star, Info, ArrowRight } from 'lucide-react';
import { apiService } from '../../services/api';
import LoadingSpinner from '../Common/LoadingSpinner';
import ErrorMessage from '../Common/ErrorMessage';
import GrowingConditionsForm from '../Forms/GrowingConditionsForm';

const BreedingPartnersView = () => {
  const [seedGenotype, setSeedGenotype] = useState('');
  const [partners, setPartners] = useState(null);
  const [multiTraitPartners, setMultiTraitPartners] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [viewMode, setViewMode] = useState('single'); // 'single' or 'multi'
  const [topK, setTopK] = useState(10);
  const [includeMethods, setIncludeMethods] = useState(true);
  
  const [growingConditions, setGrowingConditions] = useState({
    environment: 'outdoor',
    climate_zone: 'temperate',
    space_available: 10,
    experience_level: 'intermediate',
    available_time: 'medium'
  });

  const handleFindPartners = async () => {
    if (!seedGenotype.trim()) {
      setError('Please enter a seed genotype');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      
      const params = {
        top_k: topK,
        include_breeding_methods: includeMethods,
        ...growingConditions
      };

      if (viewMode === 'single') {
        const data = await apiService.getBestPartners(seedGenotype, params);
        setPartners(data);
        setMultiTraitPartners(null);
      } else {
        const data = await apiService.getMultiTraitBestPartners(seedGenotype, params);
        setMultiTraitPartners(data);
        setPartners(null);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const renderBreedingMethod = (method) => {
    if (!method) return null;

    return (
      <div className="mt-3 p-3 bg-blue-50 rounded border border-blue-200">
        <div className="flex items-center justify-between mb-2">
          <span className="font-medium text-blue-800 capitalize">
            {method.recommended_technique?.replace('_', ' ') || 'Cross Pollination'}
          </span>
          {method.confidence && (
            <div className="flex items-center text-sm text-blue-600">
              <Star className="w-3 h-3 mr-1" />
              {(method.confidence * 100).toFixed(0)}% confidence
            </div>
          )}
        </div>
        
        {method.reasoning && (
          <p className="text-sm text-blue-700 mb-2">{method.reasoning}</p>
        )}
        
        {method.expected_outcome && (
          <p className="text-xs text-blue-600 mb-2">
            <strong>Expected:</strong> {method.expected_outcome}
          </p>
        )}
        
        {method.steps && method.steps.length > 0 && (
          <div className="text-xs text-blue-600">
            <strong>Key Steps:</strong>
            <ul className="list-disc list-inside mt-1 space-y-1">
              {method.steps.slice(0, 3).map((step, index) => (
                <li key={index}>{step}</li>
              ))}
            </ul>
          </div>
        )}
        
        {method.complementary_traits && method.complementary_traits.length > 0 && (
          <div className="mt-2 text-xs text-blue-600">
            <strong>Complementary Traits:</strong> {method.complementary_traits.join(', ')}
          </div>
        )}
      </div>
    );
  };

  const renderSingleTraitPartners = () => {
    if (!partners || !partners.results) return null;

    return (
      <div className="space-y-4">
        <div className="bg-white rounded-lg shadow-sm border p-4">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">
              Best Breeding Partners for {partners.seed}
            </h3>
            <div className="text-sm text-gray-500">
              Sorted by {partners.score_column || 'score'}
            </div>
          </div>
          
          <div className="grid gap-4">
            {partners.results.map((partner, index) => (
              <div key={index} className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-3">
                    <div className="bg-blue-100 text-blue-800 px-2 py-1 rounded text-sm font-medium">
                      #{index + 1}
                    </div>
                    <div>
                      <div className="font-medium text-gray-900">
                        {partner.parent1} × {partner.parent2}
                      </div>
                      <div className="text-sm text-gray-500">
                        Cross between genotypes
                      </div>
                    </div>
                  </div>
                  
                  <div className="text-right">
                    <div className="text-lg font-bold text-green-600">
                      {typeof partner[partners.score_column] === 'number' 
                        ? partner[partners.score_column].toFixed(3)
                        : partner[partners.score_column]
                      }
                    </div>
                    <div className="text-xs text-gray-500">Score</div>
                  </div>
                </div>
                
                {includeMethods && partner.breeding_method && renderBreedingMethod(partner.breeding_method)}
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  };

  const renderMultiTraitPartners = () => {
    if (!multiTraitPartners || !multiTraitPartners.results) return null;

    return (
      <div className="space-y-4">
        <div className="bg-white rounded-lg shadow-sm border p-4">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">
              Multi-Trait Breeding Partners for {multiTraitPartners.seed}
            </h3>
            <div className="text-sm text-gray-500">
              Sorted by {multiTraitPartners.score_column || 'composite_score'}
            </div>
          </div>
          
          <div className="grid gap-4">
            {multiTraitPartners.results.map((partner, index) => (
              <div key={index} className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-3">
                    <div className="bg-purple-100 text-purple-800 px-2 py-1 rounded text-sm font-medium">
                      #{index + 1}
                    </div>
                    <div>
                      <div className="font-medium text-gray-900">
                        {partner.parent1} × {partner.parent2}
                      </div>
                      <div className="text-sm text-gray-500">
                        Multi-trait optimized cross
                      </div>
                    </div>
                  </div>
                  
                  <div className="text-right">
                    <div className="text-lg font-bold text-purple-600">
                      {typeof partner[multiTraitPartners.score_column] === 'number' 
                        ? partner[multiTraitPartners.score_column].toFixed(3)
                        : partner[multiTraitPartners.score_column]
                      }
                    </div>
                    <div className="text-xs text-gray-500">Composite Score</div>
                  </div>
                </div>
                
                {includeMethods && partner.breeding_method && (
                  <div className="mt-3">
                    {renderBreedingMethod(partner.breeding_method)}
                    
                    {partner.breeding_method.complementary_traits && (
                      <div className="mt-2 p-2 bg-green-50 rounded border border-green-200">
                        <div className="text-sm font-medium text-green-800 mb-1">
                          Trait Complementarity Analysis
                        </div>
                        <div className="text-xs text-green-700">
                          This cross combines traits effectively for improved offspring
                        </div>
                      </div>
                    )}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="p-6 max-w-6xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Breeding Partners</h1>
        <p className="text-gray-600">Find the best breeding partners for your genotype with AI-powered compatibility analysis</p>
      </div>

      {/* Input Form */}
      <div className="bg-white rounded-lg shadow-sm border p-6 mb-6">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Seed Genotype
            </label>
            <div className="flex gap-2 mb-4">
              <input
                type="text"
                value={seedGenotype}
                onChange={(e) => setSeedGenotype(e.target.value)}
                placeholder="Enter seed genotype (e.g., 143934)"
                className="flex-1 border border-gray-300 rounded-lg px-4 py-2 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                onKeyPress={(e) => e.key === 'Enter' && handleFindPartners()}
              />
              <button
                onClick={handleFindPartners}
                disabled={loading}
                className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
              >
                {loading ? <LoadingSpinner size="small" /> : <Search className="w-4 h-4" />}
                Find Partners
              </button>
            </div>
            
            <div className="flex flex-wrap items-center gap-4">
              <div className="flex items-center gap-2">
                <label className="text-sm font-medium text-gray-700">Analysis Type:</label>
                <select 
                  value={viewMode} 
                  onChange={(e) => setViewMode(e.target.value)}
                  className="border border-gray-300 rounded px-3 py-1 text-sm"
                >
                  <option value="single">Single Trait</option>
                  <option value="multi">Multi Trait</option>
                </select>
              </div>
              
              <div className="flex items-center gap-2">
                <label className="text-sm font-medium text-gray-700">Results:</label>
                <select 
                  value={topK} 
                  onChange={(e) => setTopK(parseInt(e.target.value))}
                  className="border border-gray-300 rounded px-3 py-1 text-sm"
                >
                  <option value={5}>Top 5</option>
                  <option value={10}>Top 10</option>
                  <option value={20}>Top 20</option>
                </select>
              </div>

              <div className="flex items-center gap-2">
                <input
                  type="checkbox"
                  id="includeMethods"
                  checked={includeMethods}
                  onChange={(e) => setIncludeMethods(e.target.checked)}
                  className="rounded"
                />
                <label htmlFor="includeMethods" className="text-sm font-medium text-gray-700">
                  Include Breeding Methods
                </label>
              </div>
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
          onRetry={handleFindPartners}
        />
      )}

      {/* Results */}
      {!loading && !error && (
        <div>
          {viewMode === 'single' ? renderSingleTraitPartners() : renderMultiTraitPartners()}
        </div>
      )}

      {/* Loading State */}
      {loading && (
        <div className="flex justify-center items-center py-12">
          <LoadingSpinner />
        </div>
      )}

      {/* Empty State */}
      {!loading && !error && !partners && !multiTraitPartners && (
        <div className="text-center py-12">
          <Users className="w-16 h-16 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">Ready to Find Breeding Partners</h3>
          <p className="text-gray-600 mb-4">Enter a seed genotype to discover the best breeding partners for optimal offspring.</p>
          <div className="flex items-center justify-center gap-6 text-sm text-gray-500">
            <div className="flex items-center">
              <TrendingUp className="w-4 h-4 mr-1 text-green-500" />
              Compatibility scoring
            </div>
            <div className="flex items-center">
              <ArrowRight className="w-4 h-4 mr-1 text-blue-500" />
              Breeding methods
            </div>
            <div className="flex items-center">
              <Info className="w-4 h-4 mr-1 text-purple-500" />
              Multi-trait analysis
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default BreedingPartnersView;