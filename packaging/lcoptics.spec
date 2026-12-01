# PyInstaller spec: builds the Windows app in dist/LCOpticsStudio (run with SRC = project folder)
import glob
import os

from PyInstaller.utils.hooks import collect_submodules

S = os.environ['SRC']
E = os.environ.get('CONDA_PREFIX', r'C:\Anaconda\envs\Analisi-immagini_nuovo')
# MKL picks the right DLL for the processor at run time: ship all of them, not only this PC's
mkl = [(f, '.') for k in ('rt', 'core', 'intel_thread', 'def', 'mc3', 'avx2', 'avx512', 'avx10', 'vml_def',
                          'vml_cmpt', 'vml_mc3', 'vml_avx2', 'vml_avx512', 'vml_avx10')
       for f in glob.glob(E + rf'\Library\bin\mkl_{k}.3.dll')]
mkl += [(f, '.') for n in ('libiomp5md.dll', 'libomp.dll', 'tbb12.dll') for f in glob.glob(E + '\\Library\\bin\\' + n)]

a = Analysis([os.path.join(S, 'app.py')], pathex=[S], binaries=mkl,
             datas=[(os.path.join(S, 'lcoptics', 'icon.ico'), 'lcoptics'),
                    (os.path.join(S, 'lcoptics', 'icon.png'), 'lcoptics')],
             hiddenimports=['matplotlib.backends.backend_qtagg'] + collect_submodules('scipy.ndimage')
             + collect_submodules('numpy', filter=lambda n: not any(x in n.split('.') for x in
                                                                  ('tests', 'conftest', 'f2py', 'distutils', 'testing'))),
             excludes=['PyQt5', 'PyQt6', 'tkinter', 'IPython', 'jupyter', 'notebook', 'pandas', 'sklearn', 'skimage',
                       'cv2', 'torch', 'napari', 'numba', 'dask', 'pytest', 'qtpy', 'zmq', 'pyarrow', 'sphinx',
                       'zarr', 'tifffile', 'imagecodecs', 'sqlalchemy', 'tornado', 'aiohttp'])
a.binaries = [b for b in a.binaries if not any(k in b[0].lower() for k in
              ('mkl_scalapack', 'mkl_blacs', 'mkl_cdft', 'mkl_tbb_thread', 'mkl_sequential'))]
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='LCOpticsStudio', console=os.environ.get('LC_CONSOLE') == '1',
          icon=os.path.join(S, 'lcoptics', 'icon.ico'), version=os.path.join(SPECPATH, 'versione.txt'), upx=False)
COLLECT(exe, a.binaries, a.zipfiles, a.datas, name='LCOpticsStudio', upx=False)
