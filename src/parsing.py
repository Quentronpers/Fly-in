# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  parsing.py                                        :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/04 13:18:05 by qdecross        #+#    #+#               #
#  Updated: 2026/05/19 15:06:41 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

from pydantic import BaseModel, Field, field_validator, ValidationError
from typing import Optional, Literal
from enum import Enum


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
    color: Optional[str] = None
    zone_type: Optional[ZoneType] = Field(
        default=ZoneType.NORMAL
    )
    max_drone: Optional[int] = None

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

    @field_validator("max_drone")
    @classmethod
    def validate_max_drone(cls, value: Optional[int]) -> Optional[int]:
        """Ensure max_drone is a non-negative integer if provided."""
        if value is not None and value < 0:
            raise ValueError("max_drone must be a non-negative integer.")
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
    max_link_capacity: Optional[int] = None
    path_tiles: list[tuple[int, int]] | None = None

    @field_validator("max_link_capacity")
    @classmethod
    def validate_link_capacity(cls, value: Optional[int]) -> Optional[int]:
        """Ensure max_link_capacity is a positive integer if provided."""
        if value is not None and value <= 0:
            raise ValueError("max_link_capacity must be a positive integer.")
        return value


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
                line_num = 0
                first_line_found = False
                for line in file:
                    line_num += 1
                    clean_line = line.strip()
                    if not clean_line or clean_line.startswith("#"):
                        continue

                    if not first_line_found:
                        if not clean_line.startswith("nb_drones"):
                            raise ValueError(f"Line {line_num}: The first "
                                             "non-empty, non-comment line "
                                             "must start with 'nb_drones' to "
                                             "specify the number"
                                             " of drones.")
                        self._dispatch(clean_line, line_num)
                        first_line_found = True
                    else:
                        self._dispatch(clean_line, line_num)

        except FileNotFoundError:
            raise FileNotFoundError(f"File '{filepath}' not found. "
                                    "Please check the file path.")
        except ValueError as ve:
            if str(ve).startswith("Line "):
                raise ValueError(str(ve))
            raise ValueError(f"Parsing error: {ve}")

    def _parse_metadata(self, metadata_str: str,
                        line_num: int) -> dict[str, str]:
        """Parse metadata and return a dictionary of key-value pairs."""
        if not (metadata_str.startswith("[") and metadata_str.endswith("]")):
            raise ValueError(f"Line {line_num}: Metadata must be enclosed in "
                             "square brackets.")
        metadata_str = metadata_str[1:-1].strip()
        result = {}
        for meta in metadata_str.split():
            if "=" not in meta:
                raise ValueError(f"Line {line_num}: Invalid metadata format "
                                 f"'{meta}'. Expected key=value.")
            key, value = meta.split("=", 1)
            result[key] = value
        return result

    def _parse_node(self, line: str, line_num: int) -> MapNode:
        """Parse a node definition line and return a MapNode instance.

        Supports optional properties within square brackets:
        color=..., zone=..., max_drones=...
        """
        parts = line.split(":", 1)
        if len(parts) != 2:
            raise ValueError(f"Line {line_num}: "
                             "Invalid node definition format. "
                             "Expected 'type name: x y [metadata]'.")
        data_parts = parts[1].strip().split(maxsplit=3)
        if len(data_parts) < 3:
            raise ValueError(f"Line {line_num}: Incomplete node definition. "
                             "Expected 'type name: x y [metadata]'.")
        name = data_parts[0]
        try:
            x_coord = int(data_parts[1])
            y_coord = int(data_parts[2])
        except ValueError:
            raise ValueError(f"Line {line_num}: Coordinates must be integers.")

        color, zone_type, max_drone = None, None, None

        if len(data_parts) > 3:
            meta_dict = self._parse_metadata(data_parts[3], line_num)
            color = meta_dict.get("color")

            raw_zone = meta_dict.get("zone")
            if raw_zone is not None:
                try:
                    zone_type = ZoneType(raw_zone)
                except ValueError:
                    raise ValueError(
                        f"Line {line_num}: Invalid zone type "
                        f"'{raw_zone}'. Valid types are: "
                        f"{', '.join(ZoneType.__members__.keys())}.")

            if "max_drones" in meta_dict:
                try:
                    max_drone = int(meta_dict["max_drones"])
                except ValueError:
                    raise ValueError(f"Line {line_num}: max_drones must be an "
                                     "integer.")
        try:
            return MapNode(name=name,
                           x_coordinate=x_coord,
                           y_coordinate=y_coord,
                           color=color,
                           zone_type=zone_type,
                           max_drone=max_drone)
        except ValidationError as e:
            raise ValueError(f"Line {line_num}: {e.errors()[0]['msg']}")

    def _dispatch(self, line: str, line_num: int) -> None:
        """Dispatch a single directive line to the appropriate handler.

        Recognized directives: nb_drones, start_hub, hub, end_hub, connection.
        Raises:
            ValueError: If the line format is unrecognized.
        """
        try:
            if line.startswith("nb_drones"):
                parts = line.split(":")
                if len(parts) != 2:
                    raise ValueError("Invalid nb_drones format. "
                                     "Expected 'nb_drones: N'.")
                self.drone_number = int(parts[1].strip())
                if self.drone_number <= 0:
                    raise ValueError("Number of drones must be "
                                     "a positive integer.")
            elif line.startswith("start_hub:") \
                    or line.startswith("end_hub:") \
                    or line.startswith("hub:"):
                new_node = self._parse_node(line, line_num)
                if new_node.name in self.nodes:
                    raise ValueError(f"Duplicate node name "
                                     f"'{new_node.name}'.")
                self.nodes[new_node.name] = new_node

                if line.startswith("start_hub:"):
                    if self.entry_node is not None:
                        raise ValueError("Multiple start_hub "
                                         "definitions found.")
                    self.entry_node = new_node.name

                if line.startswith("end_hub:"):
                    if self.exit_node is not None:
                        raise ValueError("Multiple end_hub "
                                         "definitions found.")
                    self.exit_node = new_node.name

            elif line.startswith("connection:"):
                parts = line.split(":", 1)
                if len(parts) != 2:
                    raise ValueError("Invalid connection format. "
                                     "Expected 'connection: "
                                     "origin destination "
                                     "[metadata]'.")

                data_parts = parts[1].strip().split(maxsplit=1)
                link_str = data_parts[0]
                if "-" not in link_str:
                    raise ValueError("Invalid connection link "
                                     f"format '{link_str}'. Expected "
                                     "'origin-destination'.")

                origin, destination = link_str.split("-", 1)
                if origin not in self.nodes:
                    raise ValueError(f"Connection error: origin node "
                                     f"'{origin}' is not defined.")
                if destination not in self.nodes:
                    raise ValueError(f"Connection error: destination node "
                                     f"'{destination}' is not defined.")

                link_key = (min(origin, destination), max(origin, destination))
                if link_key in self._seen_links:
                    raise ValueError(f"Duplicate connection between "
                                     f"'{origin}' and '{destination}'.")
                self._seen_links.add(link_key)

                max_cap = None
                if len(data_parts) > 1:
                    meta_dict = self._parse_metadata(data_parts[1].strip(),
                                                     line_num)
                    if "max_link_capacity" in meta_dict:
                        try:
                            max_cap = int(meta_dict["max_link_capacity"])
                        except ValueError:
                            raise ValueError("max_link_capacity "
                                             "must be an integer.")

                try:
                    self.connections.append(
                        Connection(link=(origin, destination),
                                   max_link_capacity=max_cap))
                except ValidationError as e:
                    raise ValueError(e.errors()[0]['msg'])

            else:
                raise ValueError("Unrecognized directive. "
                                 "Expected 'nb_drones', 'start_hub', "
                                 "'hub', 'end_hub', or 'connection'.")

        except ValueError as ve:
            if str(ve).startswith("Line "):
                raise ve
            raise ValueError(f"Line {line_num}: {ve}")
