# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  lava.py                                           :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/18 08:44:33 by qdecross        #+#    #+#               #
#  Updated: 2026/05/18 08:52:40 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

import random
import arcade


class LavaTile(arcade.Sprite):
    """Animated lava tile sprite with intermittent resting periods.

    The tile cycles through provided frames at a given animation speed and
    occasionally 'rests' for a randomized duration before animating again.
    """

    def __init__(self, animation_frames: list[arcade.Texture], scale: float):
        """Initialize the lava tile sprite.

        Args:
            animation_frames: A list of textures forming the animation cycle.
            scale: A multiplier for the tile size.
        """
        self.frames = animation_frames
        self.current_frame_index = 0
        super().__init__(self.frames[self.current_frame_index], scale=scale)
        self.time_counter = 0.0
        self.animation_speed = 0.2
        self.is_resting = True
        self.rest_timer = 0.0
        self.rest_duration = random.uniform(0.0, 40.0)

    def update_animation(self, delta_time: float = 1 / 60) -> None:
        """Advance the tile animation by delta_time seconds.

        When resting, accumulate rest timer until rest_duration is reached,
        then begin animation. During animation advance frames according to
        animation_speed and re-enter resting state when sequence completes.
        """
        if self.is_resting:
            self.rest_timer += delta_time
            if self.rest_timer >= self.rest_duration:
                self.is_resting = False
                self.rest_timer = 0.0
                self.time_counter = 0.0
                self.current_frame_index = 1
                self.texture = self.frames[self.current_frame_index]
        else:
            self.time_counter += delta_time
            if self.time_counter >= self.animation_speed:
                self.time_counter -= self.animation_speed
                self.current_frame_index += 1
                if self.current_frame_index >= len(self.frames):
                    self.current_frame_index = 0
                    self.is_resting = True
                    self.texture = self.frames[0]
                    self.rest_duration = random.uniform(20.0, 40.0)
                else:
                    self.texture = self.frames[self.current_frame_index]
