"""Run with the original EpicEFI MEGA144F7 ZIP as argument. Static checks only."""
from pathlib import Path
import hashlib, re, sys, zipfile

settings = {
    'disablemax31855':'false', 'is_enabled_spi_3':'true',
    'max31855spiDevice':'SPI3', 'spi3sckPin':'PC10',
    'spi3misoPin':'PC11', 'spi3mosiPin':'PC12',
    'max31855_cs1':'PA15', 'max31855_cs2':'PD8'
}
def check(path):
    with zipfile.ZipFile(path) as z:
        def get(name):
            entry, = [n for n in z.namelist() if Path(n).name == name]
            return z.read(entry)
        ini = get('epicefi_MEGA144F7.ini')
        firmware = get('epicefi.bin')
    text = ini.decode('utf-8-sig')
    signature = re.search(r'signature\s*=\s*"([^"]+)"', text)[1]
    if 'MEGA144F7' not in signature or signature.encode() not in firmware:
        raise ValueError('Wrong target or INI/BIN signature mismatch')
    print(signature)
    print('INI SHA256',hashlib.sha256(ini).hexdigest())
    print('BIN SHA256',hashlib.sha256(firmware).hexdigest())
    enums = dict(re.findall(r'^#define (\w+)\s*=\s*(.*)',text,re.M))
    for key,value in settings.items():
        field = re.search('^'+key+r'\s*= bits, [^\n]+?\],\s*([^\n]+)',text,re.M)[1].strip()
        opts = enums[field[1:]] if field.startswith('$') else field
        if value not in re.findall(r'"([^"]+)"',opts):
            raise ValueError(key+' missing '+value)
        print(key,value)
    channels = []
    for name in ('egt1','egt2'):
        entry = re.search('^'+name+r' = scalar, S16, (\d+), "deg C".*',text,re.M)
        channels.append(entry[1])
        print(entry[0])
    if channels[0] == channels[1]:
        raise ValueError('Aliased EGT channels')
    print('Static checks passed. Runtime pin availability and readings require bench tests.')
if __name__ == '__main__':
    if len(sys.argv)<2:
        sys.exit('Usage: python egt_p19.py MEGA144F7.zip [...]')
    for path in sys.argv[1:]:
        check(path)
