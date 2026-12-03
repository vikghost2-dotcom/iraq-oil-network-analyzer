from dataclasses import dataclass, field
from typing import List


@dataclass
class Asset:
    id: str
    name: str
    asset_type: str  # Field | Refinery | Crossing
    region: str
    lat: float
    lon: float
    capacity_bpd: int
    status: str = "Active"


@dataclass
class SupplyRoute:
    id: str
    name: str
    origin_id: str
    destination_id: str
    route_type: str  # Official | Unofficial
    transport_mode: str  # Pipeline | Truck | River
    volume_bpd: int
    risk_level: str = "Low"  # Low | Medium | High
    waypoints: List[tuple] = field(default_factory=list)


class OilSupplyNetwork:
    def __init__(self):
        self.assets: List[Asset] = []
        self.routes: List[SupplyRoute] = []

    def add_asset(self, asset: Asset) -> None:
        self.assets.append(asset)

    def add_route(self, route: SupplyRoute) -> None:
        self.routes.append(route)

    def get_asset_by_id(self, asset_id: str):
        for asset in self.assets:
            if asset.id == asset_id:
                return asset
        return None

    def filter_assets(self, asset_types=None, statuses=None) -> List[Asset]:
        result = self.assets
        if asset_types:
            result = [a for a in result if a.asset_type in asset_types]
        if statuses:
            result = [a for a in result if a.status in statuses]
        return result

    def filter_routes(self, route_types=None, risk_levels=None) -> List[SupplyRoute]:
        result = self.routes
        if route_types:
            result = [r for r in result if r.route_type in route_types]
        if risk_levels:
            result = [r for r in result if r.risk_level in risk_levels]
        return result