import geopandas as gpd

class GetCoordinatesWindTurbines:
    def __init__(self, filepath, height):
        self.filepath = filepath
        self.height = height
        
    def parseCoordinates(self):
        try:
            gdf = gpd.read_file(self.filepath)
            coordinates = []
            for geom in gdf.geometry:
                if geom is not None and geom.geom_type == 'Point':
                    if not (-90 <= geom.y <= 90) or not (-180 <= geom.x <= 180):
                        continue
                    coordinates.append((geom.y, geom.x, self.height))
            if not coordinates:
                raise ValueError("No valid points found in KML file")
            return coordinates
        except FileNotFoundError:
            raise
        except Exception as e:
            raise