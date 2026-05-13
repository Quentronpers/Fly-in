# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  __main__.py                                       :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/05 09:24:33 by qdecross        #+#    #+#               #
#  Updated: 2026/05/13 13:56:54 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

from src.user_interface import MenuView
import arcade
import sys


def main() -> None:
    """Main function to run the Fly-in simulation."""
    try:
        window = arcade.Window(1280, 720,
                               "Fly-in - Mission Control",
                               resizable=True)
        menu = MenuView()
        window.show_view(menu)
        arcade.run()
    except KeyboardInterrupt:
        print("\n[!] Mission Control aborted by user (Ctrl+C). "
              "Shutting down...")
        arcade.exit()
        sys.exit(130)


if __name__ == "__main__":
    main()
