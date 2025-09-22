import React from 'react';
import { Sprout, Menu, X } from 'lucide-react';

const Header = ({ sidebarOpen, setSidebarOpen }) => {
  return (
    <header className="bg-white shadow-sm border-b border-green-100">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          {/* Logo and Title */}
          <div className="flex items-center">
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="p-2 rounded-md text-green-600 hover:bg-green-50 lg:hidden"
            >
              {sidebarOpen ? <X size={24} /> : <Menu size={24} />}
            </button>
            <div className="flex items-center ml-2 lg:ml-0">
              <Sprout className="h-8 w-8 text-green-600" />
              <div className="ml-3">
                <h1 className="text-xl font-bold text-green-800">
                  Plant Breeding Assistant
                </h1>
                <p className="text-sm text-green-600 hidden sm:block">
                  Smart breeding recommendations for better crops
                </p>
              </div>
            </div>
          </div>

          {/* Status Indicator */}
          <div className="flex items-center space-x-4">
            <div className="flex items-center">
              <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
              <span className="ml-2 text-sm text-green-700 hidden sm:inline">
                System Online
              </span>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;