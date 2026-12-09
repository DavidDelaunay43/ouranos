from .utils import data, config


def main():

    print("Ouranos starts...")

    connection_ = data.init_db(config.DB_PATH)
    print(connection_, type(connection_))
