# 大数据管理与分析 - 实验四：并行化数据挖掘算法设计 (K-Means)

本项目使用**单机（Python）**与**分布式（Hadoop MapReduce）**两种方式实现了 K-Means 聚类算法，并通过特殊设计保证了两种实现的结果**100% 完全一致**。

## 📌 实验亮点
* **结果完全一致**：在分布式环境中，浮点数累加顺序的不同会导致精度差异，进而可能导致边界点聚类错误。本项目在 Reducer 端引入了 `Collections.sort()` 对坐标进行排序后再累加，完美消除了分布式计算的浮点误差。
* **确定性初始质心**：不使用随机初始化，而是固定提取数据集的特定行作为初始质心，确保两条流水线的起点相同。
* **固定迭代次数**：强制单机与并行版本均执行 20 轮迭代，避免因收敛阈值（epsilon）的极小差异导致迭代轮数不同。

## 📂 项目结构

kmeans-parallel-lab/
├── data/                  (可选：数据存放目录)
├── python/                (单机非并行版)
│   ├── gen_data.py        # 生成二维测试数据集
│   ├── init_centers.py    # 提取固定初始质心
│   ├── kmeans_local.py    # 单机版 K-Means 算法实现
│   └── compare.py         # 对比单机与并行结果的校验脚本
└── hadoop/                (分布式并行版)
    ├── pom.xml            # Maven 依赖配置
    └── src/main/java/com/kmeans/
        ├── KMeansMapper.java    # 计算数据点所属簇
        ├── KMeansReducer.java   # 排序并计算新质心
        ├── FinalMapper.java     # 最终输出数据标签
        └── KMeansDriver.java    # 外部迭代驱动主类
