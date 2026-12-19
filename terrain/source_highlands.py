"""Optional authoring step. Refresh the CC0/public domain source sample only."""
from pathlib import Path
import numpy as np

def pack(data):
    if data.shape != (2048,1536) or not np.all((data>1000)&(data<5000)):
        raise ValueError('Check DEM window and units.')
    np.rint(data*10).astype('<u2').tofile(Path(__file__).with_name('Sierra.u16'))

if __name__=='__main__':
    import rasterio
    from rasterio.windows import Window
    url='https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n37w119/USGS_13_n37w119.tif'
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR'):
        with rasterio.open('/vsicurl/'+url) as dem:
            if dem.shape!=(10812,10812): raise ValueError('Check new 3DEP grid.')
            pack(dem.read(1,window=Window(6884,3533,1536,2048)))
