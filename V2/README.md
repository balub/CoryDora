# CoryDora V2

Open **CoryDoraV2.kicad_pro** in this folder. The schematic, PCB and project library tables live beside it.

```text
V2/
├── CoryDoraV2.kicad_pro   Open this project
├── CoryDoraV2.kicad_sch   Schematic
├── CoryDoraV2.kicad_pcb   PCB layout
├── fp-lib-table          Project footprint paths
├── sym-lib-table         Project symbol paths
├── libraries/
│   ├── ISC/              nRF module symbol and footprint
│   └── MX_V2/            Switch footprints (Git submodule)
├── datasheets/           Component PDFs
├── docs/                 Reviews, layout images and check reports
└── fab/                  Manufacturing exports when generated
```

KiCad also creates ignored backup, lock and local-settings files beside the project.

## Libraries

The registered library names are unchanged:

- `Gateron_KS33_Solderable` → `libraries/MX_V2/Gateron_KS33_Solderable.pretty`
- `ISC-nRF52840-A-S&F` → `libraries/ISC`
- `ISC-nRF52840-MODULE` → `libraries/ISC/ISC-nRF52840-MODULE.kicad_sym`

Paths in the tables use `${KIPRJMOD}`, so they resolve relative to this folder on another machine. Standard KiCad libraries remain supplied by KiCad.

After cloning, initialize the switch-library submodule from the repository root:

```sh
git submodule update --init --recursive
```

The original V1 project remains at the repository root. Historical notes may mention the previous `electronics/libraries/footprints/vendor/` paths; use the library paths above for the current project.

## Validation

Layout status and remaining fabrication-review items are recorded in [docs/pcb-layout/PLACEMENT.md](docs/pcb-layout/PLACEMENT.md). Folder cleanup preserves the design files and library contents; it does not change the circuit or clear existing review warnings.
