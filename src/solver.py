# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  solver.py                                         :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/06 09:03:37 by qdecross        #+#    #+#               #
#  Updated: 2026/05/18 10:58:01 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

from src.time_graph import TemporalNode, TemporalEdge
from typing import Optional
from collections import deque


class MaxFlowSolver():
    """An Edmonds-Karp based solver for calculating maximum flow.
    """

    def __init__(self) -> None:
        """Initialize the solver with an empty list of paths."""
        self.paths: list[list[TemporalNode]] = []

    def bfs(self, start_node: TemporalNode,
            target_hub_name: str
            ) -> tuple[dict[TemporalNode, TemporalEdge],
                       Optional[TemporalNode]]:
        """Perform a breadth-first search to find an augmenting path.

        Args:
            start_node: The starting temporal node.
            target_hub_name: The name of the destination hub.

        Returns:
            A tuple of the parent edges dict and the target node if found.
        """
        queue: deque[TemporalNode] = deque([start_node])
        visited: set[TemporalNode] = {start_node}
        parent_edge: dict[TemporalNode, TemporalEdge] = {}

        while queue:
            current_node = queue.popleft()
            if current_node.hub_name == target_hub_name:
                return parent_edge, current_node

            for edge in current_node.edges:
                if edge.remaining_capacity > 0 \
                        and edge.destination not in visited:

                    visited.add(edge.destination)
                    parent_edge[edge.destination] = edge
                    queue.append(edge.destination)

        return parent_edge, None

    def solve(self, start_node: TemporalNode,
              target_hub_name: str,
              num_drones: int) -> int:
        """Calculate the max flow and extract paths to push the drones.

        Args:
            start_node: The starting temporal node.
            target_hub_name: The destination hub.
            num_drones: The total number of drones to route.

        Returns:
            The total number of turns required.
        """

        max_flow: int = 0

        while True:
            parent_edge, target_node = self.bfs(start_node, target_hub_name)
            if target_node is None:
                break
            path_flow: int = 1
            current_node: TemporalNode = target_node
            while current_node != start_node:
                edge: TemporalEdge = parent_edge[current_node]
                assert edge.reverse_edge is not None, \
                    "Fatal: Missing reverse_edge in time graph."
                edge.flow += path_flow
                edge.reverse_edge.flow -= path_flow
                current_node = edge.origin
            max_flow += path_flow

        self.paths = self.extract_paths(start_node, num_drones)

        turns_required: int = 0

        for path in self.paths:
            for node in path:
                if node.hub_name == target_hub_name:
                    if node.turn > turns_required:
                        turns_required = node.turn
                    break

        return turns_required

    def extract_paths(self, start_node: TemporalNode,
                      num_drones: int) -> list[list[TemporalNode]]:
        """Reconstruct drone paths based on the flow calculated.

        Args:
            start_node: The entry node.
            num_drones: The total number of drone paths to extract.

        Returns:
            A list of node sequences, one for each drone path.
        """

        paths: list[list[TemporalNode]] = []

        for _ in range(num_drones):
            current_path: list[TemporalNode] = [start_node]
            current_node: TemporalNode = start_node

            while True:
                for edge in current_node.edges:
                    if edge.flow > 0:
                        current_path.append(edge.destination)
                        edge.flow -= 1
                        current_node = edge.destination
                        break
                else:
                    break

            if len(current_path) > 1:
                paths.append(current_path)

        return paths
