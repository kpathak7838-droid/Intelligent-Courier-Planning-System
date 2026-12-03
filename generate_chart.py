import matplotlib.pyplot as plt
from courier_planner import run_benchmark

sizes = [10, 50, 100, 250, 500, 1000]
sort_times, dp_times, route_times = [], [], []

for s in sizes:
    res = run_benchmark(s, capacity=100)
    sort_times.append(res["sort_ms"])
    dp_times.append(res["dp_ms"])
    route_times.append(res["route_ms"])

plt.figure(figsize=(8, 5))
plt.plot(sizes, sort_times, marker='o', label='Merge Sort O(n log n)')
plt.plot(sizes, dp_times, marker='s', label='0/1 Knapsack DP O(n * W)')
plt.plot(sizes, route_times, marker='^', label='Dijkstra + Nearest-Neighbor TSP')

plt.title('Intelligent Courier Planning System — Runtime Performance')
plt.xlabel('Number of Parcels (Dataset Size)')
plt.ylabel('Execution Time (milliseconds)')
plt.legend()
plt.grid(True, linestyle='--', alpha=0.6)
plt.tight_layout()
plt.savefig('runtime_chart.png', dpi=300)
print("Saved runtime_chart.png successfully!")