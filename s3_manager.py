"""
Модуль для работы с AWS S3.
Предоставляет функционал для скачивания файлов из S3 бакетов.
"""
import os
import logging
from pathlib import Path
from typing import Optional
import boto3
from botocore.exceptions import ClientError, NoCredentialsError

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class S3Manager:
    """
    Класс для управления операциями с AWS S3.
    """
    
    def __init__(
        self,
        aws_access_key_id: Optional[str] = None,
        aws_secret_access_key: Optional[str] = None,
        endpoint_url: Optional[str] = None
    ):
        """
        Инициализация S3 клиента.
        
        Args:
            aws_access_key_id: AWS Access Key ID (если None, берется из переменных окружения)
            aws_secret_access_key: AWS Secret Access Key (если None, берется из переменных окружения)
            region_name: AWS регион (по умолчанию us-east-1)
        """
        self.endpoint_url = endpoint_url
        self.aws_access_key_id = aws_access_key_id
        self.aws_secret_access_key = aws_secret_access_key

        try:
            self.s3_client = self._get_client()
            logger.info("S3 клиент успешно инициализирован")
        except NoCredentialsError:
            logger.error("Не найдены AWS credentials")
            raise
        except Exception as e:
            logger.error(f"Ошибка при инициализации S3 клиента: {e}")
            raise

    def _get_client(self) -> boto3.client:
        """Get s3 client"""
        s3 = boto3.client(
            "s3",
            endpoint_url=self.endpoint_url,
            aws_access_key_id=self.aws_access_key_id,
            aws_secret_access_key=self.aws_secret_access_key
        )
        return s3

    def download_file(
        self,
        bucket_name: str,
        s3_file_path: str,
        local_file_path: str
    ) -> bool:
        """
        Скачивание файла из S3 бакета.
        
        Args:
            bucket_name: Имя S3 бакета
            s3_file_path: Путь к файлу в S3 (например, 'metrics/summary_ndcg_precision.csv')
            local_file_path: Локальный путь для сохранения файла
            
        Returns:
            bool: True если скачивание успешно, False в противном случае
        """
        try:
            local_path = Path(local_file_path)
            local_path.parent.mkdir(parents=True, exist_ok=True)
            
            logger.info(f"Начинаем скачивание файла из бакета '{bucket_name}'")
            logger.info(f"S3 путь: {s3_file_path}")
            logger.info(f"Локальный путь: {local_file_path}")

            self.s3_client.download_file(
                Bucket=bucket_name,
                Key=s3_file_path,
                Filename=local_file_path,
            )

            if os.path.exists(local_file_path):
                file_size = os.path.getsize(local_file_path)
                logger.info(f"Файл успешно скачан. Размер: {file_size} байт")
                return True
            else:
                logger.error("Файл не найден после скачивания")
                return False
                
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == '404':
                logger.error(f"Файл не найден в S3: {s3_file_path}")
            elif error_code == 'NoSuchBucket':
                logger.error(f"Бакет не найден: {bucket_name}")
            else:
                logger.error(f"Ошибка AWS S3: {e}")
            return False
        except NoCredentialsError:
            logger.error("AWS credentials не настроены")
            return False
        except Exception as e:
            logger.error(f"Неожиданная ошибка при скачивании файла: {e}")
            return False

    def list_objects(self, bucket_name: str, prefix: str = '') -> None:
        """
        Выводит список всех каталогов и файлов из директории в S3.

        Args:
            bucket_name: Имя S3 бакета
            prefix: Префикс (путь к директории), например 'folder1/folder2/'
        """
        try:
            logger.info(f"Получение списка объектов из бакета '{bucket_name}' с префиксом '{prefix}'")
            
            # Получаем список с разделителем для отображения структуры папок
            response = self.s3_client.list_objects_v2(
                Bucket=bucket_name, 
                Prefix=prefix, 
                Delimiter="/"
            )
            
            # Выводим каталоги (CommonPrefixes)
            if 'CommonPrefixes' in response:
                logger.info(f"\nКаталоги в '{prefix}':")
                for prefix_obj in response['CommonPrefixes']:
                    folder_name = prefix_obj['Prefix']
                    logger.info(f"   {folder_name}")
            
            # Выводим файлы (Contents)
            if 'Contents' in response:
                logger.info(f"\nФайлы в '{prefix}':")
                for obj in response['Contents']:
                    file_name = obj['Key']
                    file_size = obj['Size']
                    # Пропускаем сам префикс (пустую папку)
                    if file_name != prefix:
                        logger.info(f"   {file_name} ({file_size} байт)")
            
            if 'CommonPrefixes' not in response and 'Contents' not in response:
                logger.warning(f"Директория '{prefix}' пуста или не существует")
                logger.info(f"Директория '{prefix}' пуста или не существует")
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == 'NoSuchBucket':
                logger.error(f"Бакет не найден: {bucket_name}")
            else:
                logger.error(f"Ошибка при получении списка объектов: {e}")
            raise
        except Exception as e:
            logger.error(f"Неожиданная ошибка: {e}")
            raise
