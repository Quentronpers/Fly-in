# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  time_graph.py                                     :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/07 08:34:19 by qdecross        #+#    #+#               #
#  Updated: 2026/05/18 10:57:43 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

from typing import Optional


class TemporalNode():
    """A node in the time-expanded graph representing a hub at a specific turn.
    """

    def __init__(self, hub_name: str, turn: int) -> None:
        """Initialize a temporal node.

        Args:
            hub_name: The name of the hub this node represents.
            turn: The time step or turn this node exists at.
        """
        self.hub_name: str = hub_name
        self.turn: int = turn
        self.name: str = f"{hub_name}_T{turn}"
        self.edges: list['TemporalEdge'] = []
        self.max_capacity: str = "1"

    def __repr__(self) -> str:
        """Return the string representation of the node."""
        return self.name


class TemporalEdge():
    """A directed edge in the time-expanded graph representing flow capacity.
    """

    def __init__(self, origin: TemporalNode,
                 destination: TemporalNode,
                 capacity: int) -> None:
        """Initialize a temporal edge.

        Args:
            origin: The source temporal node.
            destination: The target temporal node.
            capacity: The maximum capacity of this edge.
        """

        self.origin: TemporalNode = origin
        self.destination: TemporalNode = destination
        self.capacity: int = capacity
        self.flow: int = 0
        self.reverse_edge: Optional['TemporalEdge'] = None

    @property
    def remaining_capacity(self) -> int:
        """The available capacity remaining on this edge."""
        return self.capacity - self.flow


class TimeGraph():
    """A time-expanded graph modeling hubs and connections over time.
    """

    def __init__(self) -> None:
        """Initialize an empty time graph."""
        self.nodes: dict[str, TemporalNode] = {}
        self.edges: list[TemporalEdge] = []

    def add_edge(self, origin: TemporalNode,
                 destination: TemporalNode,
                 capacity: int) -> None:
        """Add a directed edge with a given capacity, and its residual edge.

        Args:
            origin: The source node.
            destination: The specified destination node.
            capacity: The directed link capacity.
        """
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
