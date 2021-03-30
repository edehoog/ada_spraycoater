import logging
import os
import coloredlogs
import time
import sys

# LOG_LEVEL = "INFO"
logger = logging.getLogger(__name__)





def get_logger(dir_path="logs", log_level=logging.INFO):
    # dir_path = "logs"
    if not os.path.exists(dir_path):
        os.makedirs(dir_path, exist_ok=True)
    filename = os.path.join(dir_path, time.strftime("%Y%m%d_%H%M%S") +".txt")
    # path = os.path.join(dir_path, self._start_timestamp+".txt")



    output_file_handler = logging.FileHandler(filename)
    stdout_handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter('%(asctime)s::%(levelname)s::%(message)s', '%Y-%m-%d %H:%M:%S')
    output_file_handler.setFormatter(formatter)
    stdout_handler.setFormatter(formatter)
    logger.addHandler(output_file_handler)
    logger.addHandler(stdout_handler)
    coloredlogs.install(level=log_level)
    logging.basicConfig(filename=filename, level=logging.INFO)
    return logger