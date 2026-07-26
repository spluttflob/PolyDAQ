# Documentation style

PolyDAQ uses ordinary Python docstrings, type annotations, and explanatory comments.
The intended reader may be a scientist or engineer who is not a professional Python
developer.

Every public module, class, function, and method should normally have a docstring.
Private helpers should also have docstrings when their purpose is not immediately
obvious. Comments should explain scientific meaning, protocol constraints, historical
behavior, or architectural rationale; they should not merely restate a line of code.

The project uses the Google/PEP 257 compatible style accepted by Sphinx autodoc.
Doxygen syntax is not required in Python source. Firmware may continue using Doxygen.
