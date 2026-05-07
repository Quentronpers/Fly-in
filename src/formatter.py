# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  formatter.py                                      :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/06 10:12:41 by qdecross        #+#    #+#               #
#  Updated: 2026/05/07 10:00:52 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

from src.solver import MaxFlowSolver


class Formatter():

    def __init__(self, solver: MaxFlowSolver) -> None:
        self.solver = solver

    def drones_to_turns(self) -> list[str]:
        """Convert the solver's drone oriented paths into a turn-based format.

        Returns:
            A list of turns, where each turn is a list of node names
            representing the positions of drones at that turn.
        """
        turn: int = 1
        final_output: list[str] = []
        while True:
            current_turn: list[str] = []
            drone_id: int = 1
            for path in self.solver.paths:
                if turn <= len(path) - 1:
                    current_turn.append(f"D{drone_id}-{path[turn].hub_name}")
                drone_id += 1
            if not current_turn:
                break
            final_output.append(" ".join(current_turn))
            turn += 1

        return final_output
