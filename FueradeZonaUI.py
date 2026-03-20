import geopandas as gpd
import sys
from shapely.geometry import Point, Polygon
import pandas as pd
import fiona
import PyQt6
from PyQt6.QtCore import QMimeData, Qt
from PyQt6.QtGui import QDrag
from PyQt6.QtWidgets import QApplication, QLabel
fiona.drvsupport.supported_drivers['KML'] = 'rw'
output_file = 'ClientesConfirmacion.csv'


#--------------UI------------------------------------
class Droplabel(QLabel):
   
   def __init__(self):
       super().__init__("Arrastra tu archivo .KML aqui")
        #Permite aceptar los Drops
       self.setAcceptDrops(True)

       self.setAlignment(Qt.AlignmentFlag.AlignCenter)
   def dragEnterEvent(self, event):
        #sirve para detectar cuando se arrastra objetos al area y tira error en caso de que se arrastre algo sin URLS
        if event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()
   def dropEvent(self, event):
        #esta funcion se llama cuando se suelta el archivo

        files = [url.toLocalFile() for url in event.mimeData().urls()]

        print("Archivos Importados",files)

        #encuentra el primer el archivo .Kml de lo que dropee
        kml_file = next((f for f in files if f.lower().endswith(".kml")), None)
        #ahora encuentra el primer .csv que dropee
        csv_file=next((f for f in files if f.lower().endswith(".csv")),None)

        if kml_file and csv_file :
            self.setText("Archivos cargados ✅\nProcesando...")
            try:
               output = procesar_archivos(kml_file, csv_file)

               self.setText(f"Proceso terminado ✅\n{output}")

            except Exception as e:
               self.setText("Error ❌")
               print("Error:", e)
            
        else:
            self.setText("Por favor importa ambos archivos ❌")



#----------------------------------------------------
#------------------- funciones-----------------------
def acomoda_coordinates(coord_string):
    try:
        if pd.isna(coord_string):
            return None
        
        lat, lon = map(float, str(coord_string).split(','))
       
        return Point(lon, lat)
    except Exception as e:
        print(f"Error parsing coordinates '{coord_string}': {e}")
        return None

def la_tiene_adentro(geo):
    if geo is None or geo.is_empty:
        return False
    return combined_zone.covers(geo)
#------------------- main-----------------------

def procesar_archivos(kml_file,csv_file):

    print("Procesando archivos")

    #aca llamo al script
    my_map = gpd.read_file(kml_file, driver='KML')
    locations = pd.read_csv(csv_file,sep=';', encoding='utf-8-sig')

        
    locations['geometry'] = locations['Punto gps'].apply(acomoda_coordinates)

   

    gdf_clientes =gpd.GeoDataFrame(locations,geometry='geometry',crs ='EPSG:4326')

    if my_map.crs != gdf_clientes.crs:
        print("el sistema es distinto wachin")
        my_map = my_map.to_crs(gdf_clientes.crs)
    else:
        print("estas usandolo bien")
    #Esta funcion convierte los poligonos del mapa .kml en una zona para leerlo
    print("\nCombining all zone polygons...")
    from shapely.ops import unary_union
    combined_zone = unary_union(my_map.geometry)

    gdf_clientes['chequeo gps']=gdf_clientes.geometry.apply(la_tiene_adentro)
    print("\nImprimiendo la lista con los clientes")
    print(gdf_clientes)
    gdf_clientes = gdf_clientes.drop(columns='geometry')
    print(gdf_clientes)


    gdf_clientes.to_csv('ClientesGpsConfirmado')

# ------------------- APP -----------------------

app = QApplication(sys.argv)

window = Droplabel()
window.resize(400, 200)
window.show()

sys.exit(app.exec())