# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  parsing.py                                        :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/04 13:18:05 by qdecross        #+#    #+#               #
#  Updated: 2026/05/18 10:23:05 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

from pydantic import BaseModel, Field, field_validator
from typing import Optional, Literal
from enum import Enum


class DroneNumber(BaseModel):
    """Model containing the number of drones to be simulated."""
    drone_number: int

    @field_validator("drone_number")
    @classmethod
    def validate_positive(cls, value: int) -> int:
        """Ensure the number of drones is strictly positive.

        Args:
            value: The parsed number of drones.

        Returns:
            The validated number of drones.

        Raises:
            ValueError: If the number is less than or equal to 0.
        """
        if value <= 0:
            raise ValueError("The number of drones must "
                             "be a positive integer.")
        return value


class ZoneType(str, Enum):
    """Enumeration of possible zone types for map nodes."""
    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


class MapNode(BaseModel):
    """Represents a node on the map.

    Attributes:
        name: Unique identifier of the node.
        x_coordinate: X position (integer).
        y_coordinate: Y position (integer).
        color: Optional color name or code.
        zone_type: Optional zone classification.
        max_drone: Optional maximum number of drones allowed at this node.
    """
    name: str
    x_coordinate: int
    y_coordinate: int
    color: Optional[str]
    zone_type: Optional[ZoneType] = Field(
        default=ZoneType.NORMAL
    )
    max_drone: Optional[int]

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        """Ensure the zone name does not contain forbidden characters."""
        if "-" in value:
            raise ValueError(f"Zone name '{value}' contains a dash ('-'), "
                             "which is forbidden.")
        if " " in value:
            raise ValueError(f"Zone name '{value}' contains a space, "
                             "which is forbidden.")
        return value


class Connection(BaseModel):
    """Represents a directed connection (link) between two map nodes.

    Attributes:
        name: Literal string 'connection'.
        link: Tuple of (origin_name, destination_name).
        max_link_capacity: Optional integer capacity for the link.
    """
    name: Literal["connection"] = Field(
        default="connection",
        )
    link: tuple[str, str]
    max_link_capacity: Optional[int] | None = None
    path_tiles: list[tuple[int, int]] | None = None

    @field_validator("link")
    @classmethod
    def validate_link(cls, value: tuple[str, str]) -> tuple[str, str]:
        """Ensure both origin and destination in a link are non-empty.

        Raises:
            ValueError: If either the origin or destination is empty.
        """
        origin, destination = value
        if not origin or not destination:
            raise ValueError("Both origin and destination must be non-empty")
        return origin, destination


class MapParser():
    """Parser and container for map nodes and connections.

    Stores parsed nodes, connections, entry and exit node names, and the
    total number of drones. Provides methods to load a textual map file and
    parse its directives into MapNode and Connection models.
    """
    def __init__(self) -> None:
        """Initialize empty containers for nodes and connections."""
        self.nodes: dict[str, MapNode] = {}
        self.connections: list[Connection] = []
        self._seen_links: set[tuple[str, str]] = set()
        self.entry_node: str | None = None
        self.exit_node: str | None = None
        self.drone_number: int | None = None

    def get_entry_node(self) -> str:
        """Type-safe getter for the entry node."""
        if self.entry_node is None:
            raise ValueError("Map error: start_hub is missing!")
        return self.entry_node

    def get_exit_node(self) -> str:
        """Type-safe getter for the exit node."""
        if self.exit_node is None:
            raise ValueError("Map error: end_hub is missing!")
        return self.exit_node

    def load_from_file(self, filepath: str) -> None:
        """Load and parse map definitions from a file.

        Each non-empty, non-comment line is dispatched to an internal parser.
        On file not found or parsing errors, the function prints an error and
        exits the process.
        """
        try:
            with open(filepath, 'r') as file:
                first_line = ""
                for line in file:
                    clean_line = line.strip()
                    if clean_line and not clean_line.startswith("#"):
                        first_line = clean_line
                        break

                if not first_line.startswith("nb_drones"):
                    raise ValueError("The first non-empty, non-comment"
                                     " line must start with 'nb_drones' "
                                     "to specify the number of drones.")

                self._dispatch(first_line)

                for line in file:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        self._dispatch(line)

        except FileNotFoundError:
            raise FileNotFoundError(f"File '{filepath}' not found. "
                                    "Please check the file path.")
        except ValueError as ve:
            raise ValueError(f"Parsing error: {ve}")
        except Exception as e:
            raise Exception(f"An unexpected error occurred while parsing: {e}")

    def _parse_node(self, line: str) -> MapNode:
        """Parse a node definition line and return a MapNode instance.

        Supports optional properties within square brackets:
        color=..., zone=..., max_drones=...
        """
        parts = line.split()
        name = parts[1]
        x_coordinate = int(parts[2])
        y_coordinate = int(parts[3])
        color = None
        zone_type = None
        max_drone = None

        if len(parts) > 4:
            joined_optional = " ".join(parts[4:])
            joined_optional = joined_optional.strip("[]")
            joined_optional_parts = joined_optional.split()
            for part in joined_optional_parts:
                if part.startswith("color="):
                    color = part.split("=")[1]
                elif part.startswith("zone="):
                    zone_type = part.split("=")[1]
                elif part.startswith("max_drones="):
                    max_drone = int(part.split("=")[1])

        return MapNode(
            name=name,
            x_coordinate=x_coordinate,
            y_coordinate=y_coordinate,
            color=color,
            zone_type=ZoneType(zone_type) if zone_type else None,
            max_drone=max_drone
        )

    def _dispatch(self, line: str) -> None:
        """Dispatch a single directive line to the appropriate handler.

        Recognized directives: nb_drones, start_hub, hub, end_hub, connection.
        Raises:
            ValueError: If the line format is unrecognized.
        """
        if line.startswith("nb_drones"):
            self.drone_number = int(line.split()[1])

        elif line.startswith("start_hub"):
            if self.entry_node is not None:
                raise ValueError("Multiple start_hub definitions detected.")
            self.entry_node = line.split()[1]
            new_node = self._parse_node(line)
            self.nodes[new_node.name] = new_node

        elif line.startswith("hub"):
            new_node = self._parse_node(line)
            if new_node.name in self.nodes:
                raise ValueError(f"Duplicate hub name '{new_node.name}'"
                                 " detected.")
            self.nodes[new_node.name] = new_node

        elif line.startswith("end_hub"):
            if self.exit_node is not None:
                raise ValueError("Multiple end_hub definitions detected.")
            self.exit_node = line.split()[1]
            new_node = self._parse_node(line)
            self.nodes[new_node.name] = new_node

        elif line.startswith("connection"):
            origin, destination = line.split()[1].split("-")
            link_key: tuple[str, str] = (min(origin, destination),
                                         max(origin, destination))
            if link_key in self._seen_links:
                raise ValueError(f"Duplicate connection between '{origin}' and"
                                 f" '{destination}' detected.")
            self._seen_links.add(link_key)
            if len(line.split()) > 2:
                raw_capacity = line.split()[2].strip("[]")
                max_link_capacity = int(raw_capacity.split("=")[1])
                self.connections.append(Connection(
                    link=(origin, destination),
                    max_link_capacity=max_link_capacity
                ))
            else:
                self.connections.append(Connection(
                    link=(origin, destination)
                ))
        else:
            raise ValueError(f"Unknown line format: {line}")
