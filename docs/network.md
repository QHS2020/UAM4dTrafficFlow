# 3-D Airspace Network and Bottleneck Analysis

After solving, **Airspace network** constructs a directed NetworkX `DiGraph`
from all traced trajectories.

## Graph model

- **Nodes**: occupied 3-D grid cells `(i, j, k)`, with attributes:
  - `i`, `j`, `k`, `x`, `y`, `z` (cell centre);
  - `aircraft` (unique trajectories), `visits`;
  - `classes` (comma-separated OD class ids);
  - `origin_for`, `destination_for`, `is_origin`, `is_destination`.
- **Edges**: directed transitions between consecutive distinct cells along each
  trajectory; repeated cells from slot carry-over are skipped for topology.
  - `length_m`, `aircraft`, `traversals`, `classes`, `travel_time_s`.
- **`graph.graph["od_pairs"]`**: origin/destination cells, OD xy coordinates and
  aircraft counts for each OD pair.

## Bottleneck metrics

`analyze_network_bottleneck()` computes:

- length-weighted edge and node betweenness centrality;
- OD shortest-path edge counts;
- bridges and articulation points on the undirected projection;
- per-OD directed/undirected reachability, edge connectivity and minimum cuts;
- ranked `bottleneck_edges`, `bottleneck_nodes` and `primary_bottleneck`.

The dialog displays:

- **Bottleneck edges** — rank, from/to cell, betweenness, OD shortest paths,
  aircraft, traversals, classes, length, travel time, bridge flag;
- **Bottleneck nodes** — rank, cell, betweenness, aircraft, visits, classes,
  origin/destination, articulation flag;
- **OD connectivity / cuts** — per-OD reachability, edge connectivity, min-cut
  edges.

## Map layers and export

- **Add network to map** creates `UAM airspace network nodes` (`PointZ`) and
  `UAM airspace network edges` (`LineStringZ`).
- **Save network…** exports:
  - `airspace_network.graphml`
  - `airspace_network_nodes.csv`
  - `airspace_network_edges.csv`
  - `airspace_network_bottlenecks.json`
