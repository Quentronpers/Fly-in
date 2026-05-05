# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  visualization.py                                  :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/05 09:15:12 by qdecross        #+#    #+#               #
#  Updated: 2026/05/05 11:46:35 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

import arcade
from src.flight_network import FlightNetwork


class Visualization(arcade.Window):

    def __init__(self, flight_network: FlightNetwork,
                 width: int = 800,
                 height: int = 600,
                 title: str = "Fly-in"):
        super().__init__(width, height, title)
        self.origin_x = self.width / 10
        self.origin_y = self.height / 2
        self.scale_factor_x = self.width / (flight_network.max_coord()[0] + 1)
        self.scale_factor_y = self.height / (flight_network.max_coord()[1] + 1)
        self.flight_network = flight_network
        self.textures: dict[str, arcade.Texture] = self._load_tiles()

    def _load_tiles(self) -> dict[str, arcade.Texture]:
        """Load tile sprites for different zone types."""

        master_road_tile_set = arcade.load_texture(
            "../inc/topdown_assets/Tiles/Tiles.png")
        master_lava_tile_set = arcade.load_texture(
            "../inc/topdown_assets/Tiles/Lava.png")
        textures = {}

        textures["road"] = master_road_tile_set.crop(x=352, y=64,
                                                     width=32, height=32)
        textures["hub"] = master_road_tile_set.crop(x=384, y=0,
                                                    width=64, height=64)
        textures["lava"] = master_lava_tile_set.crop(x=288, y=0,
                                                     width=32, height=32)

        return textures
    
    def _setup_map(self, flight_network: FlightNetwork) -> None:
        """Set up the map visualization based on the flight network."""
        for tile_x, tyle_y in flight_network.connection_rasterisation()
            
        pass

    def _get_pixel_coordinates(self,
                               x: float,
                               y: float
                               ) -> tuple[float, float]:
        """Convert map coordinates to pixel coordinates for rendering.
        Args:
            x: The x coordinate in map units.
            y: The y coordinate in map units."""
        screen_x = self.origin_x + x * self.scale_factor_x
        screen_y = self.origin_y + y * self.scale_factor_y
        return screen_x, screen_y

    def on_draw(self):
        """Render the flight network visualization."""
        self.clear()
        # Draw connections
        for connection in self.flight_network.raw_connections:
            origin_name, destination_name = connection.link
            origin_node = self.flight_network.nodes[origin_name]
            destination_node = self.flight_network.nodes[destination_name]
            arcade.draw_line(
                *self._get_pixel_coordinates(origin_node.x_coordinate,
                                             origin_node.y_coordinate),
                *self._get_pixel_coordinates(destination_node.x_coordinate,
                                             destination_node.y_coordinate),
                arcade.color.GRAY, 2
            )
        # Draw nodes
        for node in self.flight_network.nodes.values():
            color = arcade.color.GREEN if node.zone_type == "normal"\
                else arcade.color.RED
            arcade.draw_circle_filled(
                *self._get_pixel_coordinates(node.x_coordinate,
                                             node.y_coordinate),
                10, color
            )
