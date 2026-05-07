# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  time_graph.py                                     :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/07 08:34:19 by qdecross        #+#    #+#               #
#  Updated: 2026/05/07 08:35:30 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

from typing import Optional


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
