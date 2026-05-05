# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  __main__.py                                       :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/05 09:24:33 by qdecross        #+#    #+#               #
#  Updated: 2026/05/05 09:40:03 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

from src.parsing import MapParser
from src.flight_network import FlightNetwork
from src.visualization import Visualization
import arcade

def main():
    """Main function to run the Fly-in simulation."""
    # Parse the map file to get nodes and connections
    map = MapParser()
    map.load_from_file("map.txt")

    # Create the flight network
    flight_network = FlightNetwork(map.nodes, map.connections, map.entry_node, map.exit_node)

    # Initialize the visualization window
    window = Visualization(flight_network)
    arcade.run()


if __name__ == "__main__":
    main()
