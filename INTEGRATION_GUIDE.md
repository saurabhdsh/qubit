# QuBit OCC Dashboard Integration Guide

## Overview

The `occ-dashboard` React application has been fully integrated with the QuBit Python backend. The old Node.js Express backend has been removed, and all data is now served through the QuBit FastAPI backend.

## Architecture

```
QuBit System
├── backend/          # Python FastAPI backend (port 8000)
│   ├── app/
│   │   ├── api/
│   │   │   ├── main.py      # Main API with QuBit endpoints
│   │   │   └── dashboard.py  # Dashboard data endpoints
│   │   ├── agents/          # LangGraph agentic layer
│   │   └── ...
│   └── ...
└── occ-dashboard/   # React frontend (port 3000)
    ├── src/
    │   ├── services/
    │   │   ├── api.ts              # QuBit backend API client
    │   │   ├── staticDataService.ts # CSV fallback
    │   │   └── smartDataService.ts  # Auto-selects API or static
    │   └── ...
    └── ...
```

## Integration Points

### Backend Endpoints (QuBit API)

All dashboard data is served from the QuBit backend at `http://localhost:8000/api/dashboard/`:

- `GET /api/dashboard/categories` - Dashboard categories
- `GET /api/dashboard/dashboard-tiles` - Dashboard tiles with filtering/sorting
- `GET /api/dashboard/dashboard-tiles/{tile_id}/metrics` - Tile metrics
- `GET /api/dashboard/tile-metrics` - All tile metrics
- `GET /api/dashboard/todays-signals` - Today's signals
- `GET /api/dashboard/provider-proforma/kpis` - Provider KPIs
- `GET /api/dashboard/provider-proforma/entities` - Provider entities
- `GET /api/dashboard/provider-proforma/chart-data` - Chart data
- `POST /api/dashboard/dashboard-tiles/{tile_id}/usage` - Update tile usage
- `GET /api/dashboard/health` - Health check

### QuBit Agentic Endpoints

The dashboard can also access QuBit agentic workflow endpoints:

- `POST /api/qubit/run-scenario` - Run agentic scenarios
- `GET /api/qubit/agents` - List all agents
- `GET /api/qubit/outcomes` - Get intervention outcomes

## Data Flow

1. **Development Mode** (localhost):
   - Frontend connects to QuBit backend at `http://localhost:8000/api`
   - Backend loads CSV data from `occ-dashboard/public/data/*.csv`
   - Real-time data from agentic workflows available

2. **Production Mode** (GitHub Pages):
   - Frontend uses static CSV data from `/public/data/*.csv`
   - No backend required for static deployment
   - Set `REACT_APP_USE_STATIC_DATA=true` to force static mode

## Setup Instructions

### 1. Start QuBit Backend

```bash
cd qubit/backend
source venv/bin/activate
python run_server.py
```

Backend will run on `http://localhost:8000`

### 2. Start OCC Dashboard

```bash
cd qubit/occ-dashboard
npm install  # First time only
npm start
```

Dashboard will run on `http://localhost:3000`

### 3. Verify Integration

- Open `http://localhost:3000`
- Check browser console for API calls
- Verify data loads from QuBit backend
- Test dashboard tiles, signals, and provider proforma

## Configuration

### Environment Variables

Create `.env` file in `occ-dashboard/`:

```bash
# QuBit Backend URL
REACT_APP_API_URL=http://localhost:8000/api

# Force static data mode (for GitHub Pages)
# REACT_APP_USE_STATIC_DATA=true
```

### CORS Configuration

The QuBit backend is configured to allow requests from:
- `http://localhost:3000`
- `http://localhost:3001`
- `http://localhost:5000`
- `http://127.0.0.1:3000`
- `http://127.0.0.1:3001`
- `http://127.0.0.1:5000`

## Data Sources

### CSV Files Location

Dashboard data CSV files are located at:
```
qubit/occ-dashboard/public/data/
├── categories.csv
├── dashboard_tiles.csv
├── additional_dashboard_tiles.csv
├── tile_metrics.csv
├── additional_metrics.csv
├── todays_signals.csv
├── provider_proforma_kpis.csv
├── provider_entities.csv
└── chart_data.csv
```

The QuBit backend reads these files when serving dashboard endpoints.

## Changes Made

### Removed
- ✅ `occ-dashboard/backend/` folder (Node.js Express server)
- ✅ Backend scripts from `package.json`

### Added
- ✅ `qubit/backend/app/api/dashboard.py` - Dashboard endpoints
- ✅ Integration with QuBit backend API
- ✅ Updated CORS configuration
- ✅ Updated API service to use QuBit backend

### Modified
- ✅ `occ-dashboard/src/services/api.ts` - Points to QuBit backend
- ✅ `occ-dashboard/src/services/smartDataService.ts` - Uses QuBit API
- ✅ `occ-dashboard/start.sh` - Updated for QuBit backend
- ✅ `occ-dashboard/package.json` - Removed backend scripts

## Testing the Integration

1. **Test Backend Health:**
   ```bash
   curl http://localhost:8000/api/dashboard/health
   ```

2. **Test Dashboard Tiles:**
   ```bash
   curl http://localhost:8000/api/dashboard/dashboard-tiles
   ```

3. **Test Categories:**
   ```bash
   curl http://localhost:8000/api/dashboard/categories
   ```

4. **Test in Browser:**
   - Open `http://localhost:3000`
   - Check Network tab for API calls
   - Verify data loads correctly

## Troubleshooting

### Dashboard shows no data
- Check if backend is running: `curl http://localhost:8000/`
- Check browser console for CORS errors
- Verify CSV files exist in `occ-dashboard/public/data/`

### CORS errors
- Verify backend CORS includes your frontend port
- Check `allow_origins` in `backend/app/api/main.py`

### API connection fails
- Verify `REACT_APP_API_URL` environment variable
- Check backend logs for errors
- Ensure backend is running on port 8000

## Next Steps

1. **Add Real Data Integration:**
   - Connect to actual data sources
   - Replace CSV loading with database queries
   - Integrate with agentic workflows for real-time signals

2. **Enhance Agentic Integration:**
   - Add scenario execution from dashboard
   - Display agent results in dashboard
   - Show real-time agent activity

3. **Add Authentication:**
   - Secure API endpoints
   - Add user authentication
   - Implement role-based access

## Support

For issues or questions:
- Check backend logs: `qubit/backend/`
- Check frontend console: Browser DevTools
- Review API documentation: `http://localhost:8000/docs`

