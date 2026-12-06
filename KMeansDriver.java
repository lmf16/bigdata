package com.kmeans;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.FSDataInputStream;
import org.apache.hadoop.fs.FileSystem;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;
import java.io.BufferedReader;
import java.io.InputStreamReader;

public class KMeansDriver {
    public static void main(String[] args) throws Exception {
        // HDFS 路径直接写死，避免终端传参问题
        String inputPath = "/user/hadoop/kmeans/input/data.csv";
        String outputPath = "/user/hadoop/kmeans/output";
        String initCenterPath = "/user/hadoop/kmeans/centers/init_centers.txt";
        int maxIter = 20;

        Configuration conf = new Configuration();
        FileSystem fs = FileSystem.get(conf);

        // 读取初始质心
        StringBuilder centersBuilder = new StringBuilder();
        try (FSDataInputStream in = fs.open(new Path(initCenterPath));
             BufferedReader br = new BufferedReader(new InputStreamReader(in))) {
            String line;
            while ((line = br.readLine()) != null) {
                if (line.trim().isEmpty()) continue;
                if (centersBuilder.length() > 0) centersBuilder.append(";");
                centersBuilder.append(line.trim());
            }
        }
        String currentCenters = centersBuilder.toString();

        for (int i = 0; i < maxIter; i++) {
            conf.set("kmeans.centers", currentCenters);
            Job job = Job.getInstance(conf, "KMeans Iteration " + i);
            job.setJarByClass(KMeansDriver.class);
            job.setMapperClass(KMeansMapper.class);
            job.setReducerClass(KMeansReducer.class);
            job.setOutputKeyClass(Text.class);
            job.setOutputValueClass(Text.class);

            FileInputFormat.addInputPath(job, new Path(inputPath));
            Path outDir = new Path(outputPath + "/iter_" + i);
            FileOutputFormat.setOutputPath(job, outDir);
            if (fs.exists(outDir)) fs.delete(outDir, true);

            job.waitForCompletion(false);

            // 收集新一轮质心
            String[] res = new String[4];
            Path partFile = new Path(outDir, "part-r-00000");
            try (FSDataInputStream in = fs.open(partFile);
                 BufferedReader br = new BufferedReader(new InputStreamReader(in))) {
                String line;
                while ((line = br.readLine()) != null) {
                    String[] parts = line.split("\t");
                    int id = Integer.parseInt(parts[0]);
                    res[id] = parts[1];
                }
            }
            
            StringBuilder newCenters = new StringBuilder();
            for (int k = 0; k < 4; k++) {
                if (newCenters.length() > 0) newCenters.append(";");
                newCenters.append(res[k]);
            }
            currentCenters = newCenters.toString();
        }

        // 最终一轮：把每个点分配到簇，输出结果
        conf.set("kmeans.centers", currentCenters);
        Job finalJob = Job.getInstance(conf, "KMeans Final Assignment");
        finalJob.setJarByClass(KMeansDriver.class);
        finalJob.setMapperClass(FinalMapper.class);
        finalJob.setNumReduceTasks(0); // 只需要 Map 阶段直接输出
        finalJob.setOutputKeyClass(Text.class);
        finalJob.setOutputValueClass(Text.class);
        
        FileInputFormat.addInputPath(finalJob, new Path(inputPath));
        Path finalOutDir = new Path(outputPath + "/final_result");
        FileOutputFormat.setOutputPath(finalJob, finalOutDir);
        if (fs.exists(finalOutDir)) fs.delete(finalOutDir, true);
        
        finalJob.waitForCompletion(true);
        System.out.println("KMeans finished. Final results in " + finalOutDir);
    }
}