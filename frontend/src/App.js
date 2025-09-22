import React, { useState } from 'react';
import Header from './components/Layout/Header';
import Sidebar from './components/Layout/Sidebar';
import Dashboard from './components/Dashboard/Dashboard';
import PredictionsView from './components/Predictions/PredictionsView';
import BreedingPartnersView from './components/BreedingPartners/BreedingPartnersView';
import BreedingAdviceView from './components/BreedingAdvice/BreedingAdviceView';
import YieldForecastView from './components/YieldForecast/YieldForecastView';
import TechniqueGuideView from './components/TechniqueGuide/TechniqueGuideView';
import './App.css';

function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const renderActiveComponent = () => {
    switch (activeTab) {
      case 'dashboard':
        return <Dashboard setActiveTab={setActiveTab} />;
      case 'predictions':
        return <PredictionsView />;
      case 'partners':
        return <BreedingPartnersView />;
      case 'advice':
        return <BreedingAdviceView />;
      case 'forecast':
        return <YieldForecastView />;
      case 'guide':
        return <TechniqueGuideView />;
      default:
        return <Dashboard setActiveTab={setActiveTab} />;
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <Header 
        sidebarOpen={sidebarOpen}
        setSidebarOpen={setSidebarOpen}
        activeTab={activeTab}
      />

      <div className="flex">
        {/* Sidebar */}
        <Sidebar 
          activeTab={activeTab}
          setActiveTab={setActiveTab}
          sidebarOpen={sidebarOpen}
          setSidebarOpen={setSidebarOpen}
        />

        {/* Main Content */}
        <main className="flex-1 lg:ml-64">
          <div className="min-h-screen">
            {renderActiveComponent()}
          </div>
        </main>
      </div>
    </div>
  );
}

export default App;