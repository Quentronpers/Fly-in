# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  credit_view.py                                    :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/18 08:44:20 by qdecross        #+#    #+#               #
#  Updated: 2026/05/18 10:59:31 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

import arcade


class CreditView(arcade.View):
    """View to display credits and acknowledgments."""

    def __init__(self, total_turns: int,
                 num_drones: int,
                 final_output: list[str]) -> None:
        """Initialize the credit view.

        Args:
            total_turns: Number of turns taken for the simulation.
            num_drones: Number of drones utilized.
            final_output: A log of movements for each turn.
        """
        super().__init__()
        self.scroll_y = -self.window.height - 200
        self.background = arcade.Sprite("inc/UI/credit_background.png")
        self.background_list: arcade.SpriteList[arcade.Sprite] = \
            arcade.SpriteList()
        self.background_list.append(self.background)
        self.current_fade = 255.0

        credit_text = (
            "MISSION ACCOMPLISHED\n\n"
            "FLY-IN LOGISTICS ENGINE v1.4\n\n"
            "ALGORITHM:\n"
            "Edmonds-Karp Max Flow\n\n"
            "TACTICAL RESULTS:\n"
            f"Total Drones Deployed: {num_drones}\n"
            f"Total Turns to Evacuation: {total_turns}\n\n\n"
            "WARTHOG MOVEMENT LOG:\n"
            f"{'\n'.join(final_output)}\n\n\n"
            "DEVELOPED BY:\n"
            "qdecross\n\n\n"
            "Press ESC to return to Mission Control"
        )

        self.text_block = arcade.Text(
            credit_text,
            self.window.width / 2,
            0,
            color=arcade.color.WHITE,
            font_size=20,
            font_name="Monospace",
            align="center",
            anchor_x="center",
            anchor_y="center",
            multiline=True,
            width=800)

    def on_show_view(self) -> None:
        """Handle view activation."""
        arcade.set_background_color(arcade.color.BLACK)
        self.on_resize(self.window.width, self.window.height)

    def on_resize(self, width: int, height: int) -> None:
        """Handle window resizing.

        Args:
            width: The newly requested window width.
            height: The newly requested window height.
        """
        super().on_resize(width, height)

        self.background.width = width
        self.background.height = height
        self.background.center_x = width / 2
        self.background.center_y = height / 2
        self.text_block.x = width / 2
        self.text_block.y = self.scroll_y

    def on_update(self, delta_time: float) -> None:
        """Update credit details (scroll and fade).

        Args:
            delta_time: Elapsed time since the last update.
        """
        if self.current_fade > 150:
            self.current_fade -= delta_time * 100
        self.scroll_y += 120 * delta_time
        self.text_block.y = self.scroll_y

    def on_draw(self) -> None:
        """Render the credits to the screen."""
        self.clear()
        f_width, f_height = self.window.get_framebuffer_size()

        self.window.default_camera.viewport = arcade.LBWH(0, 0,
                                                          f_width, f_height)

        self.background_list.draw()
        arcade.draw_lbwh_rectangle_filled(
            0, 0,
            self.window.width,
            self.window.height,
            (0, 0, 0, 150)
        )
        self.text_block.draw()

    def on_key_press(self, key: int, modifiers: int) -> None:
        """Handle key press events.

        Args:
            key: The pressed key code.
            modifiers: The requested modifier keys pressed.
        """
        if key == arcade.key.ESCAPE:
            from src.views.menu_views import MenuView
            self.window.show_view(MenuView())
