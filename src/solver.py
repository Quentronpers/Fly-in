# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  solver.py                                         :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/06 09:03:37 by qdecross        #+#    #+#               #
#  Updated: 2026/05/06 10:11:37 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

from typing import Optional
from collections import deque


class TemporalNode():

    def __init__(self, hub_name: str, turn: int) -> None:
        self.hub_name: str = hub_name
        self.turn: int = turn
        self.name: str = f"{hub_name}_T{turn}"
        self.edges: list['TemporalEdge'] = []

    def __repr__(self) -> str:
        return self.name


class TemporalEdge():

    def __init__(self, origin: TemporalNode,
                 destination: TemporalNode,
                 capacity: int) -> None:

        self.origin: TemporalNode = origin
        self.destination: TemporalNode = destination
        self.capacity: int = capacity
        self.flow: int = 0
        self.reverse_edge: Optional['TemporalEdge'] = None

    @property
    def remaining_capacity(self) -> int:
        return self.capacity - self.flow


class TimeGraph():

    def __init__(self) -> None:
        self.nodes: dict[str, TemporalNode] = {}
        self.edges: list[TemporalEdge] = []

    def add_edge(self, origin: TemporalNode,
                 destination: TemporalNode,
                 capacity: int) -> None:
        forward_edge = TemporalEdge(origin,
                                    destination,
                                    capacity)
        reverse_edge = TemporalEdge(destination,
                                    origin,
                                    0)
        forward_edge.reverse_edge = reverse_edge
        reverse_edge.reverse_edge = forward_edge
        origin.edges.append(forward_edge)
        destination.edges.append(reverse_edge)


class MaxFlowSolver():

    def __init__(self) -> None:
        pass

    def bfs(self, start_node: TemporalNode,
            target_hub_name: str
            ) -> tuple[dict[TemporalNode, TemporalEdge],
                       Optional[TemporalNode]]:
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
              target_hub_name: str) -> int:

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
        return max_flow

    def extract_paths(self, start_node: TemporalNode,
                      num_drones: int) -> list[list[TemporalNode]]:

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
