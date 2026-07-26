# Stage 3 GUI architecture

The Stage 3 interface is divided into three layers:

1. Domain configuration describes plots and channels.
2. `polydaq.gui.presenter` converts domain objects into immutable GUI view models.
3. PyQt5 widgets render those models and call the Stage 2 acquisition services.

The initial plot widget is deliberately small. It preserves the visible three-panel
layout and live curves, but advanced Qwt interactions remain future acceptance items.
Keeping plotting behind `LivePlotWidget` prevents those future choices from spreading
through the rest of the user interface.
