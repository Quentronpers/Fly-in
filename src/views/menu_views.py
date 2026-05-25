# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  menu_views.py                                     :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/05/18 08:44:22 by qdecross        #+#    #+#               #
#  Updated: 2026/05/18 11:00:21 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

import arcade
import arcade.gui
from arcade.gui.widgets import UISpriteWidget
from pathlib import Path
from src.builder import TimeGraphBuilder
from src.parsing import MapParser
from src.flight_network import FlightNetwork
from src.solver import MaxFlowSolver
from src.views.simulation_view import SimulationView
from src.formatter import Formatter
from src.views.credit_view import CreditView


class MenuView(arcade.View):
    """Main menu view for map selection."""

    def __init__(self) -> None:
        super().__init__()
        self.manager = arcade.gui.UIManager()
        self.v_box = arcade.gui.UIBoxLayout()
        self.t_box = arcade.gui.UIBoxLayout()
        self.background = arcade.Sprite("inc/UI/background.png")
        self.background_list: arcade.SpriteList[arcade.Sprite] = \
            arcade.SpriteList()
        self.background_list.append(self.background)
        logo_fly_in = arcade.Sprite("inc/UI/logo_fly_in.png", scale=0.12)
        login = arcade.Sprite("inc/UI/user.png", scale=0.2)
        halo_button_style = {
            "normal": {
                "font_size": 14,
                "font_color": arcade.color.WHITE,
                "bg": (13, 20, 56, 120),
            },
            "hover": {
                "font_size": 15,
                "font_color": arcade.color.WHITE,
                "bg": (170, 123, 58, 120),
            },
            "press": {
                "font_size": 16,
                "font_color": arcade.color.WHITE,
                "bg": (170, 123, 58, 200),
            }
        }

        self.logo_widget = UISpriteWidget(sprite=logo_fly_in,
                                          width=logo_fly_in.width,
                                          height=logo_fly_in.height)
        self.t_box.add(self.logo_widget.with_padding(bottom=20))

        self.login_widget = UISpriteWidget(sprite=login,
                                           width=login.width,
                                           height=login.height)
        self.t_box.add(self.login_widget.with_padding(bottom=20))

        map_btn = arcade.gui.UIFlatButton(text="Map selection",
                                          width=300,
                                          style=halo_button_style)
        self.v_box.add(map_btn.with_padding(bottom=15))

        quit_btn = arcade.gui.UIFlatButton(text="Quit",
                                           width=300,
                                           style=halo_button_style)
        self.v_box.add(quit_btn)

        @map_btn.event("on_click")
        def on_click_map(event: arcade.gui.UIOnClickEvent) -> None:
            self.window.show_view(DifficultySelectionView())

        @quit_btn.event("on_click")
        def on_click_quit(event: arcade.gui.UIOnClickEvent) -> None:
            arcade.exit()

        anchor = arcade.gui.UIAnchorLayout()

        anchor.add(child=self.v_box,
                   anchor_x="left",
                   anchor_y="bottom",
                   align_x=20,
                   align_y=200)

        anchor.add(child=self.t_box,
                   anchor_x="right",
                   anchor_y="bottom",
                   align_x=-300,
                   align_y=200)

        self.manager.add(anchor)

    def on_show_view(self) -> None:
        """Handle view activation."""
        arcade.set_background_color(arcade.color.DARK_BLUE_GRAY)
        self.on_resize(self.window.width, self.window.height)
        self.manager.enable()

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

    def on_hide_view(self) -> None:
        """Disable interactions when view is hidden."""
        self.manager.disable()

    def on_draw(self) -> None:
        """Render the menu view elements."""
        self.clear()
        self.window.default_camera.use()
        self.background_list.draw()
        self.manager.draw()


class DifficultySelectionView(arcade.View):
    """View to select a specific map difficulty tier."""

    def __init__(self) -> None:
        """Initialize the difficulty selection menu."""
        super().__init__()
        self.manager = arcade.gui.UIManager()
        self.v_box = arcade.gui.UIBoxLayout()
        self.t_box = arcade.gui.UIBoxLayout()
        self.background = arcade.Sprite("inc/UI/background.png")
        self.background_list: arcade.SpriteList[arcade.Sprite] = \
            arcade.SpriteList()
        self.background_list.append(self.background)
        logo_fly_in = arcade.Sprite("inc/UI/logo_fly_in.png", scale=0.12)
        login = arcade.Sprite("inc/UI/user.png", scale=0.2)
        halo_button_style = {
            "normal": {
                "font_size": 14,
                "font_color": arcade.color.WHITE,
                "bg": (13, 20, 56, 120),
            },
            "hover": {
                "font_size": 15,
                "font_color": arcade.color.WHITE,
                "bg": (170, 123, 58, 120),
            },
            "press": {
                "font_size": 16,
                "font_color": arcade.color.WHITE,
                "bg": (170, 123, 58, 200),
            }
        }

        self.logo_widget = UISpriteWidget(sprite=logo_fly_in,
                                          width=logo_fly_in.width,
                                          height=logo_fly_in.height)
        self.t_box.add(self.logo_widget.with_padding(bottom=20))

        self.login_widget = UISpriteWidget(sprite=login,
                                           width=login.width,
                                           height=login.height)
        self.t_box.add(self.login_widget.with_padding(bottom=20))

        title = arcade.gui.UILabel(text="Difficulty",
                                   font_size=24,
                                   text_color=arcade.color.CYAN,
                                   bold=True)
        self.v_box.add(title.with_padding(bottom=30))

        difficulties: list[str] = ["easy", "medium", "hard", "challenger"]

        for difficulty in difficulties:
            btn = arcade.gui.UIFlatButton(text=difficulty,
                                          width=300,
                                          style=halo_button_style)
            self.v_box.add(btn.with_padding(bottom=10))

            @btn.event("on_click")
            def on_click_difficulty(event: arcade.gui.UIOnClickEvent) -> None:
                selected_difficulty = event.source.text
                self.window.show_view(MapSelectionView(selected_difficulty))

        back_btn = arcade.gui.UIFlatButton(text="Back",
                                           width=300,
                                           style=halo_button_style)
        self.v_box.add(back_btn.with_padding(top=20))

        @back_btn.event("on_click")
        def on_click_back(event: arcade.gui.UIOnClickEvent) -> None:
            self.window.show_view(MenuView())

        anchor = arcade.gui.UIAnchorLayout()

        anchor.add(child=self.v_box,
                   anchor_x="left",
                   anchor_y="bottom",
                   align_x=20,
                   align_y=200)

        anchor.add(child=self.t_box,
                   anchor_x="right",
                   anchor_y="bottom",
                   align_x=-300,
                   align_y=200)

        self.manager.add(anchor)

    def on_show_view(self) -> None:
        """Handle view activation."""
        arcade.set_background_color(arcade.color.DARK_BLUE_GRAY)
        self.on_resize(self.window.width, self.window.height)
        self.manager.enable()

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

    def on_hide_view(self) -> None:
        """Disable the UI manager when leaving the view."""
        self.manager.disable()

    def on_draw(self) -> None:
        """Render the difficulty view elements."""
        self.clear()
        self.window.default_camera.use()
        self.background_list.draw()
        self.manager.draw()


class MapSelectionView(arcade.View):
    """View to select a specific map from a selected difficulty tier."""

    def __init__(self, difficulty: str) -> None:
        """Initialize map selection list.

        Args:
            difficulty: The requested difficulty level directory to scan.
        """
        super().__init__()
        self.manager = arcade.gui.UIManager()
        self.v_box = arcade.gui.UIBoxLayout()
        self.t_box = arcade.gui.UIBoxLayout()
        self.background = arcade.Sprite("inc/UI/background.png")
        self.background_list: arcade.SpriteList[arcade.Sprite] = \
            arcade.SpriteList()
        self.background_list.append(self.background)
        logo_fly_in = arcade.Sprite("inc/UI/logo_fly_in.png", scale=0.12)
        login = arcade.Sprite("inc/UI/user.png", scale=0.2)
        halo_button_style = {
            "normal": {
                "font_size": 14,
                "font_color": arcade.color.WHITE,
                "bg": (13, 20, 56, 120),
            },
            "hover": {
                "font_size": 15,
                "font_color": arcade.color.WHITE,
                "bg": (170, 123, 58, 120),
            },
            "press": {
                "font_size": 16,
                "font_color": arcade.color.WHITE,
                "bg": (170, 123, 58, 200),
            }
        }

        self.logo_widget = UISpriteWidget(sprite=logo_fly_in,
                                          width=logo_fly_in.width,
                                          height=logo_fly_in.height)
        self.t_box.add(self.logo_widget.with_padding(bottom=20))

        self.login_widget = UISpriteWidget(sprite=login,
                                           width=login.width,
                                           height=login.height)
        self.t_box.add(self.login_widget.with_padding(bottom=20))

        title = arcade.gui.UILabel(text=f"{difficulty.capitalize()} Maps",
                                   font_size=24,
                                   text_color=arcade.color.CYAN,
                                   bold=True)
        self.v_box.add(title.with_padding(bottom=30))

        maps_path = Path("maps") / difficulty
        map_files = sorted(maps_path.glob("*.txt"))

        for map_file in map_files:
            btn = arcade.gui.UIFlatButton(text=map_file.stem,
                                          width=300,
                                          style=halo_button_style)
            self.v_box.add(btn.with_padding(bottom=10))

            @btn.event("on_click")
            def on_click_map(event: arcade.gui.UIOnClickEvent) -> None:
                self.launch_simulation(f"{maps_path}/{event.source.text}.txt")

        back_btn = arcade.gui.UIFlatButton(text="Back",
                                           width=300,
                                           style=halo_button_style)
        self.v_box.add(back_btn.with_padding(top=20))

        @back_btn.event("on_click")
        def on_click_back(event: arcade.gui.UIOnClickEvent) -> None:
            self.window.show_view(DifficultySelectionView())

        anchor = arcade.gui.UIAnchorLayout()

        anchor.add(child=self.v_box,
                   anchor_x="left",
                   anchor_y="bottom",
                   align_x=20,
                   align_y=200)

        anchor.add(child=self.t_box,
                   anchor_x="right",
                   anchor_y="bottom",
                   align_x=-300,
                   align_y=200)

        self.manager.add(anchor)

    def launch_simulation(self, map_name: str) -> None:
        """Parse, solve and launch the simulation for the selected map."""
        try:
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

            formatter = Formatter(solver)
            final_output = formatter.drones_to_turns()
            total_turns = len(final_output)

            print("==========================================================")
            print("                    WARTHOG MOVEMENT LOG                  ")
            print("==========================================================")
            print(f"Total Warthogs Deployed: {parser.drone_number} "
                  f"| Total Turns to Evacuation: {total_turns}")
            print("==========================================================")
            for turn_log in final_output:
                print(turn_log)
            print("==========================================================")

            def transition_to_credits(total_turns: int = 0,
                                      num_drones: int = 0,
                                      final_output_param: list[str]
                                      | None = None
                                      ) -> None:
                safe_output = final_output_param if final_output_param is \
                    not None else final_output
                safe_drones = parser.drone_number if parser.drone_number \
                    is not None else 0
                credit_view = CreditView(total_turns,
                                         safe_drones,
                                         safe_output)
                self.window.show_view(credit_view)

            sim_view = SimulationView(network, solver.paths,
                                      final_output,
                                      transition_to_credits)

            self.window.show_view(sim_view)
            sim_view.on_resize(self.window.width, self.window.height)
        except ValueError as e:
            print(f"Error loading map: {e}")
        except FileNotFoundError as e:
            print(f"Error loading map: {e}")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")

    def on_show_view(self) -> None:
        """Handle view activation."""
        arcade.set_background_color(arcade.color.DARK_BLUE_GRAY)
        self.on_resize(self.window.width, self.window.height)
        self.manager.enable()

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

    def on_hide_view(self) -> None:
        """Disable interactions when view is hidden."""
        self.manager.disable()

    def on_draw(self) -> None:
        """Render the map Selection elements."""
        self.clear()
        self.window.default_camera.use()
        self.background_list.draw()
        self.manager.draw()
