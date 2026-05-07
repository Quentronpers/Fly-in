# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  user_interface.py                                 :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/07 14:51:14 by qdecross        #+#    #+#               #
#  Updated: 2026/05/07 16:12:36 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

import arcade
import arcade.gui
from pathlib import Path
from src.builder import TimeGraphBuilder
from src.parsing import MapParser
from src.flight_network import FlightNetwork
from src.solver import MaxFlowSolver
from src.visualization import SimulationView


class MenuView(arcade.View):
    """Main menu view for map selection."""

    def __init__(self) -> None:
        super().__init__()
        self.manager = arcade.gui.UIManager()
        self.v_box = arcade.gui.UIBoxLayout()

        title = arcade.gui.UILabel(text="Fly-in",
                                   font_size=32,
                                   text_color=arcade.color.CYAN,
                                   bold=True)
        self.v_box.add(title.with_padding(bottom=40))

        map_btn = arcade.gui.UIFlatButton(text="Map selection", width=300)
        self.v_box.add(map_btn.with_padding(bottom=15))

        quit_btn = arcade.gui.UIFlatButton(text="Quit", width=300)
        self.v_box.add(quit_btn)

        @map_btn.event("on_click")
        def on_click_map(event: arcade.gui.UIOnClickEvent) -> None:
            self.window.show_view(DifficultySelectionView())

        @quit_btn.event("on_click")
        def on_click_quit(event: arcade.gui.UIOnClickEvent) -> None:
            arcade.exit()

        anchor = arcade.gui.UIAnchorLayout()

        anchor.add(child=self.v_box,
                   anchor_x="center_x",
                   anchor_y="center_y")

        self.manager.add(anchor)

    def on_show_view(self) -> None:
        arcade.set_background_color(arcade.color.DARK_BLUE_GRAY)
        self.manager.enable()

    def on_hide_view(self) -> None:
        self.manager.disable()

    def on_draw(self) -> None:
        self.clear()
        self.manager.draw()


class DifficultySelectionView(arcade.View):

    def __init__(self) -> None:
        super().__init__()
        self.manager = arcade.gui.UIManager()
        self.v_box = arcade.gui.UIBoxLayout()

        title = arcade.gui.UILabel(text="Difficulty Selection",
                                   font_size=24,
                                   text_color=arcade.color.CYAN,
                                   bold=True)
        self.v_box.add(title.with_padding(bottom=30))

        difficulties: list[str] = ["easy", "medium", "hard", "challenger"]

        for difficulty in difficulties:
            btn = arcade.gui.UIFlatButton(text=difficulty,
                                          width=300)
            self.v_box.add(btn.with_padding(bottom=10))

            @btn.event("on_click")
            def on_click_difficulty(event: arcade.gui.UIOnClickEvent) -> None:
                selected_difficulty = event.source.text
                self.window.show_view(MapSelectionView(selected_difficulty))

        back_btn = arcade.gui.UIFlatButton(text="Back", width=300)
        self.v_box.add(back_btn.with_padding(top=20))

        @back_btn.event("on_click")
        def on_click_back(event: arcade.gui.UIOnClickEvent) -> None:
            self.window.show_view(MenuView())

        anchor = arcade.gui.UIAnchorLayout()

        anchor.add(child=self.v_box,
                   anchor_x="center_x",
                   anchor_y="center_y")

        self.manager.add(anchor)

    def on_show_view(self) -> None:
        arcade.set_background_color(arcade.color.DARK_BLUE_GRAY)
        self.manager.enable()

    def on_draw(self) -> None:
        self.clear()
        self.manager.draw()


class MapSelectionView(arcade.View):

    def __init__(self, difficulty: str) -> None:
        super().__init__()
        self.manager = arcade.gui.UIManager()
        self.v_box = arcade.gui.UIBoxLayout()

        title = arcade.gui.UILabel(text=f"{difficulty.capitalize()} Maps",
                                   font_size=24,
                                   text_color=arcade.color.CYAN,
                                   bold=True)
        self.v_box.add(title.with_padding(bottom=30))

        maps_path = Path("maps") / difficulty
        map_files = sorted(maps_path.glob("*.txt"))

        for map_file in map_files:
            btn = arcade.gui.UIFlatButton(text=map_file.stem, width=300)
            self.v_box.add(btn.with_padding(bottom=10))

            @btn.event("on_click")
            def on_click_map(event: arcade.gui.UIOnClickEvent) -> None:
                self.launch_simulation(f"{maps_path}/{event.source.text}.txt")

        back_btn = arcade.gui.UIFlatButton(text="Back", width=300)
        self.v_box.add(back_btn.with_padding(top=20))

        @back_btn.event("on_click")
        def on_click_back(event: arcade.gui.UIOnClickEvent) -> None:
            self.window.show_view(DifficultySelectionView())

        anchor = arcade.gui.UIAnchorLayout()

        anchor.add(child=self.v_box,
                   anchor_x="center_x",
                   anchor_y="center_y")

        self.manager.add(anchor)

    def launch_simulation(self, map_name: str) -> None:
        """Parse, solve and launch the simulation for the selected map."""

        parser = MapParser()
        parser.load_from_file(map_name)

        network = FlightNetwork(parser.nodes, parser.connections,
                                parser.get_entry_node(),
                                parser.get_exit_node())

        assert parser.drone_number, "Fatal: Number of drones must > 0."
        builder = TimeGraphBuilder(network, parser.drone_number)
        time_graph = builder.build()

        solver = MaxFlowSolver()
        solver.solve(time_graph.nodes[f"{network.entry_node}_T0"],
                     network.exit_node, parser.drone_number)

        sim_view = SimulationView(network, solver.paths)
        self.window.show_view(sim_view)
        sim_view.on_resize(self.window.width, self.window.height)

    def on_show_view(self) -> None:
        arcade.set_background_color(arcade.color.DARK_BLUE_GRAY)
        self.manager.enable()

    def on_draw(self) -> None:
        self.clear()
        self.manager.draw()
