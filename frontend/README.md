# Cloud Monitor Frontend

A modern React.js frontend for the Cloud Monitor project, built with Vite and Tailwind CSS.

## Features

- **Dashboard**: Overview of cloud resources, costs, and metrics
- **Monitoring**: Real-time resource status monitoring
- **Alerts**: Active alerts management with acknowledgment
- **Billing**: Cost analysis and optimization insights
- **AI Insights**: Machine learning powered recommendations (coming soon)
- **Chaos Engineering**: Chaos testing configuration and results

## Tech Stack

- **React 18** - Modern React with hooks
- **Vite** - Fast build tool and dev server
- **Tailwind CSS** - Utility-first CSS framework
- **React Router** - Client-side routing
- **Axios** - HTTP client for API calls
- **Lucide React** - Beautiful, customizable icons

## Quick Start

### Prerequisites

- Node.js 16+ and npm
- Backend server running on http://localhost:8000

### Installation

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

### Development

The development server will start at http://localhost:5173 and automatically reload when you make changes.

### Building

```bash
npm run build
```

This creates a `dist/` folder with optimized production files.

## Project Structure

```
src/
├── components/          # React components
│   ├── Dashboard/      # Dashboard view
│   ├── Monitoring/     # Resource monitoring
│   ├── Alerts/         # Alert management
│   ├── Billing/        # Cost analysis
│   ├── AI/            # AI insights
│   └── Chaos/         # Chaos engineering
├── services/           # API service layer
├── hooks/             # Custom React hooks
├── App.jsx            # Main app component
└── main.jsx           # App entry point
```

## API Integration

The frontend communicates with the backend through the `ApiService` class, which handles:

- Health checks
- EC2 instance data
- Monitoring metrics
- Alerts and notifications
- Cost data
- Chaos test configuration

## Environment Variables

Create a `.env` file in the frontend directory to customize:

```env
VITE_API_BASE=http://localhost:8000
```

## Contributing

1. Follow the existing code style
2. Use functional components with hooks
3. Implement proper error handling
4. Add loading states for async operations
5. Test your changes before committing

## Troubleshooting

### Common Issues

- **Port conflicts**: Change the port in `vite.config.js`
- **API errors**: Ensure the backend is running and accessible
- **Build errors**: Check for syntax errors and missing dependencies

### Getting Help

- Check the browser console for errors
- Verify backend API endpoints are working
- Ensure all dependencies are installed correctly

