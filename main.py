"""
Точка входа приложения для скачивания файлов из AWS S3.
"""
from s3_manager import S3Manager
from decouple import config
from pprint import pprint


if __name__ == "__main__":
    s3_manager = S3Manager(
        aws_access_key_id=config("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=config("AWS_SECRET_ACCESS_KEY"),
        endpoint_url=config("AWS_ENDPOINT_URL")
    )

    s3_manager.list_objects(
        bucket_name="recsys-staging1-dag-results",
        prefix="metrics/"
    )

    s3_manager.download_file(
        bucket_name="recsys-staging1-dag-results",
        s3_file_path="metrics/summary_ndcg_precision.csv",
        local_file_path="D:\\summary_ndcg_precision.csv"
    )
