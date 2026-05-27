# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  builder.py                                        :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/07 08:28:33 by qdecross        #+#    #+#               #
#  Updated: 2026/05/19 15:13:22 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

from src.flight_network import FlightNetwork
from src.time_graph import TimeGraph, TemporalNode, TemporalEdge
from src.parsing import ZoneType


class TimeGraphBuilder:
    """Takes a flight network and transforms it into a time graph."""

    def __init__(self, flight_network: FlightNetwork, num_drone: int) -> None:
        """Initialize the builder.

        Args:
            flight_network: The spatial network layout.
            num_drone: The number of drones acting like flow constraints.
        """
        self.flight_network = flight_network
        self.num_drone = num_drone
        self.max_turns = (len(flight_network.nodes) * 2) + self.num_drone

    def build(self) -> TimeGraph:
        """Execute the building of the time graph.

        Returns:
            The created TimeGraph holding temporal node and edge networks.
        """
        time_graph = TimeGraph()

        for turn in range(self.max_turns + 1):
            for hub_name in self.flight_network.nodes:
                node = TemporalNode(hub_name, turn)
                time_graph.nodes[node.name] = node

        for turn in range(self.max_turns):
            for hub_name, physical_node in self.flight_network.nodes.items():
                if physical_node.zone_type == ZoneType.BLOCKED:
                    continue
                current_node = time_graph.nodes[f"{hub_name}_T{turn}"]
                next_node = time_graph.nodes[f"{hub_name}_T{turn + 1}"]
                if hub_name == self.flight_network.entry_node \
                        or hub_name == self.flight_network.exit_node:
                    capacity = self.num_drone
                else:
                    capacity = physical_node.max_drone \
                        if physical_node.max_drone else 1
                if hub_name == self.flight_network.exit_node:
                    current_node.max_capacity = "∞"
                else:
                    current_node.max_capacity = str(capacity)

                time_graph.add_edge(current_node, next_node, capacity)

        for connection in self.flight_network.raw_connections:
            origin, destination = connection.link
            link_capacity = connection.max_link_capacity \
                if connection.max_link_capacity else 1
            dest_zone_type = self.flight_network.nodes[destination].zone_type
            origin_zone_type = self.flight_network.nodes[origin].zone_type
            if origin_zone_type == ZoneType.BLOCKED \
                    or dest_zone_type == ZoneType.BLOCKED:
                continue
            for turn in range(self.max_turns):
                origin_node = time_graph.nodes[f"{origin}_T{turn}"]
                origin_node_next = time_graph.nodes[f"{origin}_T{turn + 1}"]
                destination_node = time_graph.nodes[f"{destination}_T"
                                                    f"{turn}"]
                destination_node_next = time_graph.nodes[f"{destination}_T"
                                                         f"{turn + 1}"]
                if dest_zone_type == ZoneType.RESTRICTED:
                    if turn + 2 <= self.max_turns:
                        connection_name = f"{origin}-{destination}"

                        transit_node = TemporalNode(connection_name, turn + 1)
                        transit_node.max_capacity = str(link_capacity)
                        transit_node.name = (f"transit_{origin}_to_"
                                             f"{destination}_T{turn + 1}")
                        time_graph.nodes[transit_node.name] = transit_node

                        dest_t_plus_2 = time_graph.nodes[f"{destination}"
                                                         f"_T{turn + 2}"]

                        time_graph.add_edge(origin_node,
                                            transit_node,
                                            link_capacity)
                        time_graph.add_edge(transit_node,
                                            dest_t_plus_2,
                                            link_capacity)

                else:
                    time_graph.add_edge(origin_node,
                                        destination_node_next,
                                        link_capacity)

                if origin_zone_type == ZoneType.RESTRICTED:
                    if turn + 2 <= self.max_turns:
                        connection_name = f"{origin}-{destination}"

                        transit_node = TemporalNode(connection_name, turn + 1)
                        transit_node.name = (f"transit_{destination}_to_"
                                             f"{origin}_T{turn + 1}")
                        time_graph.nodes[transit_node.name] = transit_node

                        origin_t_plus_2 = time_graph.nodes[f"{origin}_T"
                                                           f"{turn + 2}"]

                        time_graph.add_edge(destination_node,
                                            transit_node,
                                            link_capacity)
                        time_graph.add_edge(transit_node,
                                            origin_t_plus_2,
                                            link_capacity)
                else:

                    time_graph.add_edge(destination_node,
                                        origin_node_next,
                                        link_capacity)

        for node in time_graph.nodes.values():
            node.edges.sort(key=lambda e: self._edge_priority_score(e),
                            reverse=True)

        return time_graph

    def _edge_priority_score(self, edge: TemporalEdge) -> int:
        """Calculate a priority score for edge traversal.

        Args:
            edge: The edge to evaluate.

        Returns:
            An integer score (higher means higher priority for BFS).
        """
        if edge.origin.turn > edge.destination.turn:
            return 0

        if edge.destination.hub_name == self.flight_network.exit_node:
            return 5

        is_transit = edge.destination.hub_name not in self.flight_network.nodes
        is_wait = edge.origin.hub_name == edge.destination.hub_name

        if is_transit:
            return 3

        dest_zone = None
        if not is_wait and not is_transit:
            dest_zone = self.flight_network.nodes[
                edge.destination.hub_name].zone_type

        if not is_wait and dest_zone == ZoneType.PRIORITY:
            return 4

        if not is_wait:
            return 2
        if is_wait:
            return 1
