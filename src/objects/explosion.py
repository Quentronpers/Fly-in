# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  explosion.py                                      :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/18 08:44:30 by qdecross        #+#    #+#               #
#  Updated: 2026/05/18 08:50:42 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

import arcade


class ExplosionEffect(arcade.Sprite):
    """Sprite representing an explosion effect,
    expanding and fading over time."""
    def __init__(self,
                 texture_list: list[arcade.Texture],
                 scale: float,
                 animation_speed: float = 1 / 20.0) -> None:
        """Initialize the explosion effect sprite.

        Args:
            texture_list: The sequence of textures forming the explosion.
            scale: A multiplier for the explosion size.
            animation_speed: Time interval between frame updates in seconds.
        """
        super().__init__(texture_list[0], scale=scale)
        self.texture_list = texture_list
        self.current_frame_index = 0
        self.time_since_last_frame = 0.0
        self.animation_speed = animation_speed

    def update_animation(self, delta_time: float = 1 / 60.0) -> None:
        """Advance the explosion animation by delta_time seconds.

        Args:
            delta_time: Time elapsed since the last update in seconds.
        """
        self.time_since_last_frame += delta_time

        if self.time_since_last_frame >= self.animation_speed:
            self.time_since_last_frame = 0.0
            self.current_frame_index += 1

            if self.current_frame_index < len(self.texture_list):
                self.texture = self.texture_list[self.current_frame_index]
            else:
                self.kill()
