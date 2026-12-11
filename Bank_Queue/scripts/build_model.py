"""Regenerate model/Bank_Queue.alp from its template model.

The .alp was written by this script (not saved by the AnyLogic editor). The template is a public
AnyLogic 8.2/8.3 model whose element formats are reused; get it with
    git clone --depth 1 https://github.com/nitman118/AnyLogic-Models.git
and pass the clone's folder:  python build_model.py --refs <clone folder>
Template used: <clone>/Bank1/Bank1.alp
"""
import argparse, copy, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from alplib import *
from lxml import etree

_ap = argparse.ArgumentParser()
_ap.add_argument('--refs', required=True, help='folder of a clone of github.com/nitman118/AnyLogic-Models')
_ap.add_argument('--out', default=str(ROOT / 'model' / 'Bank_Queue.alp'))
_args = _ap.parse_args()
SRC = str(Path(_args.refs) / 'Bank1/Bank1.alp')
OUT = _args.out
PKG = 'bank_queue'
PML = 'com.anylogic.libraries.processmodeling'
ids = Ids(1765500000000)

t = load(SRC)
model = t.getroot().find('Model')
set_cdata(model, 'Name', 'Bank_Queue')
set_cdata(model, 'JavaPackageName', PKG)
for pk in t.iter('PackageName'):
    if pk.text == 'bank1':
        pk.text = etree.CDATA(PKG)

classes = {c.findtext('Name'): c for c in model.find('ActiveObjectClasses') if isinstance(c.tag, str)}
main, customer, teller = classes['Main'], classes['Customer'], classes['Teller']
eos = main.find('EmbeddedObjects')
blocks = {e.findtext('Name'): e for e in eos}


def param(block, name, code, unit=None, unit_class='TimeUnits'):
    for p in block.find('Parameters'):
        if p.findtext('Name') == name:
            v = p.find('Value')
            if v is not None:
                p.remove(v)
            if unit is None:
                v = frag(f'<Value Class="CodeValue">\n<Code>{cd(code)}</Code>\n</Value>')
            else:
                v = frag(f'<Value Class="CodeUnitValue">\n<Code>{cd(code)}</Code>\n<Unit Class="{unit_class}">{cd(unit)}</Unit>\n</Value>')
            p.append(v)
            return
    raise KeyError(name)


def place(block, x, y):
    set_text(block, 'X', x)
    block.find('X').tail = ''
    set_text(block, 'Y', y)


def clone(proto, name, x, y):
    b = copy.deepcopy(proto)
    set_text(b, 'Id', ids())
    set_cdata(b, 'Name', name)
    place(b, x, y)
    for p in b.find('Parameters'):
        v = p.find('Value')
        if v is not None and p.findtext('Name') not in ('newEntity',):
            p.remove(v)
    eos.append(b)
    blocks[name] = b
    return b


# ---- rename ATM_delay -> ATM (guide name)
set_cdata(blocks['ATM_delay'], 'Name', 'ATM')
blocks['ATM'] = blocks.pop('ATM_delay')

# ---- parameters from 05-银行排队系统实验指导书.pdf
param(blocks['source'], 'rate', '0.75', 'PER_MINUTE', 'RateUnits')
param(blocks['source'], 'onExit', 'agent.enteredSystem = time();\nnArrived++;')
so = blocks['selectOutput']
param(so, 'conditionIsProbabilistic', 'true')
param(so, 'probability', '0.5')
param(so, 'onExitTrue', 'nToATM++;')
param(so, 'onExitFalse', 'nToTellersDirect++;')
param(blocks['queue'], 'capacity', 'atmQueueCapacity')
param(blocks['ATM'], 'delayTime', 'triangular(1, 2, 4)', 'MINUTE')
srv = blocks['service']
param(srv, 'queueCapacity', 'tellerQueueCapacity')
param(srv, 'delayTime', 'triangular(3, 5, 20)', 'MINUTE')
param(blocks['tellers'], 'capacity', 'nTellers')
param(blocks['sink'], 'onEnter', 'timeInSystemDistr.add(time() - agent.enteredSystem);\nnServedTellers++;')

# ---- new blocks (cloned from the same-version blocks in this model)
atm_check = clone(so, 'atmQueueCheck', 150, 60)
param(atm_check, 'conditionIsProbabilistic', 'false')
param(atm_check, 'condition', 'queue.size() < queue.capacity')
after_atm = clone(so, 'afterATM', 360, 60)
param(after_atm, 'conditionIsProbabilistic', 'true')
param(after_atm, 'probability', '0.7')
param(after_atm, 'onExitTrue', 'nLeaveAfterATM++;')
param(after_atm, 'onExitFalse', 'nATMToTellers++;')
teller_check = clone(so, 'tellerQueueCheck', 220, 160)
param(teller_check, 'conditionIsProbabilistic', 'false')
param(teller_check, 'condition', 'service.queueSize() < tellerQueueCapacity')
sink_atm = clone(blocks['sink'], 'sinkAfterATM', 430, 70)
param(sink_atm, 'onEnter', 'timeInSystemDistr.add(time() - agent.enteredSystem);\nnServedATMOnly++;')
balk_atm = clone(blocks['sink'], 'balkATM', 150, 0)
param(balk_atm, 'onEnter', 'nBalkATM++;')
balk_tel = clone(blocks['sink'], 'balkTellers', 220, 230)
param(balk_tel, 'onEnter', 'nBalkTellers++;')

for n, (x, y) in {'source': (40, 70), 'selectOutput': (90, 70), 'queue': (210, 60), 'ATM': (290, 60),
                  'service': (300, 160), 'sink': (390, 170), 'tellers': (420, 230)}.items():
    place(blocks[n], x, y)

# ---- connectors (rebuilt)
conns = main.find('Connectors')
for c in list(conns):
    conns.remove(c)
cls_of = {n: b.findtext('ActiveObjectClass/ClassName') for n, b in blocks.items()}
pos = {n: (int(b.findtext('X')), int(b.findtext('Y'))) for n, b in blocks.items()}


def connect(src, sport, dst, dport, k=[0]):
    k[0] += 1
    (x1, y1), (x2, y2) = pos[src], pos[dst]
    pts = [(x1 + 20, y1 + 10), (x2 - 10, y2 + 10)]
    conns.append(frag(f'''<Connector>
<Id>{ids()}</Id>
<Name>{cd('connector' + str(k[0]))}</Name>
<X>0</X><Y>0</Y>
<Label><X>10</X><Y>0</Y></Label>
<PublicFlag>false</PublicFlag>
<PresentationFlag>true</PresentationFlag>
<ShowLabel>false</ShowLabel>
<SourceEmbeddedObjectReference>
<PackageName>{cd(PKG)}</PackageName>
<ClassName>{cd('Main')}</ClassName>
<ItemName>{cd(src)}</ItemName>
</SourceEmbeddedObjectReference>
<SourceConnectableItemReference>
<PackageName>{cd(PML)}</PackageName>
<ClassName>{cd(cls_of[src])}</ClassName>
<ItemName>{cd(sport)}</ItemName>
</SourceConnectableItemReference>
<TargetEmbeddedObjectReference>
<PackageName>{cd(PKG)}</PackageName>
<ClassName>{cd('Main')}</ClassName>
<ItemName>{cd(dst)}</ItemName>
</TargetEmbeddedObjectReference>
<TargetConnectableItemReference>
<PackageName>{cd(PML)}</PackageName>
<ClassName>{cd(cls_of[dst])}</ClassName>
<ItemName>{cd(dport)}</ItemName>
</TargetConnectableItemReference>
<Points>
<Point><X>{pts[0][0]}</X><Y>{pts[0][1]}</Y></Point>
<Point><X>{pts[1][0]}</X><Y>{pts[1][1]}</Y></Point>
</Points>
</Connector>'''))


connect('source', 'out', 'selectOutput', 'in')
connect('selectOutput', 'outT', 'atmQueueCheck', 'in')
connect('selectOutput', 'outF', 'tellerQueueCheck', 'in')
connect('atmQueueCheck', 'outT', 'queue', 'in')
connect('atmQueueCheck', 'outF', 'balkATM', 'in')
connect('queue', 'out', 'ATM', 'in')
connect('ATM', 'out', 'afterATM', 'in')
connect('afterATM', 'outT', 'sinkAfterATM', 'in')
connect('afterATM', 'outF', 'tellerQueueCheck', 'in')
connect('tellerQueueCheck', 'outT', 'service', 'in')
connect('tellerQueueCheck', 'outF', 'balkTellers', 'in')
connect('service', 'out', 'sink', 'in')

# ---- Main parameters and counters
variables = child(main, 'Variables', before=['Connectors'])
vy = 470
for name, typ, dv in [('atmQueueCapacity', 'int', '15'), ('tellerQueueCapacity', 'int', '20'), ('nTellers', 'int', '4')]:
    variables.append(parameter(ids, name, -200, vy, typ, dv)); vy += 30
counters = ['nArrived', 'nToATM', 'nToTellersDirect', 'nLeaveAfterATM', 'nATMToTellers', 'nServedATMOnly',
            'nServedTellers', 'nBalkATM', 'nBalkTellers']
for c in counters:
    variables.append(plain_var(ids, c, -200, vy, 'int', '0')); vy += 25
variables.append(parameter(ids, 'exportCSV', -200, vy, 'boolean', 'true')); vy += 25
variables.append(plain_var(ids, 'csvStarted', -200, vy, 'boolean', 'false')); vy += 25
funcs = child(main, 'Functions', before=['AnalysisData', 'AgentLinks'])
funcs.append(function(ids, 'customersInBank', -200, vy + 10,
                      'return queue.size() + ATM.size() + service.size();', returns='int'))
bank_fields = ['time()', 'nArrived', 'nToATM', 'nToTellersDirect', 'nLeaveAfterATM', 'nATMToTellers', 'nServedATMOnly',
               'nServedTellers', 'nBalkATM', 'nBalkTellers', 'queue.size()', 'service.queueSize()',
               'queue.statsSize.mean()', 'tellers.utilization()', 'timeInSystemDistr.mean()', 'timeInSystemDistr.count()']
bank_header = ('time_min,arrived,to_atm,to_tellers_direct,left_after_atm,atm_to_tellers,served_atm_only,served_tellers,'
               'balk_atm,balk_tellers,atm_queue_now,teller_queue_now,atm_queue_mean,teller_utilization,'
               'time_in_system_mean_min,time_in_system_n')
funcs.append(function(ids, 'exportResults', -200, vy + 40,
                      csv_append_java('csvStarted', 'bank_simulation_hourly.csv', bank_header, bank_fields)))
events = child(main, 'Events', before=['Functions', 'AnalysisData', 'AgentLinks'])
events.append(event_cyclic(ids, 'hourlyExport', -200, vy + 70, '60', '60', 'exportResults();', unit='MINUTE',
                           rate_unit='PER_MINUTE'))

# ---- drop 3D objects (no external assets needed), recolour/annotate 2D animation
shapes = main.find('Shapes')
for s in list(shapes):
    if s.tag == 'Figure3D':
        shapes.remove(s)
ctrls = main.find('Controls')
for c in list(ctrls):
    if c.get('Type') == 'Window3D':
        ctrls.remove(c)
ctrls.append(button(ids, 'exportButton', 40, 600, 'Export results to CSV now', 'exportResults();', w=200))
shapes.append(oval(ids, 'atmLamp', 320, 380, 7, 7, fill='green', fill_code='ATM.size() > 0 ? red : green'))
shapes.append(text(ids, 'lblATM', 332, 372, 'ATM (red = busy)', size=11))
shapes.append(text(ids, 'lblQueue', 130, 400, 'ATM queue (max 15 waiting)', size=11))
shapes.append(text(ids, 'lblWait', 50, 255, 'Teller waiting area (max 20)', size=11))
shapes.append(text(ids, 'lblTellers', 140, 255, 'Tellers (4)', size=11))
shapes.append(text(ids, 'title', 40, -40, 'Bank: 1 ATM + 4 tellers (time unit: minute)', size=16, col='steelBlue'))
stats_code = ('"Arrived: " + nArrived + "   in bank now: " + customersInBank()\n'
              '+ "\\nRouted to ATM: " + nToATM + "   routed to tellers: " + nToTellersDirect\n'
              '+ "\\nAfter ATM: left " + nLeaveAfterATM + ", to tellers " + nATMToTellers\n'
              '+ "\\nServed: ATM only " + nServedATMOnly + ", tellers " + nServedTellers\n'
              '+ "\\nBalked (queue full): ATM " + nBalkATM + ", tellers " + nBalkTellers\n'
              '+ "\\nAvg ATM queue length: " + format(queue.statsSize.mean())\n'
              '+ "\\nTeller utilization: " + format(tellers.utilization())\n'
              '+ "\\nMean time in system (min): " + format(timeInSystemDistr.mean())')
shapes.append(text(ids, 'statsText', 40, 440, 'stats', code=stats_code, size=12))

# ---- charts: teller utilization, ATM queue length, time-in-system histogram
charts = main.find('Charts')
for ch in charts:
    if not isinstance(ch.tag, str):
        continue
    n = ch.findtext('Name')
    if n == 'chart':
        di = ch.find('DataItem')
        set_cdata(di, 'Expression', 'tellers.utilization()')
        set_cdata(di, 'Title', 'Teller utilization')
        place(ch, 540, 0)
    elif n == 'chart1':
        di = ch.find('DataItem')
        set_cdata(di, 'Expression', 'queue.statsSize.mean()')
        set_cdata(di, 'Title', 'Average ATM queue length')
        place(ch, 900, 0)
    elif n == 'waitingTimeDistribution':
        place(ch, 540, 320)
    elif n == 'chart2':
        place(ch, 820, 320)
        ch.find('HistogramDataExpression').find('Title').text = etree.CDATA('Customer time in system (min)')

# ---- simple 2D agent shapes instead of 3D people
for cls, shp in ((customer, oval(ids, 'person', 0, 0, 4, 4, fill='dodgerBlue', line='navy')),
                 (teller, rectangle(ids, 'tellerShape', -4, -4, 8, 8, fill='forestGreen', line='black'))):
    s = cls.find('Shapes')
    for x in list(s):
        s.remove(x)
    s.append(shp)

# ---- experiment: list the new Main parameters
sim = model.find('Experiments').find('SimulationExperiment')
ps = sim.find('Parameters')
if ps is None:
    ps = etree.SubElement(sim, 'Parameters')
for p in ('atmQueueCapacity', 'tellerQueueCapacity', 'nTellers', 'exportCSV'):
    ps.append(frag(f'<Parameter>\n<ParameterName>{cd(p)}</ParameterName>\n</Parameter>'))
for tt in sim.iter('Title'):
    tt.text = etree.CDATA('Bank_Queue : Simulation')
for tx in sim.iter('Text'):
    if tx.find('Id') is None and (tx.text or '').strip() == 'Bank1':
        tx.text = etree.CDATA('Bank_Queue')

save(t, OUT)
print('wrote', OUT)
