# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  drone.py                                          :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/18 08:44:28 by qdecross        #+#    #+#               #
#  Updated: 2026/05/18 10:19:51 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

import arcade
import math
from typing import Callable
from src.time_graph import TemporalNode


class DroneSprite(arcade.Sprite):
    """Sprite representing a drone in the flight network."""
    def __init__(self, path: list[TemporalNode], scale: float) -> None:
        """Initialize the drone sprite with a specific path and scale.

        Args:
            path: A list of temporal nodes defining the path.
            scale: A multiplication factor for the texture size.
        """
        super().__init__("./inc/topdown_assets/halo themed/"
                         "warthog sans fond.png",
                         scale=scale * 0.5)
        self.path = path
        self.alpha = 0

    def update_position(self, current_time: float,
                        get_pixel_coordinates: Callable[[str],
                                                        tuple[float,
                                                              float]]) -> None:
        """Update the position of the drone based on the current time.

        Args:
            current_time: The current simulation time (turns/fractional turns).
            get_pixel_coordinates: A function matching node names to pixels.
        """
        turn: int = int(current_time)
        fractional = current_time - turn

        if turn >= len(self.path) - 1:
            self.alpha = 0
            return

        self.alpha = 255
        start_node = self.path[turn]
        end_node = self.path[turn + 1]

        x1, y1 = get_pixel_coordinates(start_node.hub_name)
        x2, y2 = get_pixel_coordinates(end_node.hub_name)

        self.center_x = x1 + (x2 - x1) * fractional
        self.center_y = y1 + (y2 - y1) * fractional

        dx = x2 - x1
        dy = y2 - y1

        angle_rad = math.atan2(dx, dy)

        angle_deg = math.degrees(angle_rad)

        self.angle = angle_deg
