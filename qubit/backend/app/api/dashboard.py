"""Dashboard data endpoints for OCC Dashboard"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
import csv
import os
from pathlib import Path

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])

# Path to CSV data files (will be in occ-dashboard/public/data)
# Resolve path relative to backend directory
_backend_dir = Path(__file__).parent.parent.parent
DASHBOARD_DATA_PATH = _backend_dir.parent / "occ-dashboard" / "public" / "data"


def load_csv_data(filename: str) -> List[dict]:
    """Load data from CSV file"""
    filepath = DASHBOARD_DATA_PATH / filename
    if not filepath.exists():
        # Return empty list if file doesn't exist
        return []
    
    data = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                data.append(dict(row))
    except Exception as e:
        print(f"Error loading {filename}: {e}")
        return []
    
    return data


@router.get("/categories")
async def get_categories():
    """Get all categories"""
    categories = load_csv_data("categories.csv")
    if not categories:
        # Return default categories if CSV not found
        return [
            {"id": "payment-integrity", "name": "Payment Integrity", "color": "#3B82F6", "description": "Monitor payment accuracy and fraud detection"},
            {"id": "provider-performance", "name": "Provider Performance", "color": "#10B981", "description": "Track provider quality and efficiency metrics"},
            {"id": "cost-management", "name": "Cost Management", "color": "#F59E0B", "description": "Analyze cost trends and optimization opportunities"},
            {"id": "quality-metrics", "name": "Quality Metrics", "color": "#EF4444", "description": "Measure care quality and patient outcomes"}
        ]
    return categories


@router.get("/dashboard-tiles")
async def get_dashboard_tiles(
    category: Optional[str] = Query(None, description="Filter by category"),
    sort: Optional[str] = Query("featured", description="Sort option: featured, alphabetical, recent, usage")
):
    """Get dashboard tiles with optional filtering and sorting"""
    tiles = load_csv_data("dashboard_tiles.csv")
    additional_tiles = load_csv_data("additional_dashboard_tiles.csv")
    all_tiles = tiles + additional_tiles
    
    # Apply category filter
    if category and category != "all":
        all_tiles = [t for t in all_tiles if t.get("category") == category]
    
    # Convert string booleans and numbers
    for tile in all_tiles:
        tile["is_featured"] = tile.get("is_featured", "false").lower() == "true"
        tile["usage_count"] = int(tile.get("usage_count", 0))
        if tile.get("last_accessed"):
            tile["last_accessed"] = tile["last_accessed"]
    
    # Apply sorting
    if sort == "featured":
        all_tiles.sort(key=lambda x: (not x.get("is_featured", False), -x.get("usage_count", 0)))
    elif sort == "alphabetical":
        all_tiles.sort(key=lambda x: x.get("title", ""))
    elif sort == "recent":
        all_tiles.sort(key=lambda x: x.get("last_accessed", "") or "", reverse=True)
    elif sort == "usage":
        all_tiles.sort(key=lambda x: x.get("usage_count", 0), reverse=True)
    
    return all_tiles


@router.get("/dashboard-tiles/{tile_id}/metrics")
async def get_tile_metrics(tile_id: str):
    """Get metrics for a specific tile"""
    all_metrics = load_csv_data("tile_metrics.csv")
    additional_metrics = load_csv_data("additional_metrics.csv")
    combined_metrics = all_metrics + additional_metrics
    
    tile_metrics = [m for m in combined_metrics if m.get("tile_id") == tile_id]
    return tile_metrics


@router.get("/tile-metrics")
async def get_all_tile_metrics():
    """Get all tile metrics"""
    all_metrics = load_csv_data("tile_metrics.csv")
    additional_metrics = load_csv_data("additional_metrics.csv")
    return all_metrics + additional_metrics


@router.post("/dashboard-tiles/{tile_id}/usage")
async def update_tile_usage(tile_id: str):
    """Update tile usage count (mock implementation)"""
    # TODO: Implement actual usage tracking
    return {"success": True, "tile_id": tile_id, "message": "Usage updated"}


@router.get("/todays-signals")
async def get_todays_signals():
    """Get today's signals"""
    signals = load_csv_data("todays_signals.csv")
    return signals


@router.get("/provider-proforma/kpis")
async def get_provider_kpis():
    """Get provider proforma KPIs"""
    kpis = load_csv_data("provider_proforma_kpis.csv")
    # Convert numeric fields
    for kpi in kpis:
        if kpi.get("index"):
            try:
                kpi["index"] = int(kpi["index"])
            except:
                kpi["index"] = 0
    return kpis


@router.get("/provider-proforma/entities")
async def get_provider_entities():
    """Get provider entities"""
    entities = load_csv_data("provider_entities.csv")
    # Convert numeric fields
    for entity in entities:
        if entity.get("volume"):
            try:
                entity["volume"] = int(entity["volume"])
            except:
                entity["volume"] = 0
        if entity.get("denial_rate"):
            try:
                entity["denial_rate"] = float(entity["denial_rate"].replace("%", ""))
            except:
                entity["denial_rate"] = 0.0
        if entity.get("spend_per_claim"):
            try:
                entity["spend_per_claim"] = float(entity["spend_per_claim"].replace("$", ""))
            except:
                entity["spend_per_claim"] = 0.0
        if entity.get("opportunity"):
            try:
                opp_str = entity["opportunity"]
                if "M" in opp_str:
                    entity["opportunity"] = float(opp_str.replace("M", "")) * 1000000
                else:
                    entity["opportunity"] = float(opp_str)
            except:
                entity["opportunity"] = 0.0
        if entity.get("badges"):
            entity["badges"] = [b.strip() for b in entity["badges"].split(",") if b.strip()]
    return entities


@router.get("/provider-proforma/chart-data")
async def get_chart_data():
    """Get chart data"""
    chart_data = load_csv_data("chart_data.csv")
    # Convert numeric fields
    for point in chart_data:
        for key, value in point.items():
            if key != "month" and value:
                try:
                    point[key] = float(value)
                except:
                    point[key] = 0.0
    return chart_data


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "OK",
        "timestamp": __import__("datetime").datetime.now().isoformat(),
        "dataLoaded": {
            "categories": len(load_csv_data("categories.csv")),
            "dashboardTiles": len(load_csv_data("dashboard_tiles.csv")),
            "additionalTiles": len(load_csv_data("additional_dashboard_tiles.csv")),
            "metrics": len(load_csv_data("tile_metrics.csv")) + len(load_csv_data("additional_metrics.csv")),
            "signals": len(load_csv_data("todays_signals.csv")),
            "kpis": len(load_csv_data("provider_proforma_kpis.csv")),
            "entities": len(load_csv_data("provider_entities.csv")),
            "chartData": len(load_csv_data("chart_data.csv"))
        }
    }

