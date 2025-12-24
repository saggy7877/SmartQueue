#include <iostream>
#include <vector>
#include <limits>

struct ServicePoint {
    int id;
    int current_load;
    double avg_service_time; // seconds per customer
};

// Decide best counter based on load + speed
int choose_best_counter(const std::vector<ServicePoint>& points) {
    double best_score = std::numeric_limits<double>::max();
    int best_id = -1;

    for (auto& sp : points) {
        // Score = queue length * avg service time
        double score = sp.current_load * sp.avg_service_time;
        if (score < best_score) {
            best_score = score;
            best_id = sp.id;
        }
    }
    return best_id;
}

int main() {
    int n;
    std::cin >> n; // number of counters
    std::vector<ServicePoint> points(n);

    for (int i = 0; i < n; i++) {
        std::cin >> points[i].id >> points[i].current_load >> points[i].avg_service_time;
    }

    int best = choose_best_counter(points);
    std::cout << best << std::endl;
    return 0;
}
