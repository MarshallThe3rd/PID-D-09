# Open-field irrigation

This context describes the domain language used by the PID-D-09 irrigation
simulation. It distinguishes observed telemetry, derived water state, advisory
recommendations, and simulated physical delivery.

## Language

**Logical telemetry event**:
One immutable measurement record produced for one device and one event-time
interval. A retransmission is another delivery of the same logical event.
_Avoid_: message delivery, retry event.

**Event time**:
The time at which a telemetry interval ended in the simulation. It determines
windows, freshness, local calendar periods, and water-state ordering.
_Avoid_: processing time, ingestion time.

**Ingestion time**:
The time a receiving service first accepts an event. It is operational
metadata and does not change the event's identity or event time.
_Avoid_: event time.

**Zone**:
One simulated agricultural block with its assigned soil sensors, valve, and
shared weather-station mapping.
_Avoid_: bed, device group.

**Weather station assignment**:
The effective-dated relation from one shared station to the three zones that
use its weather observations. A single station event remains one logical event.
_Avoid_: duplicating the weather event per zone.

**ET₀**:
Reference evapotranspiration for the hypothetical FAO grass reference surface.
_Avoid_: crop ET.

**ETc**:
Crop evapotranspiration derived from reference ET and crop coefficient
(`ETc = Kc * ET0`).
_Avoid_: ET₀.

**Recommendation**:
An advisory record proposing irrigation for a zone. It is not a command, valve
state, or evidence that water was delivered.
_Avoid_: irrigation action, delivered irrigation.

**Actuation**:
A simulated operator-authorized valve state change and its measured flow
intervals. Actual delivered water is derived from valid, deduplicated flow.
_Avoid_: recommendation, proposed dose.

**Reconciliation bundle**:
A versioned, atomically published set of corrected delivery and dependent
historical results. Earlier result versions remain available for audit.
_Avoid_: in-place correction.
