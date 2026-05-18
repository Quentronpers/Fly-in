# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  __main__.py                                       :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/05 09:24:33 by qdecross        #+#    #+#               #
#  Updated: 2026/05/18 14:51:24 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

from src.views.menu_views import MenuView
import arcade
import sys
import pyglet
pyglet.options['audio'] = ('silent',)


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
    except Exception as e:
        print(f"\n[!] An unexpected error occurred: {e}")
        arcade.exit()
        sys.exit(1)


if __name__ == "__main__":
    main()
