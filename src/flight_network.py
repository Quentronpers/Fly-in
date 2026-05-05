# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  flight_network.py                                 :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/05 08:53:17 by qdecross        #+#    #+#               #
#  Updated: 2026/05/05 12:35:45 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

from src.parsing import MapNode, Connection


class FlightNetwork():

    def __init__(self,
                 nodes: dict[str, MapNode],
                 connections: list[Connection],
                 entry_node: str,
                 exit_node: str
                 ) -> None:
        """Initialize the flight network with nodes and connections.

        Args:
            nodes: A dictionary mapping node names to MapNode instances.
            connections: A list of Connection instances.
            entry_node: The name of the entry node.
            exit_node: The name of the exit node.
        """
        self.nodes = nodes
        self.raw_connections = connections
        self.entry_node = entry_node
        self.exit_node = exit_node
        self.graph: dict[str, list[str]] = {}
        self._build_graph()
        self.rasterize_all_connections()

    def _build_graph(self) -> None:
        """Construct an adjacency list representation of the network."""
        for connection in self.raw_connections:
            origin, destination = connection.link
            if origin not in self.graph:
                self.graph[origin] = []
            self.graph[origin].append(destination)
            if destination not in self.graph:
                self.graph[destination] = []
            self.graph[destination].append(origin)

    def max_coord(self) -> tuple[int, int]:
        """Calculate the maximum x and y coordinates among all nodes.

        Returns:
            A tuple (max_x, max_y) representing the maximum coordinates.
        """
        max_x = max(node.x_coordinate for node in self.nodes.values())
        max_y = max(node.y_coordinate for node in self.nodes.values())
        return max_x, max_y

    def rasterize_all_connections(self) -> None:
        """Calculate the rasterized path between two nodes
        using Bresenham's algorithm.

        Args:
            raw_connection: The connection for which to calculate the
            rasterized path.

        Returns:
            A list of (x, y) tuples representing the rasterized path.
        """
        for connection in self.raw_connections:
            origin_name, destination_name = connection.link
            origin_node = self.nodes[origin_name]
            destination_node = self.nodes[destination_name]
            x1, y1 = origin_node.x_coordinate, origin_node.y_coordinate
            x2, y2 = destination_node.x_coordinate, \
                destination_node.y_coordinate
            path = []
            dx = abs(x2 - x1)
            dy = abs(y2 - y1)
            sx = 1 if x1 < x2 else -1
            sy = 1 if y1 < y2 else -1
            err = dx - dy
            while True:
                path.append((x1, y1))
                if x1 == x2 and y1 == y2:
                    break
                err2 = err * 2
                if err2 > -dy:
                    err -= dy
                    x1 += sx
                if err2 < dx:
                    err += dx
                    y1 += sy
            connection.path_tiles = path
