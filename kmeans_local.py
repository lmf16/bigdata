import math

K = 4
MAX_ITER = 20


def load_data(path):
    return [tuple(map(float, l.strip().split(','))) for l in open(path) if l.strip()]


def load_centers(path):
    return [tuple(map(float, l.strip().split(','))) for l in open(path) if l.strip()]


def dist(a, b):
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2)


def nearest(p, centers):
    best, best_d = 0, float('inf')
    for i, c in enumerate(centers):
        d = dist(p, c)
        if d < best_d:
            best_d, best = d, i
    return best


def kmeans(data, centers):
    labels = [0] * len(data)
    for _ in range(MAX_ITER):  # 固定迭代 20 轮
        labels = [nearest(p, centers) for p in data]
        sums = [[0.0, 0.0] for _ in range(K)]
        counts = [0] * K
        for p, lab in zip(data, labels):
            sums[lab][0] += p[0]
            sums[lab][1] += p[1]
            counts[lab] += 1
        new_centers = []
        for i in range(K):
            if counts[i] == 0:
                new_centers.append(centers[i])  # 空簇处理
            else:
                new_centers.append((sums[i][0] / counts[i], sums[i][1] / counts[i]))
        centers = new_centers
    return centers, labels


if __name__ == "__main__":
    data = load_data("data.csv")
    centers = load_centers("init_centers.txt")
    final_centers, labels = kmeans(data, centers)

    # 保存结果以便比对
    with open("local_result.txt", "w") as f:
        for (x, y), lab in zip(data, labels):
            f.write(f"{x:.6f},{y:.6f},{lab}\n")

    with open("local_centers.txt", "w") as f:
        for x, y in final_centers:
            f.write(f"{x:.6f},{y:.6f}\n")

    print("本地 K-Means 运行完毕，结果已保存至 local_result.txt")