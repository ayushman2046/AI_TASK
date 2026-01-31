import os
from dotenv import load_dotenv

load_dotenv()

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    DEBUG = False
    PORT = 8000
    api_key = os.getenv("OPENAI_API_KEY")

class DevelopmentConfig(Config):
    DEBUG = True
    ENV = True
    MONGO_DATABASE_HOST = os.getenv("MONGO_DATABASE_HOST")
    MONGO_DATABASE_PORT = int(os.getenv("MONGO_DATABASE_PORT", 27017))
    MONGO_DATABASE_NAME = os.getenv("MONGO_DATABASE_NAME")
    MONGO_DATABASE_USERNAME = os.getenv("MONGO_DATABASE_USERNAME")
    MONGO_DATABASE_PASSWORD = os.getenv("MONGO_DATABASE_PASSWORD")



class ProductionConfig(Config):
    DEBUG = False
    ENV = True
    MONGO_DATABASE_HOST = os.getenv("MONGO_DATABASE_HOST")
    MONGO_DATABASE_PORT = int(os.getenv("MONGO_DATABASE_PORT", 27017))
    MONGO_DATABASE_NAME = os.getenv("MONGO_DATABASE_NAME")
    MONGO_DATABASE_USERNAME = os.getenv("MONGO_DATABASE_USERNAME")
    MONGO_DATABASE_PASSWORD = os.getenv("MONGO_DATABASE_PASSWORD")


config_by_name = dict(dev=DevelopmentConfig, prod=ProductionConfig)


def get_config_by_name(config_name, default=None, env_param_name=None):
    config_env = os.getenv(env_param_name or "ENV") or "dev"
    config_value = default
    if config_env:
        config_value = getattr(config_by_name[config_env](), config_name, default)
    return config_value