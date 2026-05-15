# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  visualization.py                                  :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/05 09:15:12 by qdecross        #+#    #+#               #
#  Updated: 2026/05/15 10:12:01 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

import random
import arcade
import math
from typing import Callable
from arcade.types import LBWH, LRBT
from src.flight_network import FlightNetwork
from src.time_graph import TemporalNode


class ExplosionEffect(arcade.Sprite):
    """Sprite representing an explosion effect,
    expanding and fading over time."""
    def __init__(self,
                 texture_list: list[arcade.Texture],
                 scale: float,
                 animation_speed: float = 1 / 20.0) -> None:
        super().__init__(texture_list[0], scale=scale)
        self.texture_list = texture_list
        self.current_frame_index = 0
        self.time_since_last_frame = 0.0
        self.animation_speed = animation_speed

    def update_animation(self, delta_time: float = 1 / 60.0) -> None:
        self.time_since_last_frame += delta_time

        if self.time_since_last_frame >= self.animation_speed:
            self.time_since_last_frame = 0.0
            self.current_frame_index += 1

            if self.current_frame_index < len(self.texture_list):
                self.texture = self.texture_list[self.current_frame_index]
            else:
                self.kill()


class DroneSprite(arcade.Sprite):
    """Sprite representing a drone in the flight network."""
    def __init__(self, path: list[TemporalNode], scale: float):
        super().__init__("./inc/topdown_assets/halo themed/"
                         "warthog sans fond.png",
                         scale=scale * 0.5)
        self.path = path
        self.alpha = 0

    def update_position(self, current_time: float,
                        get_pixel_coordinates: Callable[[str],
                                                        tuple[float,
                                                              float]]) -> None:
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


class LavaTile(arcade.Sprite):
    """Animated lava tile sprite with intermittent resting periods.

    The tile cycles through provided frames at a given animation speed and
    occasionally 'rests' for a randomized duration before animating again.
    """

    def __init__(self, animation_frames: list[arcade.Texture], scale: float):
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


class SimulationView(arcade.View):
    """Arcade window rendering the flight network.

    Responsible for loading tile textures, converting map coordinates to
    pixel coordinates, and creating sprites for lava, roads and hubs.
    """

    def __init__(self, flight_network: FlightNetwork,
                 paths: list[list[TemporalNode]],
                 final_output: list[str],
                 on_end: Callable[[int, int, list[str]], None]) -> None:
        super().__init__()
        self.on_end = on_end
        self.final_output = final_output
        self.flight_network = flight_network
        self.paths = paths
        self.textures: dict[str, arcade.Texture | list[arcade.Texture]] \
            = self._load_tiles()
        self.road_sprites: arcade.SpriteList[arcade.Sprite] \
            = arcade.SpriteList()
        self.hub_sprites: arcade.SpriteList[arcade.Sprite] \
            = arcade.SpriteList()
        self.lava_sprites: arcade.SpriteList[LavaTile] \
            = arcade.SpriteList()
        self.drone_sprites: arcade.SpriteList[DroneSprite] \
            = arcade.SpriteList()
        for path in self.paths:
            self.drone_sprites.append(DroneSprite(path, scale=0.5))
        self.contour_sprites: arcade.SpriteList[arcade.Sprite] \
            = arcade.SpriteList()
        self.road_shadows: arcade.SpriteList[arcade.Sprite] \
            = arcade.SpriteList()
        self.hub_shadows: arcade.SpriteList[arcade.Sprite] \
            = arcade.SpriteList()
        self.elapsed_time: float = 0.0

        self.state = "SIMULATION"
        self.total_turns = max(len(path) for path in self.paths) - 1
        self.escape_timer = 0.0

        self.ship_sprite: arcade.Sprite = arcade.Sprite(
            "./inc/topdown_assets"
            "/halo themed/"
            "ship.png",
            scale=0.05
            )
        self.ship_list: arcade.SpriteList[arcade.Sprite] = arcade.SpriteList()
        self.ship_list.append(self.ship_sprite)
        self.ship_sprite.alpha = 255
        self.escape_start_radius: float = 0.0
        self.escape_start_angle: float = 0.0

        self.exploding_sprite: arcade.SpriteList[arcade.Sprite] = \
            arcade.SpriteList()
        self.active_explosions: arcade.SpriteList[ExplosionEffect] = \
            arcade.SpriteList()
        self.fade_to_black_alpha = 0.0

        self.camera = arcade.Camera2D()
        self.static_camera = arcade.Camera2D()
        self.shake_intensity = 0.0

    def _parse_color(self, color_name: str) -> tuple[int, int, int]:
        """Resolve a color name to an (R, G, B) tuple.

        Tries arcade.color then arcade.csscolor and falls back to white.
        """
        color_upper = color_name.upper()

        raw_color = None
        if hasattr(arcade.color, color_upper):
            raw_color = getattr(arcade.color, color_upper)
        elif hasattr(arcade.csscolor, color_upper):
            raw_color = getattr(arcade.csscolor, color_upper)
        else:
            raw_color = arcade.color.WHITE

        return (int(raw_color[0]), int(raw_color[1]), int(raw_color[2]))

    def _load_tiles(self) -> dict[str, arcade.Texture | list[arcade.Texture]]:
        """Load and return textures used for tiles and hubs."""
        master_road_tile_set = arcade.load_texture(
            "./inc/topdown_assets/Tiles/Tiles.png")
        master_lava_tile_set = arcade.load_texture(
            "./inc/topdown_assets/Tiles/Lava.png")
        master_explosion_tile_set = arcade.load_texture(
            "./inc/topdown_assets/"
            "Effects/explosion pack 1/Explosions pack/explosion-1-g/"
            "spritesheet.png")
        textures: dict[str, arcade.Texture | list[arcade.Texture]] = {}

        textures["road"] = master_road_tile_set.crop(x=352, y=64,
                                                     width=32, height=32)
        textures["hub"] = master_road_tile_set.crop(x=384, y=0,
                                                    width=96, height=96)
        lava_frames = []
        for i in range(10):
            frame = master_lava_tile_set.crop(x=i * 32, y=0,
                                              width=32, height=32)
            lava_frames.append(frame)
        textures["lava"] = lava_frames

        explosion_frames = []
        for i in range(7):
            frame = master_explosion_tile_set.crop(x=i * 48, y=0,
                                                   width=48, height=48)
            explosion_frames.append(frame)
        textures["explosion"] = explosion_frames

        return textures

    def _setup_map(self) -> None:
        """Create sprite lists for background lava, roads, contours,
        and hubs."""
        bg_tile_size = 64
        bg_scale = bg_tile_size / 32.0

        for y in range(0, int(self.window.height / bg_tile_size) + 2):
            for x in range(0, int(self.window.width / bg_tile_size) + 2):
                lava_tex = self.textures["lava"]
                if isinstance(lava_tex, list):
                    lava_sprite = LavaTile(lava_tex, scale=bg_scale)
                    lava_sprite.center_x = (x * bg_tile_size) + \
                        (bg_tile_size / 2)
                    lava_sprite.center_y = (y * bg_tile_size) + \
                        (bg_tile_size / 2)
                    self.lava_sprites.append(lava_sprite)

        for connection in self.flight_network.raw_connections:

            if connection.path_tiles:
                for tile_x, tile_y in connection.path_tiles:
                    road_tex = self.textures["road"]
                    if isinstance(road_tex, arcade.Texture):
                        road_sprite = arcade.Sprite(road_tex,
                                                    scale=self.sprite_scale)
                        road_sprite.center_x, road_sprite.center_y = \
                            self._get_pixel_coordinates(tile_x, tile_y)
                        shadow_tex = self.textures["road"]
                        if isinstance(shadow_tex, arcade.Texture):
                            shadow = arcade.Sprite(shadow_tex,
                                                   scale=self.sprite_scale)
                            shadow.center_x = road_sprite.center_x \
                                + (10 * self.sprite_scale)
                            shadow.center_y = road_sprite.center_y \
                                - (10 * self.sprite_scale)
                            shadow.color = (0, 0, 0)
                            shadow.alpha = 100
                            self.road_shadows.append(shadow)
                        self.road_sprites.append(road_sprite)

        for node in self.flight_network.nodes.values():
            if node.color:
                color_rgb = self._parse_color(node.color)
                contour_sprite = arcade.SpriteSolidColor(
                    width=int(self.tile_size * 3.5),
                    height=int(self.tile_size * 3.5),
                    color=color_rgb + (128,))
                contour_sprite.center_x, contour_sprite.center_y = \
                    self._get_pixel_coordinates(node.x_coordinate,
                                                node.y_coordinate)
                self.contour_sprites.append(contour_sprite)
            hub_tex = self.textures["hub"]
            if isinstance(hub_tex, arcade.Texture):
                hub_sprite = arcade.Sprite(hub_tex,
                                           scale=self.sprite_scale)
                hub_sprite.center_x, hub_sprite.center_y = \
                    self._get_pixel_coordinates(node.x_coordinate,
                                                node.y_coordinate)
                shadow_tex = self.textures["hub"]
                if isinstance(shadow_tex, arcade.Texture):
                    shadow = arcade.Sprite(shadow_tex, scale=self.sprite_scale)
                    shadow.center_x = hub_sprite.center_x \
                        + (10 * self.sprite_scale)
                    shadow.center_y = hub_sprite.center_y \
                        - (10 * self.sprite_scale)
                    shadow.color = (0, 0, 0)
                    shadow.alpha = 100
                    self.hub_shadows.append(shadow)
                self.hub_sprites.append(hub_sprite)

    def _get_hub_pixel_coord(self, hub_name: str) -> tuple[float, float]:
        """Convert a hub name directly into pixel coordinates."""
        if "-" in hub_name:
            origin_name, dest_name = hub_name.split("-")

            node_a = self.flight_network.nodes[origin_name]
            node_b = self.flight_network.nodes[dest_name]

            mid_x = (node_a.x_coordinate + node_b.x_coordinate) / 2
            mid_y = (node_a.y_coordinate + node_b.y_coordinate) / 2

            return self._get_pixel_coordinates(mid_x, mid_y)

        node = self.flight_network.nodes[hub_name]
        return self._get_pixel_coordinates(node.x_coordinate,
                                           node.y_coordinate)

    def _get_pixel_coordinates(self,
                               x: float,
                               y: float
                               ) -> tuple[float, float]:
        """Convert map coordinates to pixel coordinates for rendering.

        Args:
            x: The x coordinate in map units.
            y: The y coordinate in map units.

        Returns:
            A tuple (screen_x, screen_y) in pixels.
        """
        screen_x = self.origin_x + ((x - getattr(self, "min_x", 0))
                                    * self.tile_size)
        screen_y = self.origin_y + ((y - getattr(self, "min_y", 0))
                                    * self.tile_size)
        return screen_x, screen_y

    def _spawn_explosion(self, target: arcade.Sprite) -> None:
        exp_textures = self.textures.get("explosion")

        if not exp_textures or not isinstance(exp_textures, list):
            return

        explosion = ExplosionEffect(exp_textures, scale=target.scale[0])
        explosion.center_x = target.center_x
        explosion.center_y = target.center_y
        self.active_explosions.append(explosion)

    def on_show_view(self) -> None:
        """Called when the view is displayed. Initialize sizing."""
        self.on_resize(self.window.width, self.window.height)

    def on_resize(self, width: int, height: int) -> None:
        """Handle window resize: recompute tile sizing and rebuild sprites."""
        super().on_resize(width, height)

        if hasattr(self, 'state') and self.state == "ESCAPE":
            if hasattr(self, "camera"):
                self.camera.viewport = LBWH(0, 0, width, height)
            if hasattr(self, "static_camera"):
                self.static_camera.viewport = LBWH(0, 0, width, height)
            return

        if hasattr(self, "camera"):
            self.camera.viewport = LBWH(0, 0, width, height)
            self.camera.projection = LRBT(0.0, float(width),
                                          0.0, float(height))
            self.camera.bottom_left = (0, 0)

        if hasattr(self, "static_camera"):
            self.static_camera.viewport = LBWH(0, 0, width, height)
            self.static_camera.projection = LRBT(0.0, float(width),
                                                 0.0, float(height))
            self.static_camera.bottom_left = (0, 0)

        self.road_sprites.clear()
        self.hub_sprites.clear()
        self.lava_sprites.clear()
        self.contour_sprites.clear()
        self.road_shadows.clear()
        self.hub_shadows.clear()

        all_x = [node.x_coordinate for node
                 in self.flight_network.nodes.values()]
        all_y = [node.y_coordinate for node
                 in self.flight_network.nodes.values()]

        self.min_x = min(all_x) if all_x else 0
        self.max_x = max(all_x) if all_x else 0
        self.min_y = min(all_y) if all_y else 0
        self.max_y = max(all_y) if all_y else 0

        virtual_max_x = self.max_x + 8

        graph_span_x = virtual_max_x - self.min_x
        graph_span_y = self.max_y - self.min_y

        screen_width_tiles = graph_span_x + 6
        screen_height_tiles = graph_span_y + 6

        max_pixels_per_tile_x = width / screen_width_tiles
        max_pixels_per_tile_y = height / screen_height_tiles
        self.tile_size = min(max_pixels_per_tile_x, max_pixels_per_tile_y)
        self.sprite_scale = self.tile_size / 32.0

        graph_pixel_width = graph_span_x * self.tile_size
        graph_pixel_height = graph_span_y * self.tile_size

        self.origin_x = (width - graph_pixel_width) / 2
        self.origin_y = (height - graph_pixel_height) / 2

        self._setup_map()
        for drone in self.drone_sprites:
            drone.scale = self.sprite_scale * 0.5
        if self.state == "SIMULATION":
            self.ship_sprite.scale = self.sprite_scale * 0.1

            exit_node = self.flight_network.exit_node
            exit_x, exit_y = self._get_hub_pixel_coord(exit_node)
            self.ship_sprite.center_x = exit_x + (self.tile_size * 5)
            self.ship_sprite.center_y = exit_y

    def on_draw(self) -> None:
        """Render the current frame: draw background and map sprites."""
        self.clear()

        self.camera.use()
        self.lava_sprites.draw()
        self.road_shadows.draw()
        self.hub_shadows.draw()
        self.road_sprites.draw()
        self.contour_sprites.draw()
        self.hub_sprites.draw()
        self.exploding_sprite.draw()
        self.drone_sprites.draw()
        self.active_explosions.draw()

        self.static_camera.use()
        self.ship_list.draw()

        if self.state == "ESCAPE":
            if self.fade_to_black_alpha > 0:
                arcade.draw_lbwh_rectangle_filled(
                    0, 0,
                    self.window.width,
                    self.window.height,
                    (0, 0, 0, int(min(255, self.fade_to_black_alpha)))
                )

    def on_update(self, delta_time: float) -> None:
        """Update per-frame animation state (currently lava tiles)."""
        self.lava_sprites.update_animation(delta_time)
        if self.state == "SIMULATION":

            global_breath = math.sin(self.elapsed_time * 1.1) * 2.0

            for i in range(len(self.hub_sprites)):
                sprite = self.hub_sprites[i]
                shadow = self.hub_shadows[i]

                base_offset = 7 * self.sprite_scale
                dynamic_offset = base_offset + (global_breath
                                                * self.sprite_scale)

                shadow.center_x = sprite.center_x + dynamic_offset
                shadow.center_y = sprite.center_y - dynamic_offset

                wave_phase = (sprite.center_x + sprite.center_y) / 80.0
                flicker = math.sin(self.elapsed_time * 1.2 + wave_phase)

                shadow.alpha = int(100 + flicker * 30)

            for i in range(len(self.road_sprites)):
                sprite = self.road_sprites[i]
                shadow = self.road_shadows[i]

                base_offset = 7 * self.sprite_scale
                dynamic_offset = base_offset + (global_breath
                                                * self.sprite_scale)

                shadow.center_x = sprite.center_x + dynamic_offset
                shadow.center_y = sprite.center_y - dynamic_offset

                wave_phase = (sprite.center_x + sprite.center_y) / 80.0
                flicker = math.sin(self.elapsed_time * 1.2 + wave_phase)

                shadow.alpha = int(100 + flicker * 30)

            self.elapsed_time += delta_time

            for drone in self.drone_sprites:
                drone.update_position(self.elapsed_time,
                                      self._get_hub_pixel_coord)

            if self.elapsed_time >= self.total_turns + 1.5:
                self.state = "ESCAPE"
                self.escape_timer = 0.0

                center_x = self.window.width / 2
                center_y = self.window.height / 2
                dx = self.ship_sprite.center_x - center_x
                dy = self.ship_sprite.center_y - center_y

                self.escape_start_radius = math.hypot(dx, dy)
                self.escape_start_angle = math.atan2(dy, dx)

        elif self.state == "ESCAPE":
            self.escape_timer += delta_time
            ship_sx, ship_sy = self.ship_sprite.scale
            growth_factor = 0.5
            new_ship_sx = ship_sx + (ship_sx * delta_time * growth_factor)
            new_ship_sy = ship_sy + (ship_sy * delta_time * growth_factor)
            self.ship_sprite.scale = (new_ship_sx, new_ship_sy)

            old_x = self.ship_sprite.center_x
            old_y = self.ship_sprite.center_y

            progress = min(self.escape_timer / 10.0, 1.0)

            ease_progress = 1.0 - ((1.0 - progress) ** 2)

            current_radius = self.escape_start_radius * (1.0 - ease_progress)

            current_angle = self.escape_start_angle + (ease_progress * math.pi)

            self.ship_sprite.center_x = (self.window.width / 2) \
                + current_radius * math.cos(current_angle)
            self.ship_sprite.center_y = (self.window.height / 2) \
                + current_radius * math.sin(current_angle)

            dx = self.ship_sprite.center_x - old_x
            dy = self.ship_sprite.center_y - old_y

            if dx != 0 or dy != 0:
                angle_rad = math.atan2(dx, dy)
                self.ship_sprite.angle = math.degrees(angle_rad) - 90

            if random.random() < 0.07 and len(self.hub_sprites) > 0:
                target = random.choice(self.hub_sprites)
                index = self.hub_sprites.index(target)
                shadow = self.hub_shadows[index]
                self.hub_shadows.remove(shadow)
                shadow.color = arcade.color.ORANGE
                self.exploding_sprite.append(shadow)

                for contour in self.contour_sprites:
                    if math.isclose(contour.center_x, target.center_x) \
                          and math.isclose(contour.center_y, target.center_y):
                        self.contour_sprites.remove(contour)
                        contour.color = arcade.color.ORANGE
                        self.exploding_sprite.append(contour)
                        break

                self._spawn_explosion(target)
                self.hub_sprites.remove(target)
                target.color = arcade.color.ORANGE
                self.exploding_sprite.append(target)
                self.shake_intensity = 15.0

            if random.random() < 0.1 and len(self.road_sprites) > 0:
                target = random.choice(self.road_sprites)

                index = self.road_sprites.index(target)
                shadow = self.road_shadows[index]
                self.road_shadows.remove(shadow)
                shadow.color = arcade.color.ORANGE
                self.exploding_sprite.append(shadow)

                self._spawn_explosion(target)
                self.road_sprites.remove(target)
                target.color = arcade.color.ORANGE
                self.exploding_sprite.append(target)
                self.shake_intensity = 10.0

            self.active_explosions.update_animation(delta_time)

            if self.shake_intensity > 0:
                shake_x = random.uniform(-self.shake_intensity,
                                         self.shake_intensity)
                shake_y = random.uniform(-self.shake_intensity,
                                         self.shake_intensity)
                self.camera.bottom_left = (shake_x, shake_y)

                self.shake_intensity = max(0.0, self.shake_intensity -
                                           (delta_time * 40.0))
            else:
                self.camera.bottom_left = (0, 0)

            for exp in self.exploding_sprite:
                exp_sx, exp_sy = exp.scale
                exp.scale = (exp_sx + delta_time * 3, exp_sy + delta_time * 3)

                new_alpha = exp.alpha - delta_time * 300
                if new_alpha <= 0:
                    self.exploding_sprite.remove(exp)
                else:
                    exp.alpha = int(new_alpha)

            if self.ship_sprite.scale[0] > 2.0:
                self.fade_to_black_alpha += delta_time * 200
                if self.fade_to_black_alpha >= 255:
                    self.on_end(self.total_turns,
                                len(self.paths),
                                self.final_output)
