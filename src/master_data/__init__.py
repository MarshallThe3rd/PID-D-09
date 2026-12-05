"""Pure-Python master-data validation and effective-time access helpers.

This package does not define persistence, a wire format, or device-ID naming.
Effective periods are interpreted as half-open intervals by this access layer.
"""

from .effective import EffectiveConfigurationRegistry, EffectiveVersion
from .models import (
    AlertThresholds,
    ConfigurationValidationError,
    CropDefaults,
    CropStage,
    MasterDefaults,
    RainfallBounds,
    RainfallDefaults,
    RecommendationDefaults,
    SiteDefaults,
    SoilDefaults,
    ValveDefaults,
    approved_defaults,
)
from .topology import Device, DeviceType, Topology, TopologyValidationError, Zone

__all__ = [
    "AlertThresholds",
    "ConfigurationValidationError",
    "CropDefaults",
    "CropStage",
    "Device",
    "DeviceType",
    "EffectiveConfigurationRegistry",
    "EffectiveVersion",
    "MasterDefaults",
    "RainfallBounds",
    "RainfallDefaults",
    "RecommendationDefaults",
    "SiteDefaults",
    "SoilDefaults",
    "Topology",
    "TopologyValidationError",
    "ValveDefaults",
    "Zone",
    "approved_defaults",
]
