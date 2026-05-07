# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  __main__.py                                       :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/05 09:24:33 by qdecross        #+#    #+#               #
#  Updated: 2026/05/07 10:23:00 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

from src.builder import TimeGraphBuilder
from src.parsing import MapParser
from src.flight_network import FlightNetwork
from src.visualization import Visualization
from src.solver import MaxFlowSolver
from src.formatter import Formatter
import arcade


def main() -> None:
    """Main function to run the Fly-in simulation."""
    map = MapParser()
    map.load_from_file("01_the_impossible_dream.txt")

    flight_network = FlightNetwork(map.nodes,
                                   map.connections,
                                   map.get_entry_node(),
                                   map.get_exit_node())

    assert map.drone_number is not None, "Fatal: Number of drones must > 0."
    builder = TimeGraphBuilder(flight_network, map.drone_number)
    time_graph = builder.build()
    solver = MaxFlowSolver()
    turns_req = solver.solve(time_graph.nodes[f"{flight_network.entry_node}"
                                              "_T0"],
                             flight_network.exit_node,
                             map.drone_number)
    formatter = Formatter(solver)
    for turn_output in formatter.drones_to_turns():
        print(turn_output)
    print(f"Turns required: {turns_req}")

    _ = Visualization(flight_network)
    arcade.run()


if __name__ == "__main__":
    main()
