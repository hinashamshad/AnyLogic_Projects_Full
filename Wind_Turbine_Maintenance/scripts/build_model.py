"""Regenerate model/Wind_Turbine_Maintenance.alp from its template model.

The .alp was written by this script (not saved by the AnyLogic editor). The template is a public
AnyLogic 8.2/8.3 model whose element formats are reused; get it with
    git clone --depth 1 https://github.com/nitman118/AnyLogic-Models.git
and pass the clone's folder:  python build_model.py --refs <clone folder>
Template used: <clone>/Ch4BBS1_opt/Ch4BBS1_opt.alp
"""
import argparse, copy, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from alplib import *
from lxml import etree

_ap = argparse.ArgumentParser()
_ap.add_argument('--refs', required=True, help='folder of a clone of github.com/nitman118/AnyLogic-Models')
_ap.add_argument('--out', default=str(ROOT / 'model' / 'Wind_Turbine_Maintenance.alp'))
_args = _ap.parse_args()
SKELETON = str(Path(_args.refs) / 'Ch4BBS1_opt/Ch4BBS1_opt.alp')
OUT = _args.out
PKG = 'wind_turbine_maintenance'
ids = Ids(1765700000000)

t = load(SKELETON)
root = t.getroot()
root.set('AnyLogicVersion', '8.3.2.201807061754')
root.set('AlpVersion', '8.3.1')
model = root.find('Model')
set_text(model, 'Id', ids())
set_cdata(model, 'Name', 'Wind_Turbine_Maintenance')
set_cdata(model, 'JavaPackageName', PKG)
set_cdata(model, 'ModelTimeUnit', 'Hour')

# ---- option list TransportType {AUTO, AVIA}
ol = frag(f'''<OptionLists>
<OptionList>
<Id>{ids()}</Id>
<Name>{cd('TransportType')}</Name>
<Option>
<Id>{ids()}</Id>
<Name>{cd('AUTO')}</Name>
</Option>
<Option>
<Id>{ids()}</Id>
<Name>{cd('AVIA')}</Name>
</Option>
</OptionList>
</OptionLists>''')
model.find('ActiveObjectClasses').addprevious(ol)

aoc = model.find('ActiveObjectClasses')
for c in list(aoc):
    aoc.remove(c)
KM = ('10000', 'METER')   # 100 px = 10 000 m = 10 km


def finish(cls, variables=(), statechart=(), events=(), functions=(), analysis=(), embedded=(), shapes=(),
           controls=(), charts=(), main_link=True):
    def block(tag, items):
        if items:
            b = etree.SubElement(cls, tag)
            for i in items:
                b.append(i)
    block('Variables', variables)
    block('StatechartElements', statechart)
    block('Events', events)
    block('Functions', functions)
    block('AnalysisData', analysis)
    cls.append(agent_links(META[cls.findtext('Name')]['conn_id']))
    if main_link:
        cls.append(container_links(ids, PKG))
    block('EmbeddedObjects', embedded)
    block('Shapes', shapes)
    block('Controls', controls)
    block('Charts', charts)
    aoc.append(etree.Comment('   =========   Active Object Class   ========  '))
    aoc.append(cls)


# =========================================================== ServiceRequest
sr = agent_class(ids, 'ServiceRequest', PKG, scale=KM)
finish(sr, variables=[
    parameter(ids, 'type', 50, 50, 'TransportType'),
    parameter(ids, 'turbine', 50, 80, 'Turbine'),
    plain_var(ids, 'requestTime', 50, 110, 'double', '0'),
], main_link=False)

# ================================================================ Transport
tr = agent_class(ids, 'Transport', PKG, scale=KM, speed=('50', 'KPH'))
S = {n: ids() for n in ('AtCenter', 'MovingToTurbine', 'Servicing', 'MovingToMC')}
at_center_entry = '''// back at the maintenance centre: take the oldest waiting request of my type (FIFO)
if (type != null && request == null && mainAgent().center != null) {
    LinkedList<ServiceRequest> list = type == TransportType.AUTO
        ? mainAgent().center.autoRequests : mainAgent().center.aviaRequests;
    if (!list.isEmpty()) {
        ServiceRequest r = list.removeFirst();
        r.turbine.sendTransport(this, r);
    }
}'''
tr_sc = [
    sc_state(S['AtCenter'], 'AtCenter', 100, 100, 140, 40, entry=at_center_entry, fill='lightGray'),
    sc_state(S['MovingToTurbine'], 'MovingToTurbine', 100, 200, 140, 40, fill='wheat'),
    sc_state(S['Servicing'], 'Servicing', 100, 300, 140, 40, fill='silver'),
    sc_state(S['MovingToMC'], 'MovingToMC', 100, 400, 140, 40, fill='wheat'),
    sc_entry(ids, 'statechart', 170, 70, S['AtCenter']),
    sc_transition(ids, 'dispatched', 150, 140, [(0, 0), (0, 60)], S['AtCenter'], S['MovingToTurbine'], 'message',
                  message_type='ServiceRequest',
                  action='tripStart = time();\nmoveTo(msg.turbine.getX(), msg.turbine.getY());'),
    sc_transition(ids, 'arrivedAtTurbine', 150, 240, [(0, 0), (0, 60)], S['MovingToTurbine'], S['Servicing'], 'arrival'),
    sc_transition(ids, 'serviceDone', 150, 340, [(0, 0), (0, 60)], S['Servicing'], S['MovingToMC'], 'timeout',
                  timeout='type == TransportType.AVIA ? uniform(10, 20) : 10', timeout_unit='HOUR',
                  action=('ServiceRequest done = request;\nrequest = null;\nnJobs++;\n'
                          'done.turbine.serviceCompleted(done);   // turbine decides what this completion clears\n'
                          'moveTo(mainAgent().center.getX(), mainAgent().center.getY());')),
    sc_transition(ids, 'arrivedAtCenter', 250, 420, [(0, 0), (40, 0), (40, -300), (-10, -300)], S['MovingToMC'],
                  S['AtCenter'], 'arrival', action='busyHours += time() - tripStart;'),
]
finish(tr, variables=[
    plain_var(ids, 'type', 400, 50, 'TransportType'),
    plain_var(ids, 'request', 400, 80, 'ServiceRequest'),
    plain_var(ids, 'busyHours', 400, 110, 'double', '0'),
    plain_var(ids, 'tripStart', 400, 140, 'double', '0'),
    plain_var(ids, 'nJobs', 400, 170, 'int', '0'),
], statechart=tr_sc, functions=[
    function(ids, 'mainAgent', 400, 220, 'return (Main) getOwner();', returns='Main'),
    function(ids, 'isAvailable', 400, 250, 'return inState(AtCenter) && request == null;', returns='boolean'),
    function(ids, 'busyTime', 400, 280,
             'return busyHours + (inState(AtCenter) ? 0 : time() - tripStart);', returns='double'),
], main_link=False)

# ===================================================== Truck / Helicopter
tk = agent_class(ids, 'Truck', PKG, extends='Transport', scale=KM, speed=('50', 'KPH'),
                 startup='type = TransportType.AUTO;')
finish(tk, shapes=[rectangle(ids, 'truckShape', -6, -4, 12, 8, fill='dodgerBlue', line='navy')])
hc = agent_class(ids, 'Helicopter', PKG, extends='Transport', scale=KM, speed=('200', 'KPH'),
                 startup='type = TransportType.AVIA;')
finish(hc, shapes=[oval(ids, 'heliBody', 0, 0, 6, 4, fill='darkOrange', line='black'),
                   line(ids, 'rotor', -9, -5, 18, 0, col='black', width=2)])

# =================================================================== MC
mc = agent_class(ids, 'MC', PKG, scale=KM)
find_transport = '''if (request.type == TransportType.AUTO) {
    for (Truck t : main.trucks)
        if (t.isAvailable()) return t;          // idle truck at the centre
} else {
    for (Helicopter h : main.helicopters)
        if (h.isAvailable()) return h;          // idle helicopter at the centre
}
return null;                                     // nothing free: caller queues the request'''
finish(mc, variables=[
    collection_var(ids, 'autoRequests', 50, 50, 'LinkedList', 'ServiceRequest'),
    collection_var(ids, 'aviaRequests', 50, 80, 'LinkedList', 'ServiceRequest'),
], functions=[
    function(ids, 'findTransport', 50, 120, find_transport, args=[('request', 'ServiceRequest')], returns='Transport'),
], shapes=[rectangle(ids, 'base', -14, -10, 28, 20, fill='lightGray', line='black', line_width=2),
           text(ids, 'baseLabel', -10, -6, 'MC', size=10, style=1)])

# ================================================================ Turbine
tb = agent_class(ids, 'Turbine', PKG, scale=KM)
T = {n: ids() for n in ('Operating', 'ScheduledService', 'Failure', 'afterRepair')}
send_request = '''ServiceRequest r = new ServiceRequest();
r.type = type;
r.turbine = this;
r.requestTime = time();
if (type == TransportType.AUTO) activeAutoRequest = r; else activeAviaRequest = r;
Transport t = main.center.findTransport(r);
if (t != null)
    sendTransport(t, r);                         // free vehicle: dispatch now
else if (type == TransportType.AUTO)
    main.center.autoRequests.addLast(r);         // otherwise wait in the FIFO queue of its type
else
    main.center.aviaRequests.addLast(r);'''
send_transport = '''t.request = request;                     // reserve the vehicle immediately
t.statechart.fireEvent(request);         // vehicle leaves on this message'''
service_completed = '''// Only the request that is currently open for this turbine may change its state.
if (r == activeAviaRequest) {
    activeAviaRequest = null;
    statechart.fireEvent("repaired");    // emergency repair finished
} else if (r == activeAutoRequest) {
    activeAutoRequest = null;
    statechart.fireEvent("serviced");    // scheduled maintenance finished (ignored while in Failure)
}'''
tb_sc = [
    sc_state(T['Operating'], 'Operating', 100, 100, 160, 40, fill='lime',
             entry='operating = true;\nwaitingForService = false;'),
    sc_state(T['ScheduledService'], 'ScheduledService', 400, 100, 160, 40, fill='gold',
             entry='operating = true;\nwaitingForService = true;'),
    sc_state(T['Failure'], 'Failure', 250, 300, 160, 40, fill='red',
             entry='operating = false;\nwaitingForService = true;\nfailTime = time();\nnFailures++;\nsendRequest(TransportType.AVIA);'),
    sc_branch(T['afterRepair'], 'afterRepair', 330, 420),
    sc_entry(ids, 'statechart', 180, 70, T['Operating']),
    sc_transition(ids, 'scheduled', 260, 110, [(0, 0), (140, 0)], T['Operating'], T['ScheduledService'], 'message',
                  message_type='String', filter_type='equalsTo', equals='"scheduled"',
                  action='nScheduled++;\nsendRequest(TransportType.AUTO);'),
    sc_transition(ids, 'serviced', 400, 130, [(0, 0), (-140, 0)], T['ScheduledService'], T['Operating'], 'message',
                  message_type='String', filter_type='equalsTo', equals='"serviced"'),
    sc_transition(ids, 'failure', 160, 140, [(0, 0), (0, 180), (90, 180)], T['Operating'], T['Failure'], 'rate',
                  rate='1 / MTTF', rate_unit='PER_HOUR'),
    sc_transition(ids, 'failureWhileWaiting', 480, 140, [(0, 0), (0, 180), (-70, 180)], T['ScheduledService'],
                  T['Failure'], 'rate', rate='1 / week()', rate_unit='PER_HOUR'),
    sc_transition(ids, 'repaired', 330, 340, [(0, 0), (0, 80)], T['Failure'], T['afterRepair'], 'message',
                  message_type='String', filter_type='equalsTo', equals='"repaired"',
                  action='double dt = time() - failTime;\nfailHours += dt;\nmain.repairTimeData.add(dt);'),
    sc_transition(ids, 'backToWaiting', 330, 420, [(0, 0), (200, 0), (200, -280)], T['afterRepair'],
                  T['ScheduledService'], 'timeout', condition='activeAutoRequest != null', default=False),
    sc_transition(ids, 'backToOperating', 330, 420, [(0, 0), (-200, 0), (-200, -280)], T['afterRepair'],
                  T['Operating'], 'timeout', condition='true', default=True),
]
finish(tb, variables=[
    parameter(ids, 'MTTF', 650, 50, 'double', '250'),
    parameter(ids, 'serviceTimeout', 650, 80, 'double', '2*week()'),
    plain_var(ids, 'operating', 650, 120, 'boolean', 'true'),
    plain_var(ids, 'waitingForService', 650, 150, 'boolean', 'false'),
    plain_var(ids, 'failTime', 650, 180, 'double', '0'),
    plain_var(ids, 'failHours', 650, 210, 'double', '0'),
    plain_var(ids, 'activeAutoRequest', 650, 240, 'ServiceRequest'),
    plain_var(ids, 'activeAviaRequest', 650, 270, 'ServiceRequest'),
    plain_var(ids, 'nFailures', 650, 300, 'int', '0'),
    plain_var(ids, 'nScheduled', 650, 330, 'int', '0'),
    plain_var(ids, 'nSkippedSchedules', 650, 360, 'int', '0'),
], statechart=tb_sc, events=[
    event_cyclic(ids, 'scheduledRepair', 650, 400, '1 + getIndex() * day()', 'serviceTimeout',
                 '// one scheduled request at a time; skip this cycle if the previous one is still open\n'
                 'if (activeAutoRequest == null) statechart.fireEvent("scheduled");\nelse nSkippedSchedules++;'),
], functions=[
    function(ids, 'sendRequest', 650, 440, send_request, args=[('type', 'TransportType')]),
    function(ids, 'sendTransport', 650, 470, send_transport, args=[('t', 'Transport'), ('request', 'ServiceRequest')]),
    function(ids, 'serviceCompleted', 650, 500, service_completed, args=[('r', 'ServiceRequest')]),
    function(ids, 'downTime', 650, 530, 'return failHours + (inState(Failure) ? time() - failTime : 0);', returns='double'),
], shapes=[
    oval(ids, 'stateCircle', 0, 0, 10, 10, fill='green', line=None,
         fill_code='operating ? (waitingForService ? yellow : green) : red'),
    line(ids, 'tower', 0, 0, 0, -18, col='black', width=2),
    line(ids, 'blade1', 0, -18, 7, -5, col='black', width=1),
    line(ids, 'blade2', 0, -18, -7, -5, col='black', width=1),
    line(ids, 'blade3', 0, -18, 0, 8, col='black', width=1),
])

# =================================================================== Main
mn = agent_class(ids, 'Main', PKG, startup='setTransportBase();', width=1000, height=600, layout='RANDOM',
                 scale=KM)
P = {n: ids() for n in ('center', 'turbines', 'trucks', 'helicopters')}
set_base = '''center.setXY(500, 300);                 // maintenance centre in the middle of the 100 x 60 km area
for (Helicopter h : helicopters) {
    h.type = TransportType.AVIA;
    h.setXY(center.getX(), center.getY());
}
for (Truck t : trucks) {
    t.type = TransportType.AUTO;
    t.setXY(center.getX(), center.getY());
}'''
heli_util = '''double s = 0;
for (Helicopter h : helicopters) s += h.busyTime();
return helicopters.size() == 0 || time() <= 0 ? 0 : s / (helicopters.size() * time());'''
truck_util = '''double s = 0;
for (Truck t : trucks) s += t.busyTime();
return trucks.size() == 0 || time() <= 0 ? 0 : s / (trucks.size() * time());'''
fail_frac = '''double s = 0;
for (Turbine t : turbines) s += t.downTime();
return time() <= 0 ? 0 : s / (turbines.size() * time());'''
stats_code = ('"Mean time from failure to repair: " + (repairTimeData.count() > 0 ? String.format("%.1f", repairTimeData.mean()) : "-") + " h"\n'
              '+ "   (repairs: " + repairTimeData.count() + ")"\n'
              '+ "\\nActive helicopters: " + helicopters.NActive() + " of " + helicopters.size()\n'
              '+ "   active trucks: " + trucks.NActive() + " of " + trucks.size()\n'
              '+ "\\nQueued requests: AUTO " + center.autoRequests.size() + ", AVIA " + center.aviaRequests.size()\n'
              '+ "\\nTurbine downtime share: " + String.format("%.1f %%", 100 * failureFraction())\n'
              '+ "\\nHelicopter utilization: " + String.format("%.0f %%", 100 * helicopterUtilization())\n'
              '+ "   truck utilization: " + String.format("%.0f %%", 100 * truckUtilization())')
daily_fields = ['time()', 'turbines.NOperating()', 'turbines.NScheduled()', 'turbines.NFailure()',
                'helicopters.NActive()', 'trucks.NActive()', 'center.autoRequests.size()', 'center.aviaRequests.size()',
                'repairTimeData.count()', 'repairTimeData.count() > 0 ? repairTimeData.mean() : 0',
                'failureFraction()', 'helicopterUtilization()', 'truckUtilization()']
daily_header = ('time_h,operating,scheduled_service,failure,helicopters_active,trucks_active,queue_auto,queue_avia,'
                'repairs,mean_failure_to_repair_h,downtime_share,helicopter_utilization,truck_utilization')
finish(mn, variables=[
    parameter(ids, 'nHelicopters', -250, 50, 'int', '2'),
    parameter(ids, 'nTrucks', -250, 80, 'int', '5'),
    parameter(ids, 'exportCSV', -250, 110, 'boolean', 'true'),
    plain_var(ids, 'csvStarted', -250, 140, 'boolean', 'false'),
], events=[
    event_cyclic(ids, 'dailyExport', -250, 450, '24', '24', 'exportDaily();'),
], functions=[
    function(ids, 'exportDaily', -250, 250, csv_append_java('csvStarted', 'wind_simulation_daily.csv', daily_header, daily_fields)),
    function(ids, 'setTransportBase', -250, 130, set_base),
    function(ids, 'helicopterUtilization', -250, 160, heli_util, returns='double'),
    function(ids, 'truckUtilization', -250, 190, truck_util, returns='double'),
    function(ids, 'failureFraction', -250, 220, fail_frac, returns='double'),
], analysis=[
    statistics(ids, 'repairTimeData', -250, 270, auto=False, discrete=True),
], embedded=[
    embedded_agent('center', -250, 320, PKG, 'MC', META['MC']['gp_id'], P['center'], population=False, count='1'),
    embedded_agent('turbines', -250, 350, PKG, 'Turbine', META['Turbine']['gp_id'], P['turbines'], count='10',
                   stats=[('NOperating', 'item.inState(item.Operating)'),
                          ('NScheduled', 'item.inState(item.ScheduledService)'),
                          ('NFailure', 'item.inState(item.Failure)')]),
    embedded_agent('trucks', -250, 380, PKG, 'Truck', META['Truck']['gp_id'], P['trucks'], count='nTrucks', speed=('50', 'KPH'),
                   stats=[('NActive', '!item.inState(item.AtCenter)')]),
    embedded_agent('helicopters', -250, 410, PKG, 'Helicopter', META['Helicopter']['gp_id'], P['helicopters'], count='nHelicopters',
                   speed=('200', 'KPH'), stats=[('NActive', '!item.inState(item.AtCenter)')]),
], shapes=[
    rectangle(ids, 'area', 0, 0, 1000, 600, fill=None, line='forestGreen', line_width=2),
    text(ids, 'areaLabel', 5, 605, '100 km x 60 km  (100 px = 10 km)', size=11),
    eo_presentation(P['turbines'], 'turbines_presentation'),
    eo_presentation(P['center'], 'center_presentation'),
    eo_presentation(P['trucks'], 'trucks_presentation'),
    eo_presentation(P['helicopters'], 'helicopters_presentation'),
    text(ids, 'legend', 1030, 10, 'green = operating   yellow = waiting for / in scheduled service   red = failed', size=11),
    text(ids, 'statsText', 1030, 40, 'stats', code=stats_code, size=12),
], charts=[
    time_stack(ids, 'turbineStates', 1030, 190, 480, 230,
               [('Operating', 'turbines.NOperating()', 'lime'), ('Scheduled service', 'turbines.NScheduled()', 'gold'),
                ('Failure', 'turbines.NFailure()', 'red')], unit='HOUR', window='8760', recur='6', keep=1500,
               scale_to='10', scale_type='FIXED'),
    time_plot(ids, 'activeHelicopters', 1030, 430, 480, 200, [('Helicopters away from base', 'helicopters.NActive()', 'darkOrange')],
              unit='HOUR', window='8760', recur='6', keep=1500),
], main_link=False)
# Main first (as AnyLogic writes it), then the rest
mc_main = aoc[-1]
aoc.remove(mc_main)
aoc.insert(0, mc_main)
aoc.insert(0, etree.Comment('   =========   Active Object Class   ========  '))

# ============================================================ experiments
main_id = META['Main']['cid']
pid = {v.findtext('Name'): v.findtext('Id') for v in mn.find('Variables') if v.get('Class') == 'Parameter'}
model.replace(model.find('RunConfiguration'), run_configuration(ids, main_id, '8760.0'))
exps = model.find('Experiments')
for e in list(exps):
    exps.remove(e)
exps.append(etree.Comment('   =========   Simulation Experiment   ========  '))
exps.append(simulation_experiment(ids, main_id, 'Wind_Turbine_Maintenance', ['nHelicopters', 'nTrucks', 'exportCSV'],
                                  stop_time='8760.0', real_time_scale='100.0'))

after_run = '''int h = root.nHelicopters;
double m = root.repairTimeData.count() > 0 ? root.repairTimeData.mean() : 0;
resultDS.add(h, m);
sumRepair[h] += m;
sumDown[h] += root.failureFraction();
sumHeli[h] += root.helicopterUtilization();
sumTruck[h] += root.truckUtilization();
nRuns[h]++;
traceln("helicopters=" + h + " replication " + nRuns[h] + ": mean failure-to-repair = " + String.format("%.2f", m)
    + " h, repairs = " + root.repairTimeData.count() + ", downtime share = " + String.format("%.3f", root.failureFraction()));
int nf = 0, ns = 0, skipped = 0;
for (Turbine tb : root.turbines) { nf += tb.nFailures; ns += tb.nScheduled; skipped += tb.nSkippedSchedules; }
''' + csv_append_java('runsStarted', 'wind_helicopter_comparison_runs.csv',
                      'helicopters,trucks,replication,repairs,mean_failure_to_repair_h,downtime_share,helicopter_utilization,truck_utilization,failures,scheduled_services,skipped_schedules',
                      ['h', 'root.nTrucks', 'nRuns[h]', 'root.repairTimeData.count()', 'm', 'root.failureFraction()',
                       'root.helicopterUtilization()', 'root.truckUtilization()', 'nf', 'ns', 'skipped'], guard=None)
res_code = '''nRuns[1] + nRuns[2] + nRuns[3] == 0 ? "Press Run (3 settings x 10 replications x 8760 h)" :
  "Helicopters | runs | mean failure-to-repair (h) | downtime share | heli util. | truck util."
+ "\\n1 | " + nRuns[1] + " | " + String.format("%.1f", sumRepair[1] / max(1, nRuns[1])) + " | " + String.format("%.1f %%", 100 * sumDown[1] / max(1, nRuns[1])) + " | " + String.format("%.0f %%", 100 * sumHeli[1] / max(1, nRuns[1])) + " | " + String.format("%.0f %%", 100 * sumTruck[1] / max(1, nRuns[1]))
+ "\\n2 | " + nRuns[2] + " | " + String.format("%.1f", sumRepair[2] / max(1, nRuns[2])) + " | " + String.format("%.1f %%", 100 * sumDown[2] / max(1, nRuns[2])) + " | " + String.format("%.0f %%", 100 * sumHeli[2] / max(1, nRuns[2])) + " | " + String.format("%.0f %%", 100 * sumTruck[2] / max(1, nRuns[2]))
+ "\\n3 | " + nRuns[3] + " | " + String.format("%.1f", sumRepair[3] / max(1, nRuns[3])) + " | " + String.format("%.1f %%", 100 * sumDown[3] / max(1, nRuns[3])) + " | " + String.format("%.0f %%", 100 * sumHeli[3] / max(1, nRuns[3])) + " | " + String.format("%.0f %%", 100 * sumTruck[3] / max(1, nRuns[3]))
+ "\\nGuide reference (20 runs, Python): 1 heli ~21.8 h, 2 heli ~15.3 h, 3 heli ~14.8 h"'''
pv = param_variation(
    ids, main_id, 'HelicopterComparison', 'Wind_Turbine_Maintenance : HelicopterComparison',
    [(pid['nHelicopters'], ('RANGE', '1', '3', '1')), (pid['nTrucks'], ('FIXED',)), (pid['exportCSV'], ('FIXED', 'false'))],
    stop_time='8760.0', after_run=after_run, replications=10, number_of_runs=3, parallel=False,
    variables=[plain_var(ids, 'sumRepair', -200, 50, 'double[]', 'new double[4]'),
               plain_var(ids, 'sumDown', -200, 80, 'double[]', 'new double[4]'),
               plain_var(ids, 'sumHeli', -200, 110, 'double[]', 'new double[4]'),
               plain_var(ids, 'sumTruck', -200, 140, 'double[]', 'new double[4]'),
               plain_var(ids, 'nRuns', -200, 170, 'int[]', 'new int[4]'),
               plain_var(ids, 'runsStarted', -200, 200, 'boolean', 'false')],
    analysis=[dataset(ids, 'resultDS', -200, 220, auto=False, unit='HOUR', keep=100, freeze_x=False)],
    shapes=[text(ids, 'pvTitle', 40, 30, 'Helicopter fleet size 1 / 2 / 3, 10 replications each, 8760 h', size=18, col='steelBlue'),
            text(ids, 'results', 40, 130, 'results', code=res_code, size=12)],
    charts=[plot_datasets(ids, 'resultPlot', 40, 260, 520, 300,
                          [('Mean failure-to-repair time (h) per replication', 'resultDS', 'darkOrange')],
                          unit='HOUR', point='CIRCLE', line_width='0.0', draw_line=False)])
exps.append(etree.Comment('   =========  Parameter Variation Experiment   ========  '))
exps.append(pv)

save(t, OUT)
print('wrote', OUT)
