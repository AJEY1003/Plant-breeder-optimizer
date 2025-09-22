import React, { useState, useEffect } from 'react';
import { 
  Sprout, 
  TrendingUp, 
  Users, 
  BookOpen, 
  AlertCircle,
  CheckCircle,
  Clock,
  Lightbulb
} from 'lucide-react';
import { apiService } from '../../services/api';
import LoadingSpinner from '../Common/LoadingSpinner';
import ErrorMessage from '../Common/ErrorMessage';

const Dashboard = ({ setActiveTab }) => {
  const [systemStatus, setSystemStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadSystemStatus();
  }, []);

  const loadSystemStatus = async () => {
    try {
      setLoading(true);
      setError(null);
      const status = await apiService.getSystemStatus();
      setSystemStatus(status);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const quickActions = [
    {
      id: 'predictions',
      title: 'Find Best Varieties',
      description: 'Discover high-performing plant varieties for your conditions',
      icon: Sprout,
      color: 'green',
      action: () => setActiveTab('predictions')
    },
    {
      id: 'partners',
      title: 'Find Breeding Partners',
      description: 'Get recommendations for compatible breeding pairs',
      icon: Users,
      color: 'blue',
      action: () => setActiveTab('partners')
    },
    {
      id: 'forecast',
      title: 'Predict Yields',
      description: 'Forecast harvest outcomes and productivity gains',
      icon: TrendingUp,
      color: 'purple',
      action: () => setActiveTab('forecast')
    },
    {
      id: 'guide',
      title: 'Learn Techniques',
      description: 'Get step-by-step breeding instructions',
      icon: BookOpen,
      color: 'orange',
      action: () => setActiveTab('guide')
    }
  ];

  const tips = [
    {
      title: 'Start with High-Performing Varieties',
      description: 'Use the predictions tool to find varieties with the best traits for your growing conditions.',
      icon: Sprout
    },
    {
      title: 'Consider Your Experience Level',
      description: 'Choose breeding techniques that match your skill level. Beginners should start with self-pollination or cloning.',
      icon: Lightbulb
    },
    {
      title: 'Plan for the Season',
      description: 'Different breeding techniques have different timing requirements. Check the yield forecast for planning.',
      icon: Clock
    }
  ];

  if (loading) {
    return (
      <div className="p-6">
        <LoadingSpinner size="large" text="Loading dashboard..." />
      </div>
    );
  }

  return (
    <div className="p-6 space-y-6">
      {/* Welcome Header */}
      <div className="bg-gradient-to-r from-green-600 to-green-700 rounded-lg p-6 text-white">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold mb-2">Welcome to Plant Breeding Assistant</h1>
            <p className="text-green-100">
              Get smart recommendations to improve your crops and increase yields
            </p>
          </div>
          <Sprout className="h-16 w-16 text-green-200" />
        </div>
      </div>

      {/* System Status */}
      {error ? (
        <ErrorMessage 
          title="System Status Check Failed"
          message={error}
          onRetry={loadSystemStatus}
        />
      ) : systemStatus && (
        <div className="bg-white rounded-lg border border-green-200 p-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center">
              <CheckCircle className="h-5 w-5 text-green-600 mr-2" />
              <span className="font-medium text-green-800">System Status: Online</span>
            </div>
            <div className="flex items-center space-x-4 text-sm text-gray-600">
              <span>Model: {systemStatus.model_loaded ? 'Loaded' : 'Fallback Mode'}</span>
              <span>Breeding System: {systemStatus.breeding_system_loaded ? 'Active' : 'Inactive'}</span>
            </div>
          </div>
        </div>
      )}

      {/* Quick Actions */}
      <div>
        <h2 className="text-xl font-semibold text-gray-800 mb-4">Quick Actions</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {quickActions.map((action) => {
            const Icon = action.icon;
            const colorClasses = {
              green: 'bg-green-50 border-green-200 hover:bg-green-100 text-green-700',
              blue: 'bg-blue-50 border-blue-200 hover:bg-blue-100 text-blue-700',
              purple: 'bg-purple-50 border-purple-200 hover:bg-purple-100 text-purple-700',
              orange: 'bg-orange-50 border-orange-200 hover:bg-orange-100 text-orange-700'
            };

            return (
              <button
                key={action.id}
                onClick={action.action}
                className={`p-4 rounded-lg border-2 transition-all duration-200 text-left ${colorClasses[action.color]}`}
              >
                <Icon className="h-8 w-8 mb-3" />
                <h3 className="font-semibold mb-2">{action.title}</h3>
                <p className="text-sm opacity-80">{action.description}</p>
              </button>
            );
          })}
        </div>
      </div>

      {/* Tips and Best Practices */}
      <div>
        <h2 className="text-xl font-semibold text-gray-800 mb-4">Tips for Success</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {tips.map((tip, index) => {
            const Icon = tip.icon;
            return (
              <div key={index} className="bg-white rounded-lg border border-gray-200 p-4">
                <div className="flex items-start">
                  <Icon className="h-6 w-6 text-green-600 mr-3 mt-1 flex-shrink-0" />
                  <div>
                    <h3 className="font-semibold text-gray-800 mb-2">{tip.title}</h3>
                    <p className="text-sm text-gray-600">{tip.description}</p>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Getting Started */}
      <div className="bg-blue-50 rounded-lg border border-blue-200 p-6">
        <div className="flex items-start">
          <Lightbulb className="h-6 w-6 text-blue-600 mr-3 mt-1" />
          <div>
            <h3 className="text-lg font-semibold text-blue-800 mb-2">Getting Started</h3>
            <p className="text-blue-700 mb-4">
              New to plant breeding? Here's how to get the most out of this tool:
            </p>
            <ol className="list-decimal list-inside space-y-2 text-sm text-blue-700">
              <li>Start by exploring plant predictions to understand which varieties perform best</li>
              <li>Set up your growing conditions to get personalized recommendations</li>
              <li>Use the breeding partners tool to find compatible varieties for crossing</li>
              <li>Check yield forecasts to plan your growing season</li>
              <li>Follow the technique guides for step-by-step breeding instructions</li>
            </ol>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;