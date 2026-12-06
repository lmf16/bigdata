package com.kmeans;

import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Mapper;
import java.io.IOException;

public class KMeansMapper extends Mapper<LongWritable, Text, Text, Text> {
    private String[] centers;

    @Override
    protected void setup(Context context) {
        String centerStr = context.getConfiguration().get("kmeans.centers");
        centers = centerStr.split(";");
    }

    @Override
    protected void map(LongWritable key, Text value, Context context) throws IOException, InterruptedException {
        String line = value.toString().trim();
        if (line.isEmpty()) return;
        String[] parts = line.split(",");
        double x = Double.parseDouble(parts[0]);
        double y = Double.parseDouble(parts[1]);

        int bestCluster = 0;
        double bestDist = Double.MAX_VALUE;

        for (int i = 0; i < centers.length; i++) {
            String[] c = centers[i].split(",");
            double cx = Double.parseDouble(c[0]);
            double cy = Double.parseDouble(c[1]);
            double dist = Math.sqrt((x - cx) * (x - cx) + (y - cy) * (y - cy));
            if (dist < bestDist) {
                bestDist = dist;
                bestCluster = i;
            }
        }
        context.write(new Text(String.valueOf(bestCluster)), new Text(line));
    }
}