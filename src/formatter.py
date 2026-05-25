# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  formatter.py                                      :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/06 10:12:41 by qdecross        #+#    #+#               #
#  Updated: 2026/05/18 10:58:10 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

from src.solver import MaxFlowSolver


class Formatter():
    """Format solver output into drone coordinate paths per turn."""

    def __init__(self, solver: MaxFlowSolver) -> None:
        """Initialize formatter with a solver instance.

        Args:
            solver: The populated max flow solver.
        """
        self.solver = solver

    def drones_to_turns(self) -> list[str]:
        """Convert the solver's drone oriented paths into a turn-based format.

        Returns:
            A list of turns, where each turn is a list of node names
            representing the positions of drones at that turn.
        """
        if not self.solver.paths:
            return []

        target_hub = self.solver.paths[0][-1].hub_name
        turn: int = 1
        final_output: list[str] = []
        while True:
            current_turn: list[str] = []
            drone_id: int = 1
            for path in self.solver.paths:
                if turn <= len(path) - 1:
                    current_node = path[turn].hub_name
                    previous_node = path[turn - 1].hub_name
                    if current_node != previous_node:
                        current_turn.append(f"D{drone_id}-{current_node}")
                drone_id += 1
            if not current_turn:
                if all(turn >= len(p) or p[turn].hub_name
                       == target_hub for p in self.solver.paths):
                    break
            if current_turn:
                final_output.append(" ".join(current_turn))
            turn += 1

        return final_output
