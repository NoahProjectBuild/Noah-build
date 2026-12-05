import zipfile, os
d = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(d, 'noah-direct-control.eext')
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.write(os.path.join(d, 'extension', 'extension.json'), 'extension.json')
    z.write(os.path.join(d, 'extension', 'dist', 'index.js'), 'dist/index.js')
print(zipfile.ZipFile(out).namelist())
