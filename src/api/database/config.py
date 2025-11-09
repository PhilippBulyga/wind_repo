from configparser import ConfigParser
from pathlib import Path

def load_config(filename="server/assets/configs/database.ini", section="postgresql"):
    parser = ConfigParser()
    config_path = Path(__file__).parent.parent.parent.parent / filename
    parser.read(config_path)
    
    config = {}
    if parser.has_section(section):
        params = parser.items(section)
        for param in params:
            config[param[0]] = param[1]
    else:
        raise Exception(f"Section {section} not found in the {filename} file")

    return config