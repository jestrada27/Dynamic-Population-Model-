# Network Dynamic Population Model

## Description
This program simulates cascade effects and COVID-19 spread using the SIRS model on network graphs.

## Requirements
- Python
- NetworkX
- Matplotlib

## Installation
```bash
pip install networkx matplotlib
```

## Usage

### Cascade Simulation
```bash
python ./dynamic_population.py graph.gml --action cascade --initiator 1,2,5 --threshold 0.33 --plot
```

### COVID-19 Simulation
```bash
python ./dynamic_population.py graph.gml --action covid --initiator 3,4 --probability_of_infection 0.02 --lifespan 100 --shelter 0.3 --vaccination 0.24
```

## Parameters
- `graph_file`: Path to GML graph file
- `--action`: Either 'cascade' or 'covid'
- `--initiator`: Comma-separated node IDs
- `--threshold`: Cascade threshold (0-1)
- `--probability_of_infection`: Infection probability (0-1)
- `--probability_of_death`: Death probability (0-1)
- `--lifespan`: Number of simulation days
- `--shelter`: Proportion of sheltered nodes (0-1)
- `--vaccination`: Proportion vaccinated (0-1)
- `--plot`: Show timeline plot
- `--interactive`: Show graph at each step

## Example Output
The program displays:
- Final graph visualization
- Statistics (total affected, rounds, state counts)
- Optional timeline plots