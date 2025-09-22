# Plant Breeding Recommendations Frontend

A farmer-friendly React application for AI-powered plant breeding recommendations and yield predictions.

## Features

### 🌱 Plant Predictions
- AI-powered predictions for plant performance
- Multi-trait analysis with breeding recommendations
- Customizable growing conditions
- Real-time results with confidence scores

### 👥 Breeding Partners
- Find optimal breeding partners for genotypes
- Single-trait and multi-trait compatibility analysis
- Detailed breeding method recommendations
- Success rate predictions

### 💡 Breeding Advice
- Personalized breeding recommendations
- Expert guidance based on experience level
- Yield forecasting with productivity gains
- Trait analysis and improvement suggestions

### 📊 Yield Forecast
- Detailed yield predictions
- Productivity gain analysis
- Harvest time estimates
- Confidence intervals and assumptions

### 📚 Technique Guide
- Step-by-step breeding instructions
- Experience-level appropriate guidance
- Required resources and materials
- Success tips and best practices

## Technology Stack

- **React 18** - Modern React with hooks
- **Tailwind CSS** - Utility-first CSS framework
- **Lucide React** - Beautiful icons
- **Axios** - HTTP client for API calls
- **Recharts** - Charts and data visualization

## Getting Started

### Prerequisites

- Node.js 16+ and npm
- Backend API running on `http://localhost:8000`

### Installation

1. Clone the repository and navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm start
```

4. Open [http://localhost:3000](http://localhost:3000) in your browser

### Environment Variables

Create a `.env` file in the frontend directory:

```env
REACT_APP_API_URL=http://localhost:8000
REACT_APP_VERSION=1.0.0
```

## Project Structure

```
frontend/
├── public/
│   ├── index.html
│   └── favicon.ico
├── src/
│   ├── components/
│   │   ├── BreedingAdvice/
│   │   │   └── BreedingAdviceView.js
│   │   ├── BreedingPartners/
│   │   │   └── BreedingPartnersView.js
│   │   ├── Common/
│   │   │   ├── ErrorMessage.js
│   │   │   └── LoadingSpinner.js
│   │   ├── Dashboard/
│   │   │   └── Dashboard.js
│   │   ├── Forms/
│   │   │   └── GrowingConditionsForm.js
│   │   ├── Layout/
│   │   │   ├── Header.js
│   │   │   └── Sidebar.js
│   │   ├── Predictions/
│   │   │   └── PredictionsView.js
│   │   ├── TechniqueGuide/
│   │   │   └── TechniqueGuideView.js
│   │   └── YieldForecast/
│   │       └── YieldForecastView.js
│   ├── services/
│   │   └── api.js
│   ├── App.js
│   ├── App.css
│   ├── index.js
│   └── index.css
├── tailwind.config.js
├── postcss.config.js
└── package.json
```

## API Integration

The frontend connects to the backend API with the following endpoints:

- `GET /health` - Health check
- `GET /artifacts` - System status
- `GET /predictions` - Plant predictions with breeding recommendations
- `GET /predictions/multi` - Multi-trait predictions
- `GET /best_partners` - Breeding partner recommendations
- `GET /best_partners_multi` - Multi-trait partner analysis
- `POST /breeding_advice` - Comprehensive breeding advice
- `GET /yield_forecast` - Yield predictions
- `GET /technique_guide` - Step-by-step breeding guides

## Component Architecture

### Layout Components
- **Header**: Navigation and system status
- **Sidebar**: Main navigation menu
- **Dashboard**: Overview and quick actions

### Feature Components
- **PredictionsView**: Plant performance predictions
- **BreedingPartnersView**: Partner compatibility analysis
- **BreedingAdviceView**: Personalized recommendations
- **YieldForecastView**: Yield and productivity predictions
- **TechniqueGuideView**: Step-by-step instructions

### Shared Components
- **LoadingSpinner**: Loading states
- **ErrorMessage**: Error handling with retry
- **GrowingConditionsForm**: Reusable form for conditions

## Styling

The application uses Tailwind CSS with a farmer-friendly design:

- **Green tones**: Primary actions and success states
- **Earth tones**: Natural, agricultural feel
- **Clear typography**: Easy to read for all experience levels
- **Responsive design**: Works on desktop, tablet, and mobile
- **Accessibility**: WCAG compliant with proper contrast and focus states

## User Experience

### Farmer-Friendly Design
- Simple, intuitive navigation
- Clear language avoiding technical jargon
- Visual indicators for confidence and success rates
- Step-by-step guidance for complex processes
- Contextual help and tips

### Responsive Features
- Mobile-first design
- Touch-friendly interface
- Optimized for various screen sizes
- Fast loading with progressive enhancement

## Development

### Available Scripts

- `npm start` - Start development server
- `npm build` - Build for production
- `npm test` - Run test suite
- `npm eject` - Eject from Create React App

### Code Style

- ESLint configuration for React
- Prettier for code formatting
- Consistent component structure
- Proper error handling and loading states

### Testing

- Jest and React Testing Library
- Component unit tests
- Integration tests for API calls
- Accessibility testing

## Deployment

### Production Build

```bash
npm run build
```

This creates an optimized production build in the `build` folder.

### Environment Configuration

For production deployment, set:

```env
REACT_APP_API_URL=https://your-api-domain.com
```

### Hosting Options

- **Netlify**: Automatic deployments from Git
- **Vercel**: Optimized for React applications
- **AWS S3 + CloudFront**: Scalable static hosting
- **Docker**: Containerized deployment

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Performance

- Code splitting for optimal loading
- Lazy loading of components
- Optimized images and assets
- Service worker for caching (production)

## Accessibility

- WCAG 2.1 AA compliance
- Keyboard navigation support
- Screen reader compatibility
- High contrast mode support
- Focus management

## Contributing

1. Follow the existing code style
2. Add tests for new features
3. Update documentation
4. Ensure accessibility compliance
5. Test on multiple devices and browsers

## License

This project is licensed under the MIT License.

## Support

For support and questions:
- Check the API documentation
- Review component documentation
- Test with the backend API endpoints
- Verify environment configuration