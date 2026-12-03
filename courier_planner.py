import heapq
import random
import time

# ==========================================
# PHASE 1: COURIER PROBLEM & DATA DESIGN
# ==========================================
class Parcel:
    def __init__(self, parcel_id, weight, value, deadline, destination):
        self.parcel_id = parcel_id
        self.weight = weight        # in kg
        self.value = value          # priority/revenue score
        self.deadline = deadline    # hours remaining
        self.destination = destination

    def __repr__(self):
        return (f"{self.parcel_id}(wt={self.weight}kg, val={self.value}, "
                f"dl={self.deadline}h, dest={self.destination})")


# ==========================================
# PHASE 2A: SORTING (MERGE SORT BY DEADLINE)
# ==========================================
def merge_sort_parcels(parcels):
    if len(parcels) <= 1:
        return parcels

    mid = len(parcels) // 2
    left = merge_sort_parcels(parcels[:mid])
    right = merge_sort_parcels(parcels[mid:])

    return merge(left, right)


def merge(left, right):
    sorted_list = []
    i = j = 0
    while i < len(left) and j < len(right):
        # Earlier deadline comes first; tie-break by higher value
        if (left[i].deadline < right[j].deadline or
                (left[i].deadline == right[j].deadline and left[i].value >= right[j].value)):
            sorted_list.append(left[i])
            i += 1
        else:
            sorted_list.append(right[j])
            j += 1

    sorted_list.extend(left[i:])
    sorted_list.extend(right[j:])
    return sorted_list


# ==========================================
# PHASE 2B: BOX FILLING (0/1 KNAPSACK DP)
# ==========================================
def knapsack_box_filling(parcels, capacity):
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    # Build DP table
    for i in range(1, n + 1):
        wt = parcels[i - 1].weight
        val = parcels[i - 1].value
        for w in range(capacity + 1):
            if wt <= w:
                dp[i][w] = max(val + dp[i - 1][w - wt], dp[i - 1][w])
            else:
                dp[i][w] = dp[i - 1][w]

    # Backtrack to find selected parcels
    selected_parcels = []
    w = capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            selected_parcels.append(parcels[i - 1])
            w -= parcels[i - 1].weight

    selected_parcels.reverse()
    return dp[n][capacity], selected_parcels, dp


# ==========================================
# PHASE 3: GRAPH PROCESSING (DIJKSTRA + TSP)
# ==========================================
def dijkstra(graph, start):
    distances = {node: float('inf') for node in graph}
    distances[start] = 0
    pq = [(0, start)]

    while pq:
        curr_dist, u = heapq.heappop(pq)
        if curr_dist > distances[u]:
            continue
        for v, weight in graph[u].items():
            new_dist = curr_dist + weight
            if new_dist < distances[v]:
                distances[v] = new_dist
                heapq.heappush(pq, (new_dist, v))

    return distances


def nearest_neighbor_tsp(graph, depot, stops):
    unique_stops = list(set(stops))
    if depot in unique_stops:
        unique_stops.remove(depot)

    # Precompute all-pairs shortest distances from relevant nodes
    relevant_nodes = [depot] + unique_stops
    shortest_paths = {node: dijkstra(graph, node) for node in relevant_nodes}

    unvisited = set(unique_stops)
    current = depot
    route = [depot]
    total_distance = 0

    while unvisited:
        nearest = min(unvisited, key=lambda city: shortest_paths[current][city])
        total_distance += shortest_paths[current][nearest]
        current = nearest
        route.append(current)
        unvisited.remove(current)

    # Return to depot
    total_distance += shortest_paths[current][depot]
    route.append(depot)
    return route, total_distance, shortest_paths


# ==========================================
# PHASE 4: PERFORMANCE TESTING & BENCHMARKING
# ==========================================
def run_benchmark(num_parcels, capacity=100):
    nodes = ["Depot", "Zone_A", "Zone_B", "Zone_C", "Zone_D", "Zone_E"]
    sample_graph = {
        "Depot":  {"Zone_A": 4, "Zone_B": 8},
        "Zone_A": {"Depot": 4, "Zone_B": 3, "Zone_C": 7},
        "Zone_B": {"Depot": 8, "Zone_A": 3, "Zone_D": 5},
        "Zone_C": {"Zone_A": 7, "Zone_D": 2, "Zone_E": 6},
        "Zone_D": {"Zone_B": 5, "Zone_C": 2, "Zone_E": 4},
        "Zone_E": {"Zone_C": 6, "Zone_D": 4}
    }

    random.seed(42)
    dataset = [
        Parcel(
            f"P{i+1}",
            random.randint(2, 20),
            random.randint(10, 100),
            random.randint(1, 24),
            random.choice(nodes[1:])
        )
        for i in range(num_parcels)
    ]

    t0 = time.perf_counter()
    sorted_p = merge_sort_parcels(dataset)
    t1 = time.perf_counter()

    _, packed, _ = knapsack_box_filling(sorted_p, capacity)
    t2 = time.perf_counter()

    stops = [p.destination for p in packed]
    nearest_neighbor_tsp(sample_graph, "Depot", stops)
    t3 = time.perf_counter()

    return {
        "parcels": num_parcels,
        "sort_ms": (t1 - t0) * 1000,
        "dp_ms": (t2 - t1) * 1000,
        "route_ms": (t3 - t2) * 1000,
        "total_ms": (t3 - t0) * 1000
    }


# ==========================================
# MAIN EXECUTION (SAMPLE RUN + BENCHMARKS)
# ==========================================
if __name__ == "__main__":
    # Sample Delivery Graph
    city_graph = {
        "Depot":  {"Zone_A": 4, "Zone_B": 8},
        "Zone_A": {"Depot": 4, "Zone_B": 3, "Zone_C": 7},
        "Zone_B": {"Depot": 8, "Zone_A": 3, "Zone_D": 5},
        "Zone_C": {"Zone_A": 7, "Zone_D": 2, "Zone_E": 6},
        "Zone_D": {"Zone_B": 5, "Zone_C": 2, "Zone_E": 4},
        "Zone_E": {"Zone_C": 6, "Zone_D": 4}
    }

    # Sample Parcels
    parcels = [
        Parcel("P1", 10, 60, 4, "Zone_A"),
        Parcel("P2", 20, 100, 2, "Zone_C"),
        Parcel("P3", 30, 120, 6, "Zone_E"),
        Parcel("P4", 15, 80, 1, "Zone_B"),
        Parcel("P5", 25, 90, 3, "Zone_D"),
    ]
    van_capacity = 50

    print("=== PHASE 2A: SORTED PARCELS (BY DEADLINE) ===")
    sorted_parcels = merge_sort_parcels(parcels)
    for p in sorted_parcels:
        print(" ", p)

    print("\n=== PHASE 2B: 0/1 KNAPSACK PACKING PLAN ===")
    max_val, chosen_parcels, dp_table = knapsack_box_filling(sorted_parcels, van_capacity)
    total_wt = sum(p.weight for p in chosen_parcels)
    print(f"Van Capacity: {van_capacity} kg | Used: {total_wt} kg | Max Priority Value: {max_val}")
    for p in chosen_parcels:
        print("  Selected ->", p)

    print("\n=== PHASE 3: DIJKSTRA + NEAREST-NEIGHBOR TSP ROUTE ===")
    delivery_stops = [p.destination for p in chosen_parcels]
    route, total_km, shortest = nearest_neighbor_tsp(city_graph, "Depot", delivery_stops)
    print("Shortest Distances from Depot:", shortest["Depot"])
    print("Optimized Delivery Route:", " -> ".join(route))
    print(f"Total Route Length: {total_km} km")

    print("\n=== PHASE 4: RUNTIME PERFORMANCE BENCHMARK ===")
    print(f"{'Dataset Size':<14} | {'Sort (ms)':<10} | {'0/1 DP (ms)':<12} | {'Routing (ms)':<13} | {'Total (ms)':<10}")
    print("-" * 70)
    for size in [10, 100, 500, 1000]:
        res = run_benchmark(size, capacity=100)
        print(f"{res['parcels']:<14} | {res['sort_ms']:<10.3f} | {res['dp_ms']:<12.3f} | "
              f"{res['route_ms']:<13.3f} | {res['total_ms']:<10.3f}")