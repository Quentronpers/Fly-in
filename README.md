*This project has been created as part of the 42 curriculum by qdecross.*

# Fly-in: Mission Control

## Description
Fly-in is an advanced drone logistics and routing simulation engine. The primary goal of this project is to design a highly optimized algorithmic system capable of navigating a fleet of autonomous drones from a central starting hub to a target evacuation zone in the fewest possible simulation turns.

The simulation operates within a strictly constrained environment:
* **Zone Capacities:** Hubs can only hold a limited number of drones simultaneously (`max_drones`).
* **Connection Limits:** Flight paths between hubs have strict bandwidth capacities (`max_link_capacity`).
* **Dynamic Topology:** The network consists of standard zones, blocked areas, priority routes, and restricted zones requiring multi-turn transit.

---

## Algorithm Choices & Implementation Strategy

Routing multiple entities through a constrained network without collisions or deadlocks is a complex problem. A simple pathfinding algorithm like A* or Dijkstra applied to individual drones would fail here. Why? Because A* calculates the best path for *one* drone at a time, making it blind to traffic jams, hub capacities, and the necessity of "strategic waiting" to let higher-priority traffic pass.

To achieve an absolute mathematical optimum for the *entire fleet*, this engine models the simulation as a **Maximum Flow Problem** applied to a **Time-Expanded Graph (TEG)**.

### 1. The Time-Expanded Graph (TEG) Concept
Instead of looking at the map as a static 2D space, we expand it into a 3D topology where the third dimension is **Time (Turns)**. We duplicate the entire network for every single turn of the simulation. 

In this graph, a physical hub `A` becomes multiple temporal nodes: `A_T0`, `A_T1`, `A_T2`... Drones do not move "through space"; they move "through time".

A drone at hub `A` at Turn 0 has two choices:
1. **Move to Hub B:** Represented by a directed edge from `A_T0` to `B_T1`.
2. **Wait in place:** Represented by a directed edge from `A_T0` to `A_T1`.

### 2. Concrete Example: The Bottleneck Problem
Imagine a simple map: 2 Drones are at `Start` and need to reach `Goal`. They must pass through Hub `A`. 
**Constraint:** Hub `A` is tiny and has a `max_drones = 1` capacity.

If we route Drone 1, it takes the path `Start` -> `A` -> `Goal`.
If we route Drone 2, it crashes into Drone 1 at Hub `A` because the capacity is exceeded.

**Here is how the Time-Expanded Graph natively solves this:**

```mermaid
graph LR
    subgraph Turn 0
        S0((Start_T0))
        A0((Hub A_T0))
    end
    
    subgraph Turn 1
        S1((Start_T1))
        A1((Hub A_T1))
        G1((Goal_T1))
    end

    subgraph Turn 2
        A2((Hub A_T2))
        G2((Goal_T2))
    end

    subgraph Turn 3
        G3((Goal_T3))
    end

    %% Movement Edges
    S0 --"Move (Cap: 1)"--> A1
    S1 --"Move (Cap: 1)"--> A2
    A1 --"Move (Cap: 1)"--> G2
    A2 --"Move (Cap: 1)"--> G3

    %% Waiting Edges
    S0 -."Wait (Cap: ∞)".-> S1
    A0 -."Wait (Cap: 1)".-> A1
    A1 -."Wait (Cap: 1)".-> A2
    
    %% Flow coloring
    style S0 fill:#2d3748,color:#fff
    style A1 fill:#b83232,color:#fff,stroke:#fff,stroke-width:2px
    style G2 fill:#276749,color:#fff
```

*In the graph above, Hub A's capacity is represented by the bandwidth of the edges.*

### 3. Edmonds-Karp in Action: The BFS Magic
To solve the bottleneck, we use the **Edmonds-Karp algorithm**, which relies on a Breadth-First Search (BFS) to find the shortest augmenting path in the residual graph. 

Why BFS? Because BFS explores the graph layer by layer. In our Time-Expanded Graph, finding the shortest path in terms of "number of edges" inherently guarantees finding the path that arrives at the earliest possible temporal layer (Turn).

**Step-by-step Execution on the Bottleneck:**

* **Iteration 1 (Routing Drone 1):**
    1. The BFS starts at `Start_T0`.
    2. It explores available edges: `Start_T1` (Wait) and `Hub A_T1` (Move).
    3. It continues expanding and reaches `Goal_T2` via `Hub A_T1`.
    4. **Path Found:** `Start_T0` $\rightarrow$ `Hub A_T1` $\rightarrow$ `Goal_T2` (Length: 2 edges).
    5. **Flow Update:** 1 unit of flow is pushed. The residual capacity of the edge `Start_T0` $\rightarrow$ `Hub A_T1` becomes **0**.

* **Iteration 2 (Routing Drone 2):**
    1. The BFS starts again at `Start_T0` for the second drone.
    2. It tries to use the edge `Start_T0` $\rightarrow$ `Hub A_T1`, but mathematically, its capacity is now **0**. This path is effectively blocked.
    3. The BFS is forced to take the only available edge with remaining capacity: the "Wait" edge to `Start_T1`.
    4. From `Start_T1`, the edge to `Hub A_T2` is fully available (since Drone 1 only consumed the capacity at Turn 1).
    5. **Path Found:** `Start_T0` $\rightarrow$ `Start_T1` $\rightarrow$ `Hub A_T2` $\rightarrow$ `Goal_T3` (Length: 3 edges).
    6. **Flow Update:** 1 unit of flow is pushed. 

```mermaid
graph TD
    
    subgraph Iteration 2: Drone 2 Path
        S0_2(Start_T0) -.->|Blocked Cap:0| A1_2(Hub A_T1)
        S0_2 -->|Wait| S1_2(Start_T1)
        S1_2 -->|Move| A2_2(Hub A_T2)
        A2_2 -->|Move| G3_2(Goal_T3)
    end
    subgraph Iteration 1: Drone 1 Path
        S0_1(Start_T0) -->|Move| A1_1(Hub A_T1)
        A1_1 -->|Move| G2_1(Goal_T2)
    end

    style S0_1 fill:#2d3748,color:#fff
    style A1_1 fill:#b83232,color:#fff
    style G2_1 fill:#276749,color:#fff
    
    style S0_2 fill:#2d3748,color:#fff
    style S1_2 fill:#4a5568,color:#fff
    style A2_2 fill:#b83232,color:#fff
    style G3_2 fill:#276749,color:#fff
    style A1_2 fill:#718096,stroke-dasharray: 5 5
```

### 4. Extraction & Final Output
Once the maximum flow equals the total number of drones, the algorithm stops. We extract the edges carrying flow and translate them back into the required simulation output. 
The mathematical result perfectly matches the logical requirement: Drone 1 proceeds immediately, while Drone 2 waits one turn at the start to avoid a collision at Hub A, reaching the goal exactly one turn later.

### 5. The Restricted Zone Problem
The subject states that moving to a `restricted` zone takes 2 turns, and a drone *must* arrive exactly on the second turn. It cannot wait on the connection.

We solve this gracefully by injecting a dummy **Transit Node** into the temporal graph. This node exists only to force the drone to spend an intermediate turn "in flight" before reaching the actual destination, effectively burning exactly 2 turns without occupying the destination prematurely.

```mermaid
graph LR
    Origin((Origin<br/>T=0)) == Enter Link ==> Transit[[Transit Node<br/>T=1]]
    Transit == Arrive ==> Dest((Restricted<br/>T=2))
    
    Origin -. Invalid (1 Turn) .-> Dest
    
    style Transit fill:#744210,color:#fff,stroke-dasharray: 5 5
```

---

## Visual Representation & User Experience

The simulation provides robust visual feedback, built with the Arcade 3.0 graphics engine, transforming raw algorithmic data into a comprehensive control room experience.

* **Zero-Lag High-DPI Support:** The graphical engine queries the hardware framebuffer directly (`ctx.viewport`). This bypasses OS-level scaling, guaranteeing 100% physically accurate rendering on Retina and 4K displays without the dreaded "quarter-screen" bug.
* **Cinematic Callbacks & State Management:** Simulation transitions (like the final escape sequence) are handled via decoupled callback inversion, preventing circular dependencies and ensuring memory safety.
* **Dynamic Feedback:** Real-time drone interpolation, procedural screen shake, particle explosions, and dynamic shadow rendering are used to visually communicate the tension and mechanical rules of the simulation.
* **Graceful Error Handling:** Corrupt map topologies or invalid syntax in `.txt` files trigger internal `ValueError` exceptions that are caught by the UI. The user is presented with the error in the console while the graphical interface remains perfectly stable and responsive.

---

## Instructions

### Prerequisites
* Python 3.10 or higher.
* Recommended: A virtual environment (venv) to isolate dependencies.

### Compilation & Execution
The project is bundled with a `Makefile` to streamline deployment and testing:

* **Install dependencies (Arcade, Pydantic, etc.):**
  ```bash
  make install
  ```
* **Launch the Mission Control interface:**
  ```bash
  make run
  ```
* **Run static type checking and linters (Flake8 & Mypy):**
  ```bash
  make lint
  make lint-strict
  ```
* **Clean caches and artifacts:**
  ```bash
  make clean
  ```

---

## Resources

* **Network Flow & Time-Expanded Graphs:** * *Ford-Fulkerson Method & Edmonds-Karp Algorithm* (Introduction to Algorithms, Cormen et al.)
  * *Dynamic Network Flows* concept for routing over discrete time steps.
* **Graphics Engine:** [Arcade 3.0 Documentation](https://api.arcade.academy/en/latest/) (Particularly regarding 2D Camera projections and Context Viewports).
* **AI Usage:** Artificial Intelligence (Google Gemini) was utilized during the development phase strictly as an architectural reviewer and debugging assistant. Key tasks included:
  1. Conducting strict code reviews to ensure compliance with the subject's edge cases (e.g., verifying zone uniqueness).
  2. Resolving complex architectural debts (eliminating circular imports via Inversion of Control/Callbacks).
  3. Diagnosing and formulating the mathematical matrices (`LBWH`, `LRBT`) required to fix High-DPI (Retina) scaling issues within Arcade's OpenGL context.
  4. Structuring and refining this README documentation to clearly convey the algorithmic strategy.