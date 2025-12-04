import argparse
import networkx as nx
import matplotlib.pyplot as plt
import random
import sys
import os

def load_graph(filename):
    """Load graph from GML file with error checking"""
    if not os.path.exists(filename):
        print(f"Error: File '{filename}' not found", file=sys.stderr)
        sys.exit(1)
    
    try:
        G = nx.read_gml(filename, destringizer=int)
    except Exception as e:
        print(f"Error: Cannot read GML file - {e}", file=sys.stderr)
        sys.exit(1)
    
    if len(G.nodes()) == 0:
        print("Error: Graph is empty", file=sys.stderr)
        sys.exit(1)
    
    return G

def validate_initiators(G, initiators):
    """Validate and warn about invalid initiator nodes"""
    valid_initiators = []
    for node in initiators:
        if node in G.nodes():
            valid_initiators.append(node)
        else:
            print(f"Warning: Initiator '{node}' not found in graph, ignoring", file=sys.stderr)
    
    if not valid_initiators:
        print("Error: No valid initiator nodes found", file=sys.stderr)
        sys.exit(1)
    
    return valid_initiators

def validate_probability(value, name):
    """Validate probability is between 0 and 1"""
    if not 0 <= value <= 1:
        print(f"Error: {name} must be between 0 and 1, got {value}", file=sys.stderr)
        sys.exit(1)

def plot_graph(G, title, state_key):
    """Plot graph with colored nodes"""
    try:
        plt.figure(figsize=(10, 8))
        pos = nx.spring_layout(G, seed=42)
        
        if state_key == 'active':
            colors = ['red' if G.nodes[n].get('active') else 'lightblue' for n in G.nodes()]
            nx.draw(G, pos, node_color=colors, with_labels=True, node_size=500, arrows=True)
        else:
            color_map = {
                'Susceptible': 'lightblue', 
                'Infected': 'red', 
                'Recovered': 'green', 
                'Dead': 'black', 
                'Vaccinated': 'yellow'
            }
            colors = [color_map[G.nodes[n]['state']] for n in G.nodes()]
            nx.draw(G, pos, node_color=colors, with_labels=True, node_size=500, arrows=True)
            
            # Legend
            for state, color in color_map.items():
                plt.plot([], [], 'o', color=color, label=state, markersize=10)
            plt.legend()
        
        plt.title(title)
        plt.show()
    except Exception as e:
        print(f"Warning: Could not display plot - {e}", file=sys.stderr)

def plot_timeline(data, title, ylabel):
    """Plot timeline data"""
    try:
        plt.figure(figsize=(10, 6))
        plt.plot(data, marker='o')
        plt.xlabel('Time Period')
        plt.ylabel(ylabel)
        plt.title(title)
        plt.grid(True)
        plt.show()
    except Exception as e:
        print(f"Warning: Could not display plot - {e}", file=sys.stderr)

def cascade_simulation(G, initiators, threshold, interactive, plot_flag):
    """Simulate cascade effect"""
    try:
        # Initialize
        for node in G.nodes():
            G.nodes[node]['active'] = node in initiators
        
        new_infections = [len(initiators)]
        round_num = 0
        
        if interactive:
            plot_graph(G, f"Cascade - Round {round_num}", 'active')
        
        # Propagate cascade
        while True:
            round_num += 1
            activated = []
            
            for node in G.nodes():
                if not G.nodes[node]['active']:
                    pred = list(G.predecessors(node))
                    if pred:
                        active_count = sum(1 for p in pred if G.nodes[p]['active'])
                        if active_count / len(pred) >= threshold:
                            G.nodes[node]['active'] = True
                            activated.append(node)
            
            if not activated:
                break
            
            new_infections.append(len(activated))
            if interactive:
                plot_graph(G, f"Cascade - Round {round_num}", 'active')
        
        # Results
        total_active = sum(1 for n in G.nodes() if G.nodes[n]['active'])
        print(f"\nCascade Results:")
        print(f"Total activated: {total_active}/{len(G.nodes())}")
        print(f"Rounds: {round_num}")
        
        if plot_flag:
            plot_timeline(new_infections, "Cascade: New Activations", "New Activations")
        
        if not interactive:
            plot_graph(G, "Final Cascade State", 'active')
    
    except Exception as e:
        print(f"Error during cascade simulation: {e}", file=sys.stderr)
        sys.exit(1)

def covid_simulation(G, initiators, p_inf, p_death, lifespan, shelter, vaccination, interactive, plot_flag):
    """Simulate COVID-19 SIRS model"""
    try:
        nodes = list(G.nodes())
        
        # Initialize all as susceptible
        for node in nodes:
            G.nodes[node]['state'] = 'Susceptible'
            G.nodes[node]['days_infected'] = 0
        
        # Vaccinate random nodes
        if vaccination > 0:
            num_vac = int(len(nodes) * vaccination)
            if num_vac > 0:
                vac_nodes = random.sample(nodes, num_vac)
                for node in vac_nodes:
                    G.nodes[node]['state'] = 'Vaccinated'
        
        # Shelter random susceptible nodes
        sheltered = set()
        if shelter > 0:
            available = [n for n in nodes if G.nodes[n]['state'] == 'Susceptible']
            num_shelter = int(len(nodes) * shelter)
            if available and num_shelter > 0:
                sheltered = set(random.sample(available, min(num_shelter, len(available))))
        
        # Infect initiators
        infected_count = 0
        for node in initiators:
            if G.nodes[node]['state'] == 'Susceptible':
                G.nodes[node]['state'] = 'Infected'
                infected_count += 1
            elif G.nodes[node]['state'] == 'Vaccinated':
                print(f"Warning: Initiator {node} is vaccinated, cannot be infected", file=sys.stderr)
        
        if infected_count == 0:
            print("Error: No initiators could be infected (all vaccinated or invalid)", file=sys.stderr)
            sys.exit(1)
        
        # Simulation
        new_infections = []
        
        for day in range(lifespan):
            daily_infections = 0
            to_infect = []
            
            # Process each infected node
            for node in nodes:
                if G.nodes[node]['state'] == 'Infected':
                    # Check death
                    if random.random() < p_death:
                        G.nodes[node]['state'] = 'Dead'
                        continue
                    
                    # Check recovery (after 14 days)
                    G.nodes[node]['days_infected'] += 1
                    if G.nodes[node]['days_infected'] >= 14:
                        G.nodes[node]['state'] = 'Recovered'
                        G.nodes[node]['days_infected'] = 0
                        continue
                    
                    # Spread to neighbors
                    if node not in sheltered:
                        for neighbor in G.successors(node):
                            if neighbor not in sheltered and G.nodes[neighbor]['state'] == 'Susceptible':
                                if random.random() < p_inf:
                                    to_infect.append(neighbor)
            
            # Apply infections
            for node in to_infect:
                G.nodes[node]['state'] = 'Infected'
                daily_infections += 1
            
            # Recovered can become susceptible (SIRS)
            for node in nodes:
                if G.nodes[node]['state'] == 'Recovered' and random.random() < 0.01:
                    G.nodes[node]['state'] = 'Susceptible'
            
            new_infections.append(daily_infections)
            
            if interactive:
                plot_graph(G, f"COVID-19 - Day {day}", 'state')
            
            # Stop if no infected
            if not any(G.nodes[n]['state'] == 'Infected' for n in nodes):
                print(f"\nEnded at day {day} - no infections remaining")
                break
        
        # Results
        counts = {
            'Susceptible': 0, 
            'Infected': 0, 
            'Recovered': 0, 
            'Dead': 0, 
            'Vaccinated': 0
        }
        for node in nodes:
            counts[G.nodes[node]['state']] += 1
        
        print(f"\nCOVID-19 Results:")
        for state, count in counts.items():
            print(f"{state}: {count}")
        print(f"Total affected: {counts['Infected'] + counts['Recovered'] + counts['Dead']}")
        
        if plot_flag:
            plot_timeline(new_infections, "COVID-19: New Infections per Day", "New Infections")
        
        if not interactive:
            plot_graph(G, "Final COVID-19 State", 'state')
    
    except Exception as e:
        print(f"Error during COVID simulation: {e}", file=sys.stderr)
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description='Network simulation')
    parser.add_argument('graph_file', help='Graph GML file')
    parser.add_argument('--action', choices=['cascade', 'covid'], required=True)
    parser.add_argument('--initiator', required=True, help='Comma-separated node IDs')
    parser.add_argument('--threshold', type=float, default=0.5)
    parser.add_argument('--probability_of_infection', type=float, default=0.02)
    parser.add_argument('--probability_of_death', type=float, default=0.01)
    parser.add_argument('--lifespan', type=int, default=100)
    parser.add_argument('--shelter', type=float, default=0.0)
    parser.add_argument('--vaccination', type=float, default=0.0)
    parser.add_argument('--plot', action='store_true')
    parser.add_argument('--interactive', action='store_true')
    
    args = parser.parse_args()
    
    # Validate parameters
    if args.action == 'cascade':
        validate_probability(args.threshold, "threshold")
    else:
        validate_probability(args.probability_of_infection, "probability_of_infection")
        validate_probability(args.probability_of_death, "probability_of_death")
        validate_probability(args.shelter, "shelter")
        validate_probability(args.vaccination, "vaccination")
        
        if args.lifespan <= 0:
            print(f"Error: lifespan must be positive, got {args.lifespan}", file=sys.stderr)
            sys.exit(1)
    
    # Load graph
    G = load_graph(args.graph_file)
    
    # Parse and validate initiators
    try:
        initiators = [i.strip() for i in args.initiator.split(',')]
        # Try converting to int
        try:
            initiators = [int(i) for i in initiators]
        except ValueError:
            pass  # Keep as strings
    except Exception as e:
        print(f"Error: Invalid initiator format - {e}", file=sys.stderr)
        sys.exit(1)
    
    initiators = validate_initiators(G, initiators)
    
    # Run simulation
    if args.action == 'cascade':
        cascade_simulation(G, initiators, args.threshold, args.interactive, args.plot)
    else:
        covid_simulation(G, initiators, args.probability_of_infection, 
                        args.probability_of_death, args.lifespan, 
                        args.shelter, args.vaccination, args.interactive, args.plot)

if __name__ == "__main__":
    main()