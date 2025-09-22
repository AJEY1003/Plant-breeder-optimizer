import React, { useState } from 'react';
import { Search, BookOpen, Clock, Package, Lightbulb, CheckCircle, AlertCircle } from 'lucide-react';
import { apiService } from '../../services/api';
import LoadingSpinner from '../Common/LoadingSpinner';
import ErrorMessage from '../Common/ErrorMessage';

const TechniqueGuideView = () => {
  const [genotype, setGenotype] = useState('');
  const [technique, setTechnique] = useState('cross_pollination');
  const [experienceLevel, setExperienceLevel] = useState('intermediate');
  const [environment, setEnvironment] = useState('outdoor');
  const [guide, setGuide] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const techniques = [
    { value: 'cross_pollination', label: 'Cross Pollination', icon: '🌸' },
    { value: 'self_pollination', label: 'Self Pollination', icon: '🌱' },
    { value: 'grafting', label: 'Grafting', icon: '🌿' },
    { value: 'cloning', label: 'Cloning', icon: '🧬' }
  ];

  const experienceLevels = [
    { value: 'beginner', label: 'Beginner', color: 'bg-green-100 text-green-800' },
    { value: 'intermediate', label: 'Intermediate', color: 'bg-blue-100 text-blue-800' },
    { value: 'advanced', label: 'Advanced', color: 'bg-purple-100 text-purple-800' }
  ];

  const environments = [
    { value: 'indoor', label: 'Indoor', icon: '🏠' },
    { value: 'outdoor', label: 'Outdoor', icon: '🌞' },
    { value: 'greenhouse', label: 'Greenhouse', icon: '🏡' }
  ];

  const handleGetGuide = async () => {
    if (!genotype.trim()) {
      setError('Please enter a genotype');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      
      const data = await apiService.getTechniqueGuide({
        technique,
        genotype,
        experience_level: experienceLevel,
        environment
      });
      setGuide(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getDifficultyColor = (difficulty) => {
    switch (difficulty) {
      case 'beginner': return 'bg-green-100 text-green-800';
      case 'intermediate': return 'bg-yellow-100 text-yellow-800';
      case 'advanced': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const renderSteps = () => {
    if (!guide?.guidance?.steps) return null;

    return (
      <div className="bg-white rounded-lg border border-gray-200 p-6 mb-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
          <BookOpen className="w-5 h-5 mr-2 text-blue-600" />
          Step-by-Step Instructions
        </h3>
        <div className="space-y-4">
          {guide.guidance.steps.map((step, index) => (
            <div key={index} className="flex items-start">
              <div className="flex-shrink-0 w-8 h-8 bg-blue-100 text-blue-800 rounded-full flex items-center justify-center text-sm font-medium mr-4">
                {index + 1}
              </div>
              <div className="flex-1">
                <p className="text-gray-700">{step}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  };

  const renderResources = () => {
    if (!guide?.guidance?.required_resources) return null;

    return (
      <div className="bg-white rounded-lg border border-gray-200 p-6 mb-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
          <Package className="w-5 h-5 mr-2 text-green-600" />
          Required Resources
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {guide.guidance.required_resources.map((resource, index) => (
            <div key={index} className="flex items-center p-3 bg-gray-50 rounded-lg">
              <CheckCircle className="w-4 h-4 text-green-500 mr-3 flex-shrink-0" />
              <span className="text-gray-700">{resource}</span>
            </div>
          ))}
        </div>
      </div>
    );
  };

  const renderSuccessTips = () => {
    if (!guide?.guidance?.success_tips) return null;

    return (
      <div className="bg-yellow-50 rounded-lg border border-yellow-200 p-6 mb-6">
        <h3 className="text-lg font-semibold text-yellow-800 mb-4 flex items-center">
          <Lightbulb className="w-5 h-5 mr-2" />
          Success Tips & Best Practices
        </h3>
        <div className="space-y-3">
          {guide.guidance.success_tips.map((tip, index) => (
            <div key={index} className="flex items-start">
              <Lightbulb className="w-4 h-4 text-yellow-600 mr-3 mt-0.5 flex-shrink-0" />
              <p className="text-yellow-800">{tip}</p>
            </div>
          ))}
        </div>
      </div>
    );
  };

  const renderGenotypeSpecificAdvice = () => {
    if (!guide?.genotype_specific_advice) return null;

    return (
      <div className="bg-blue-50 rounded-lg border border-blue-200 p-6 mb-6">
        <h3 className="text-lg font-semibold text-blue-800 mb-4 flex items-center">
          <AlertCircle className="w-5 h-5 mr-2" />
          Genotype-Specific Advice
        </h3>
        <div className="text-blue-700">
          <p>Customized guidance for genotype {guide.genotype} will be displayed here based on its specific traits and characteristics.</p>
        </div>
      </div>
    );
  };

  const renderTechniqueOverview = () => {
    if (!guide?.guidance) return null;

    return (
      <div className="bg-gradient-to-r from-indigo-50 to-purple-50 rounded-lg border border-indigo-200 p-6 mb-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-gray-900 flex items-center">
            <span className="text-2xl mr-3">
              {techniques.find(t => t.value === guide.technique)?.icon || '🌱'}
            </span>
            {guide.guidance.overview || `${guide.technique.replace('_', ' ')} Guide`}
          </h2>
          <div className="flex items-center gap-3">
            <div className={`px-3 py-1 rounded-full text-sm font-medium ${getDifficultyColor(guide.guidance.difficulty_level)}`}>
              {guide.guidance.difficulty_level || 'Intermediate'} Level
            </div>
          </div>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-4">
          <div className="text-center p-3 bg-white rounded-lg border">
            <Clock className="w-6 h-6 text-indigo-600 mx-auto mb-2" />
            <div className="text-sm text-gray-600">Estimated Time</div>
            <div className="font-medium text-gray-900">
              {guide.guidance.estimated_time || '2-6 months'}
            </div>
          </div>
          <div className="text-center p-3 bg-white rounded-lg border">
            <div className="text-2xl mb-2">
              {environments.find(e => e.value === guide.environment)?.icon || '🌱'}
            </div>
            <div className="text-sm text-gray-600">Environment</div>
            <div className="font-medium text-gray-900 capitalize">{guide.environment}</div>
          </div>
          <div className="text-center p-3 bg-white rounded-lg border">
            <div className={`inline-flex items-center px-2 py-1 rounded-full text-sm font-medium ${
              experienceLevels.find(e => e.value === guide.experience_level)?.color || 'bg-gray-100 text-gray-800'
            }`}>
              {guide.experience_level || 'Intermediate'}
            </div>
            <div className="text-sm text-gray-600 mt-2">Your Level</div>
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="p-6 max-w-6xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Breeding Technique Guide</h1>
        <p className="text-gray-600">Get detailed, step-by-step instructions for breeding techniques tailored to your experience level</p>
      </div>

      {/* Input Form */}
      <div className="bg-white rounded-lg shadow-sm border p-6 mb-6">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Genotype ID
              </label>
              <input
                type="text"
                value={genotype}
                onChange={(e) => setGenotype(e.target.value)}
                placeholder="Enter genotype (e.g., 143934)"
                className="w-full border border-gray-300 rounded-lg px-4 py-2 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                onKeyPress={(e) => e.key === 'Enter' && handleGetGuide()}
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Breeding Technique
              </label>
              <select
                value={technique}
                onChange={(e) => setTechnique(e.target.value)}
                className="w-full border border-gray-300 rounded-lg px-4 py-2 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                {techniques.map(tech => (
                  <option key={tech.value} value={tech.value}>
                    {tech.icon} {tech.label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Experience Level
              </label>
              <select
                value={experienceLevel}
                onChange={(e) => setExperienceLevel(e.target.value)}
                className="w-full border border-gray-300 rounded-lg px-4 py-2 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                {experienceLevels.map(level => (
                  <option key={level.value} value={level.value}>
                    {level.label}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Growing Environment
              </label>
              <select
                value={environment}
                onChange={(e) => setEnvironment(e.target.value)}
                className="w-full border border-gray-300 rounded-lg px-4 py-2 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                {environments.map(env => (
                  <option key={env.value} value={env.value}>
                    {env.icon} {env.label}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </div>

        <div className="mt-6 flex justify-center">
          <button
            onClick={handleGetGuide}
            disabled={loading}
            className="px-8 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2 text-lg"
          >
            {loading ? <LoadingSpinner size="small" /> : <Search className="w-5 h-5" />}
            Get Technique Guide
          </button>
        </div>
      </div>

      {/* Error State */}
      {error && (
        <ErrorMessage 
          message={error} 
          onRetry={handleGetGuide}
        />
      )}

      {/* Loading State */}
      {loading && (
        <div className="flex justify-center items-center py-12">
          <LoadingSpinner />
        </div>
      )}

      {/* Results */}
      {guide && !loading && (
        <div className="space-y-6">
          {renderTechniqueOverview()}
          {renderSteps()}
          {renderResources()}
          {renderSuccessTips()}
          {renderGenotypeSpecificAdvice()}
        </div>
      )}

      {/* Empty State */}
      {!guide && !loading && !error && (
        <div className="text-center py-12">
          <BookOpen className="w-16 h-16 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">Ready to Learn Breeding Techniques</h3>
          <p className="text-gray-600 mb-6">Select a technique and enter your details to get personalized, step-by-step guidance.</p>
          
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 max-w-2xl mx-auto">
            {techniques.map(tech => (
              <div key={tech.value} className="p-4 bg-gray-50 rounded-lg border hover:bg-gray-100 transition-colors">
                <div className="text-2xl mb-2">{tech.icon}</div>
                <div className="text-sm font-medium text-gray-900">{tech.label}</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default TechniqueGuideView;