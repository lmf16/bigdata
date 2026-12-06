package com.kmeans;

import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Reducer;
import java.io.IOException;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

public class KMeansReducer extends Reducer<Text, Text, Text, Text> {
    private String[] oldCenters;

    @Override
    protected void setup(Context context) {
        oldCenters = context.getConfiguration().get("kmeans.centers").split(";");
    }

    @Override
    protected void reduce(Text key, Iterable<Text> values, Context context) throws IOException, InterruptedException {
        int clusterId = Integer.parseInt(key.toString());
        List<String> points = new ArrayList<>();
        for (Text val : values) {
            points.add(val.toString());
        }
        
        // 排序：确保累加顺序与单机完全一致，消除浮点误差
        Collections.sort(points);

        double sumX = 0.0, sumY = 0.0;
        int count = 0;
        for (String p : points) {
            String[] parts = p.split(",");
            sumX += Double.parseDouble(parts[0]);
            sumY += Double.parseDouble(parts[1]);
            count++;
        }

        // 处理空簇，沿用旧质心
        if (count == 0) {
            context.write(new Text(String.valueOf(clusterId)), new Text(oldCenters[clusterId]));
        } else {
            context.write(new Text(String.valueOf(clusterId)), new Text(sumX / count + "," + sumY / count));
        }
    }
}