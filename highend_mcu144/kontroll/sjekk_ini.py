"""Kjør med python sjekk_ini.py epicefi_MEGA144F7.ini epicefi.bin. Leser filer, flasher ingenting."""
import re,csv,sys,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent.parent
ini=Path(sys.argv[1]).read_bytes()
s=ini.decode('utf-8-sig')
sig=re.search(r'signature\s*=\s*"([^"]+)"',s)[1]
assert 'MEGA144F7' in sig
print(sig)
if len(sys.argv)>2:
 b=Path(sys.argv[2]).read_bytes()
 assert sig.encode() in b
 print('BIN signatur samsvarer. SHA256',hashlib.sha256(b).hexdigest())
print('INI SHA256',hashlib.sha256(ini).hexdigest())
def values(v):return re.findall('"([^"]*)"',v)
t={k:values(v) for k,v in re.findall(r'^#define (\w+)\s*=\s*(.*)',s,re.M)}
m={k:t[v[1:]] if v.startswith('$') and v[1:] in t else values(v) for k,v in re.findall(r'^(\w+) = bits, [^\n]+?\],\s*([^\n]+)',s,re.M)}
pins={r[2]:r[3].split()[0] for r in list(csv.reader(open(root/'pin-allocation-full.csv')))[1:] if r[3]}
out=[]
def test(net,key,pin=None,note=''):
 p=pin or pins[net]
 ok=p in m.get(key,[])
 out.append([net,key,p,'Valg finnes' if ok else 'Mangler',note])
for r in list(csv.reader(open(root/'pin-allocation.csv')))[1:]:
 n,mod,p,j,x=r
 if n.startswith(('INJ','IGN','LS','ETB')):
  assert pins[n]==p
  if n.startswith('ETB'):key='etbIo'+n[3]+'_'+dict(PWM='controlPin',DIR='directionPin1',DIS='disablePin')[n[5:]]
  elif n.startswith('LS'):key='gppwm1_pin'
  else:key=('injectionPins' if n.startswith('INJ') else 'ignitionPins')+n[3:]
  test(n,key,p,j+'.'+x+(' / Kun test av pinnevalg. Ikke samtidig tildeling.' if n.startswith('LS') else ''))
for n,key in [('FLEX','flexSensorPin'),('IN_VSS','vehicleSpeedSensorInputPin'),('SPI3_CS','max31855_cs1'),('MAP_INTERNAL','map_sensor_hwChannel'),('VIGN','vbattAdcChannel'),('IN_TPS1','tps1_1AdcChannel'),('IN_PPS1','throttlePedalPositionAdcChannel'),('IN_CLT','clt_adcChannel'),('IN_IAT','iat_adcChannel'),('IN_KNOCK1','knockChannel1Pin'),('IN_KNOCK2','knockChannel2Pin')]:
 test(n,key,note='Bare pinnevalg. Kontroller MUX lav.' if n in ['IN_TPS1','IN_PPS1','IN_CLT','IN_IAT'] else '')
for i in [1,2,3]:test('IN_BUTTON'+str(i),f'gppwm{i}_switchPin',note='Brytervalg, ingen PWM tildelt')
for a,k,p in [('CAN1 TX','canTxPin','PD1'),('CAN1 RX','canRxPin','PD0'),('CAN2 TX','can2TxPin','PB13'),('CAN2 RX','can2RxPin','PB12'),('EGT1','max31855spiDevice','SPI3')]:test(a,k,p)
for n in ['MISO','MOSI','SCK']:test('SPI3_'+n,'spi3'+n.lower()+'Pin')
for i,(net,conflict) in enumerate(zip(['SPI2_MISO_DIN4','SPI2_MOSI_DIN5','UART2_RX','UART2_TX'],['Hall 3','Flex','Hall kam','Ingen av disse']),1):
 test(net,'wheelSpeedSensorInputPin'+str(i),note='Alternativ. Sjekk EXTI mot '+conflict)
for x in ['HALL_CRANK','VR_CRANK','HALL_CAM','VR_CAM']:test(x,'triggerInputPins'+('1' if 'CRANK' in x else '2'),note='Velg én kilde per aksel')
for x in ['RES_IN_O2S','RES_IN_O2S2','ADC3_RES1','ADC3_RES2','ADC3_RES3']:test(x,'auxTempSensor1_adcChannel',note='Kontroll av ordinær ADC-liste')
for x,k in [('IN_AUX1','tps1_2AdcChannel'),('IN_AUX2','throttlePedalPositionSecondAdcChannel')]:test(x,k,note='Kun alternativ benktest. Kontroller inngangskrets og sensorområde.')
for i in [1,2]:test('WBO'+str(i),'canWbo'+str(i)+'_type','rusEFI WBO','Krever egen WBO-firmware og unik adresse')
with open(root/'Firmware_P14.csv','w',encoding='utf-8-sig')as f:
 w=csv.writer(f,delimiter=';');w.writerow(['Nett eller funksjon','INI-felt','Valg','Statisk kontroll','Merknad']);w.writerows(out)
print('Mangler',[(a,c) for a,b,c,d,e in out if d=='Mangler'])
print('GPPWM',[k for k in m if re.fullmatch('gppwm[0-9]+_pin',k)])
print('Ulike direkte utganger',len(set(r[2] for r in out[:43])))
print('Samme ADC',[(x,y,pins[x]) for x,y in [('IN_TPS1','IN_TPS2'),('IN_PPS1','IN_PPS2'),('IN_IAT','IN_AT1'),('IN_CLT','IN_AT2')] if pins[x]==pins[y]])
