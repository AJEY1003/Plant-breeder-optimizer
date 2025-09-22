import React from 'react';
import { 
  Home, 
  Search, 
  Users, 
  TrendingUp, 
  BookOpen, 
  Settings,
  Lightbulb,
  BarChart3
} from 'lucide-react';

const Sidebar = ({ activeTab, setActiveTab, sidebarOpen, setSidebarOpen }) => {
  const menuItems = [
    { id: 'dashboard', label: 'Dashboard', icon: Home, description: 'Overview and quick actions' },
    { id: 'predictions', label: 'Plant Predictions', icon: Search, description: 'Find best performing varieties' },
    { id: 'partners', label: 'Breeding Partners', icon: Users, description: 'Find compatible breeding pairs' },
    { id: 'forecast', label: 'Yield Forecast', icon: TrendingUp, description: 'Predict harvest outcomes' },
    { id: 'advice', label: 'Breeding Advice', icon: Lightbulb, description: 'Get personalized recommendations' },
    { id: 'guide', label: 'Technique Guide', icon: BookOpen, description: 'Step-by-step breeding instructions' },
    { id: 'analytics', label: 'Analytics', icon: BarChart3, description: 'View detailed analysis' },
  ];

  const handleItemClick = (itemId) => {
    setActiveTab(itemId);
    // Close sidebar on mobile after selection
    if (window.innerWidth < 1024) {
      setSidebarOpen(false);
    }
  };

  return (
    <>
      {/* Overlay for mobile */}
      {sidebarOpen && (
        <div 
          className="fixed inset-0 bg-black bg-opacity-50 z-20 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}
      
      {/* Sidebar */}
      <div className={`
        fixed inset-y-0 left-0 z-30 w-64 bg-white shadow-lg transform transition-transform duration-300 ease-in-out
        lg:translate-x-0 lg:static lg:inset-0
        ${sidebarOpen ? 'translate-x-0' : '-translate-x-full'}
      `}>
        <div className="flex flex-col h-full">
          {/* Navigation */}
          <nav className="flex-1 px-4 py-6 space-y-2">
            <div className="mb-6">
              <h2 className="text-xs font-semibold text-green-600 uppercase tracking-wide mb-3">
                Navigation
              </h2>
            </div>
            
            {menuItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              
              return (
                <button
                  key={item.id}
                  onClick={() => handleItemClick(item.id)}
                  className={`
                    w-full flex items-center px-3 py-3 text-left rounded-lg transition-all duration-200
                    ${isActive 
                      ? 'bg-green-100 text-green-800 border-l-4 border-green-600' 
                      : 'text-gray-700 hover:bg-green-50 hover:text-green-700'
                    }
                  `}
                >
                  <Icon className={`h-5 w-5 mr-3 ${isActive ? 'text-green-600' : 'text-gray-500'}`} />
                  <div className="flex-1">
                    <div className="font-medium">{item.label}</div>
                    <div className="text-xs text-gray-500 mt-1">{item.description}</div>
                  </div>
                </button>
              );
            })}
          </nav>

          {/* Footer */}
          <div className="p-4 border-t border-green-100">
            <div className="bg-green-50 rounded-lg p-3">
              <div className="flex items-center">
                <Lightbulb className="h-5 w-5 text-green-600 mr-2" />
                <div>
                  <div className="text-sm font-medium text-green-800">
                    Need Help?
                  </div>
                  <div className="text-xs text-green-600">
                    Check our guides and tips
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
};

export default Sidebar;