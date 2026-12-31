from pyspark.sql import SparkSession, functions as F
spark = SparkSession.builder.appName('journey').getOrCreate()
events = spark.read.option('header', True).csv('data/events.csv')
result = events.filter(F.col('sid').startswith('S')).groupBy(
    'action').agg(F.countDistinct('sid').alias('visits'))
result.explain()
result.orderBy(F.desc('visits')).show()
spark.stop()
