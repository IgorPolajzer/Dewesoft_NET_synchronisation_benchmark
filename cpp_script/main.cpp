#include <deque>

namespace bsc = Dewesoft::Math::Api::Basic;

const double MID_LEVEL = 0.0; // V, edge time = crossing of this level
const double HIGH_LEVEL = 2.5; // V, signal counts as high above this
const double LOW_LEVEL = -2.5; // V, signal counts as low below this

// Which edges are measured: 2 values per period with EDGES_BOTH, 1 with rising / falling only.
const int EDGE_MODE = 1;

// Pairing limits.
const double MAX_DELAY_S = 6.0; // longest B-after-A delay (5 s + margin); older A edges are dropped
const double MAX_LEAD_S = 0.01; // B may come this much before A (jitter at ~0 delay), else dropped

struct Edge {
    double time; // s
    int dir; // +1 rising, -1 falling
};

// Schmitt-trigger edge detector with interpolated crossing time.
struct EdgeDetector {
    int state; // +1 high, -1 low, 0 unknown
    double prevValue;
    double prevTime;
    bool hasCross;
    double crossTime;

    void init(double v, double t) {
        state = v >= HIGH_LEVEL ? 1 : v <= LOW_LEVEL ? -1 : 0;
        prevValue = v;
        prevTime = t;
        hasCross = false;
        crossTime = 0.0;
    }

    // Feeds one sample; returns true and the edge if an edge was confirmed at this sample.
    bool process(double v, double t, Edge &edge) {
        if (prevValue < MID_LEVEL != v < MID_LEVEL) {
            // Last crossing before reaching the level wins (noise around MID_LEVEL).
            crossTime = prevTime + (MID_LEVEL - prevValue) / (v - prevValue) * (t - prevTime);
            hasCross = true;
        }
        prevValue = v;
        prevTime = t;

        int newState = state;
        if (v >= HIGH_LEVEL) {
            newState = 1;
        } else if (v <= LOW_LEVEL) {
            newState = -1;
        } else {
            return false;
        }

        const bool isEdge = state != 0 && newState != state && hasCross;
        state = newState;
        hasCross = false;

        if (!isEdge) {
            return false;
        }

        edge.time = crossTime;
        edge.dir = newState;
        return true;
    }
};

class Module : public bsc::MathModule {
public:
    Module();

    ~Module();

    void configure() override;

    void start() override;

    void stop() override;

    void clear() override;

    void calculate() override;

private:
    void reset();

    void addEdge(std::deque<Edge> &queue, const Edge &edge);

    bool pairEdges(double &delta);

    bool started;
    double prevEndTime;
    EdgeDetector detA;
    EdgeDetector detB;
    std::deque<Edge> edgesA; // A edges waiting for their B edge
    std::deque<Edge> edgesB; // B edges waiting for their A edge (B slightly earlier due to jitter)
};

inline Module::Module() {
    reset();
}

inline Module::~Module() {
}

inline void Module::configure() {
}

inline void Module::start() {
    reset();
}

inline void Module::stop() {
}

inline void Module::clear() {
}

inline void Module::reset() {
    started = false;
    prevEndTime = 0.0;
    edgesA.clear();
    edgesB.clear();
}

inline void Module::addEdge(std::deque<Edge> &queue, const Edge &edge) {
    if (edge.dir == EDGE_MODE) {
        queue.push_back(edge);
    }
}

// Pairs the oldest A and B edges; returns true with delta = tB - tA for the last valid pair.
inline bool Module::pairEdges(double &delta) {
    bool found = false;
    while (!edgesA.empty() && !edgesB.empty()) {
        const Edge a = edgesA.front();
        const Edge b = edgesB.front();
        const double d = b.time - a.time;

        if (d > MAX_DELAY_S) {
            edgesA.pop_front(); // A edge whose B edge was missed
        } else if (d < -MAX_LEAD_S) {
            edgesB.pop_front(); // B edge without an A edge
        } else if (a.dir != b.dir) {
            // Out of step (a missed edge): drop the older one.
            if (a.time < b.time) {
                edgesA.pop_front();
            } else {
                edgesB.pop_front();
            }
        } else {
            delta = d;
            found = true;
            edgesA.pop_front();
            edgesB.pop_front();
        }
    }
    return found;
}

inline void Module::calculate() {
    const int n = blockSizeInSamples;
    const double endTime = callInfo.endBlockTime;

    if (!started) {
        // First block, only take the initial levels.
        detA.init(signal_A.getScalar(n - 1), endTime);
        detB.init(signal_B.getScalar(n - 1), endTime);
        prevEndTime = endTime;
        started = true;
        return;
    }

    // Sample times: sample n - 1 is at endTime. A constant offset (if endBlockTime is one sample after the last sample)
    // cancels out in tB - tA.
    const double dt = (endTime - prevEndTime) / n;
    prevEndTime = endTime;

    Edge edge;
    for (int i = 0; i < n; i++) {
        const double t = endTime - (n - 1 - i) * dt;

        if (detA.process(signal_A.getScalar(i), t, edge)) {
            addEdge(edgesA, edge);
        }

        if (detB.process(signal_B.getScalar(i), t, edge)) {
            addEdge(edgesB, edge);
        }
    }

    // A edges that can no longer get a B edge (B stopped or missed): drop them.
    while (!edgesA.empty() && endTime - edgesA.front().time > MAX_DELAY_S) {
        edgesA.pop_front();
    }
    
    while (!edgesB.empty() && endTime - edgesB.front().time > MAX_LEAD_S + 1.0) {
        edgesB.pop_front();
    }

    double delta;
    if (pairEdges(delta)) {
        delta_t.addScalar(delta * 1000.0, endTime); // s -> ms
    }
}
