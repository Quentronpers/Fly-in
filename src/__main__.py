# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  __main__.py                                       :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/05 09:24:33 by qdecross        #+#    #+#               #
#  Updated: 2026/05/07 14:57:23 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

from src.user_interface import MenuView
import arcade


def main() -> None:
    """Main function to run the Fly-in simulation."""
    window = arcade.Window(1280, 720,
                           "Fly-in - Mission Control",
                           resizable=True)
    menu = MenuView()
    window.show_view(menu)
    arcade.run()


if __name__ == "__main__":
    main()
