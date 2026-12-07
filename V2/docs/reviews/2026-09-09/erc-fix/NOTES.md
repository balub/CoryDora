# ERC corrections

Defined the missing `differential` net class through Schematic Setup. It inherits default routing parameters; these are not an impedance-qualified USB routing prescription.

Removed redundant +3.3V and +BATT power flags and their isolated annotation stubs. The regulator and charger already provide the power-output declarations.

Preserved the user's new no-connect markers and schematic formatting. Before/after netlists have identical component-pin connectivity. Fresh ERC: **0 errors, 13 warnings**. Existing warnings remain; no checks were suppressed. PCB layout unchanged.
