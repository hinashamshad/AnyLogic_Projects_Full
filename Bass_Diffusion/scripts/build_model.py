"""Regenerate model/Bass_Diffusion.alp from its template model.

The .alp was written by this script (not saved by the AnyLogic editor). The template is a public
AnyLogic 8.2/8.3 model whose element formats are reused; get it with
    git clone --depth 1 https://github.com/nitman118/AnyLogic-Models.git
and pass the clone's folder:  python build_model.py --refs <clone folder>
Template used: <clone>/NewProductDiffusion/NewProductDiffusion.alp
"""
import argparse, copy, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from alplib import *
from lxml import etree

_ap = argparse.ArgumentParser()
_ap.add_argument('--refs', required=True, help='folder of a clone of github.com/nitman118/AnyLogic-Models')
_ap.add_argument('--out', default=str(ROOT / 'model' / 'Bass_Diffusion.alp'))
_args = _ap.parse_args()
SRC = str(Path(_args.refs) / 'NewProductDiffusion/NewProductDiffusion.alp')
OUT = _args.out
PKG = 'bass_diffusion'
ids = Ids(1765600000000)

t = load(SRC)
model = t.getroot().find('Model')
set_cdata(model, 'Name', 'Bass_Diffusion')
set_cdata(model, 'JavaPackageName', PKG)
set_cdata(model, 'ModelTimeUnit', 'Year')
for pk in t.iter('PackageName'):
    if pk.text == 'newproductdiffusion':
        pk.text = etree.CDATA(PKG)
for u in t.iter('Unit'):
    if u.get('Class') == 'TimeUnits' and u.text == 'SECOND':
        u.text = etree.CDATA('YEAR')

main = [c for c in model.find('ActiveObjectClasses') if isinstance(c.tag, str) and c.findtext('Name') == 'Main'][0]
main_id = main.findtext('Id')
V = {v.findtext('Name'): v for v in main.find('Variables')}

# ---- equations and defaults (Example2.1 巴斯扩散（SD）模型.pdf + task statement)
wom = V.pop('SalesFromWom')
set_cdata(wom, 'Name', 'SalesFromWOM')
V['SalesFromWOM'] = wom
set_cdata(V['SalesFromAd'].find('Properties'), 'Formula', 'AdEffectiveness * PotentialClients')
set_cdata(wom.find('Properties'), 'Formula', 'Clients * ContactRate * SalesFraction * PotentialClients / TotalPopulation')
set_cdata(V['Sales'].find('Properties'), 'Formula', 'SalesFromAd + SalesFromWOM')
set_cdata(V['PotentialClients'].find('Properties'), 'InitialValue', 'TotalPopulation')
set_cdata(V['Clients'].find('Properties'), 'InitialValue', '0')


def set_default(var, value, smin=None, smax=None):
    p = var.find('Properties')
    set_cdata(p.find('DefaultValue'), 'Code', value)
    ed = p.find('ParameterEditor')
    if smin is not None:
        set_cdata(ed, 'MinSliderValue', smin)
    if smax is not None:
        set_cdata(ed, 'MaxSliderValue', smax)


set_default(V['ContactRate'], '100', '0', '200')
set_default(V['SalesFraction'], '0.011', '0', '0.05')
set_default(V['AdEffectiveness'], '0.015', '0', '0.2')
tp = parameter(ids, 'TotalPopulation', 150, 90, 'double', '10000')
main.find('Variables').append(tp)
V['TotalPopulation'] = tp
ex = parameter(ids, 'exportCSV', 150, 120, 'boolean', 'true')
main.find('Variables').append(ex)
V['exportCSV'] = ex
main.find('Variables').append(plain_var(ids, 'csvStarted', 150, 150, 'boolean', 'false'))
traj_fields = ['time()', 'PotentialClients', 'Clients', 'Sales', 'SalesFromAd', 'SalesFromWOM', 'AdEffectiveness',
               'PotentialClients + Clients']
traj_header = 'time_year,potential_clients,clients,sales,sales_from_ad,sales_from_wom,ad_effectiveness,total'
fn = etree.SubElement(main, 'Functions')
fn.append(function(ids, 'exportTrajectoryRow', 150, 180,
                   csv_append_java('csvStarted', 'bass_simulation_trajectory.csv', traj_header, traj_fields)))
ev = etree.Element('Events')
fn.addprevious(ev)
ev.append(event_cyclic(ids, 'trajectoryExport', 150, 210, '0', '0.1', 'exportTrajectoryRow();', unit='YEAR',
                       rate_unit='PER_YEAR'))
vid = {n: v.findtext('Id') for n, v in V.items()}

# ---- dependency links (SD editor requires a link for every reference)
deps = main.find('Dependences')
proto_null = None
for l in deps:
    n = l.findtext('Name')
    if 'SalesFromWom' in n:
        set_cdata(l, 'Name', n.replace('SalesFromWom', 'SalesFromWOM'))
    if l.get('Polarity') == 'null' and proto_null is None:
        proto_null = l


def add_link(src, dst, dx, dy):
    l = copy.deepcopy(proto_null)
    l.set('SourceId', vid[src]); l.set('TargetId', vid[dst])
    set_text(l, 'Id', ids())
    set_cdata(l, 'Name', f'{src} - {dst}')
    sx, sy = V[src].findtext('X'), V[src].findtext('Y')
    set_text(l, 'X', sx); set_text(l, 'Y', sy)
    d = l.find('Direction'); set_text(d, 'X', dx); set_text(d, 'Y', dy)
    set_text(l, 'Height', '0')
    deps.append(l)


add_link('TotalPopulation', 'PotentialClients', 0, 70)
add_link('TotalPopulation', 'SalesFromWOM', 280, 170)

ad_ = main.find('AnalysisData')
for tag in ('Events', 'Functions'):
    el = main.find(tag); main.remove(el); ad_.addprevious(el)
# ---- datasets sampled every 0.1 year (used by the sweep)
for ds in main.find('AnalysisData'):
    set_text(ds, 'SamplesToKeep', '200')

# ---- presentation: plots, button, checks
shapes = etree.SubElement(main, 'Shapes')
shapes.append(text(ids, 'title', 150, 20, 'Bass diffusion (System Dynamics) - time unit: year', size=16, col='steelBlue'))
shapes.append(text(ids, 'checks', 150, 380, 'checks', size=12, code=(
    '"PotentialClients + Clients = " + format(PotentialClients + Clients)\n'
    '+ "   (TotalPopulation = " + format(TotalPopulation) + ")"\n'
    '+ "\\nConservation error = " + format(abs(PotentialClients + Clients - TotalPopulation))\n'
    '+ "\\nAdEffectiveness now = " + format(AdEffectiveness)')))
controls = etree.SubElement(main, 'Controls')
controls.append(button(ids, 'adOffButton', 150, 440, 'Switch advertising OFF', 'set_AdEffectiveness(0);',
                       w=180, enable='AdEffectiveness > 0'))
charts = etree.SubElement(main, 'Charts')
charts.append(time_plot(ids, 'stocksPlot', 680, 20, 460, 260,
                        [('PotentialClients', 'PotentialClients', 'dodgerBlue'), ('Clients', 'Clients', 'darkOrange')],
                        unit='YEAR', window='10', recur='0.1', keep=200))
charts.append(time_plot(ids, 'salesPlot', 680, 300, 460, 260,
                        [('Sales', 'Sales', 'black'), ('SalesFromAd', 'SalesFromAd', 'red'),
                         ('SalesFromWOM', 'SalesFromWOM', 'forestGreen')],
                        unit='YEAR', window='10', recur='0.1', keep=200))

# ---- experiments
exps = model.find('Experiments')
for e in list(exps):
    if isinstance(e.tag, str) and e.tag == 'ParamVariationExperiment':
        exps.remove(e)
sim = exps.find('SimulationExperiment')
ps = sim.find('Parameters')
for pn in ('TotalPopulation', 'exportCSV'):
    ps.append(frag(f'<Parameter>\n<ParameterName>{cd(pn)}</ParameterName>\n</Parameter>'))
mt = sim.find('ModelTimeProperties')
set_cdata(mt, 'StopOption', 'Stop at specified time')
set_cdata(mt, 'FinalTime', '10.0')
for tt in sim.iter('Title'):
    tt.text = etree.CDATA('Bass_Diffusion : Simulation')
for tx in sim.iter('Text'):
    if tx.find('Id') is None and (tx.text or '').strip() == 'NewProductDiffusion':
        tx.text = etree.CDATA('Bass_Diffusion')
rc = model.find('RunConfiguration').find('ModelTimeProperties')
set_cdata(rc, 'FinalTime', '10.0')

copy_code = ('DataSet c = new DataSet(200);\n'
             'for (int i = 0; i < root.ClientsDS.size(); i++) c.add(root.ClientsDS.getX(i), root.ClientsDS.getY(i));\n'
             'DataSet s = new DataSet(200);\n'
             'for (int i = 0; i < root.SalesDS.size(); i++) s.add(root.SalesDS.getX(i), root.SalesDS.getY(i));\n'
             'String lbl = "Ad=" + format(root.AdEffectiveness);\n'
             'clientsPlot.addDataSet(c, lbl);\n'
             'salesPlot.addDataSet(s, lbl);\n'
             'finalClients.add(root.AdEffectiveness, root.Clients);\n'
             'double maxS = 0, tMax = 0;\n'
             'for (int i = 0; i < s.size(); i++) if (s.getY(i) > maxS) { maxS = s.getY(i); tMax = s.getX(i); }\n'
             'traceln("AdEffectiveness=" + root.AdEffectiveness + "  Clients(10)=" + root.Clients + "  sum=" + (root.Clients + root.PotentialClients));\n'
             + csv_append_java('sweepStarted', 'bass_sweep_final.csv', 'ad_effectiveness,clients_t10,potential_clients_t10,total_t10,max_sales,time_of_max_sales',
                               ['root.AdEffectiveness', 'root.Clients', 'root.PotentialClients', 'root.Clients + root.PotentialClients',
                                'maxS', 'tMax'], guard=None) + '\n'
             + 'for (int i = 0; i < c.size(); i++) {\n'
             + csv_append_java('trajStarted', 'bass_sweep_trajectories.csv', 'ad_effectiveness,time_year,clients,sales',
                               ['root.AdEffectiveness', 'c.getX(i)', 'c.getY(i)', 's.getY(i)'], guard=None)
             + '\n}')
pv_shapes = [
    text(ids, 'pvTitle', 40, 30, 'AdEffectiveness sweep 0 .. 0.20 step 0.01 (21 runs, stop at t = 10)', size=18, col='steelBlue'),
    text(ids, 'pvCheck', 40, 130, 'check', size=12, code=(
        'finalClients.size() == 0 ? "Press Run" : "Runs finished: " + finalClients.size()\n'
        '+ "\\nClients at t=10 with AdEffectiveness = 0: " + format(finalClients.getY(0))\n'
        '+ "\\nClients at t=10 with AdEffectiveness = 0.20: " + format(finalClients.getY(finalClients.size() - 1))')),
]
pv_charts = [
    plot_datasets(ids, 'clientsPlot', 40, 200, 520, 340, [], unit='YEAR', point='NONE', line_width='1.0', draw_line=True),
    plot_datasets(ids, 'salesPlot', 580, 200, 520, 340, [], unit='YEAR', point='NONE', line_width='1.0', draw_line=True),
    plot_datasets(ids, 'finalClientsPlot', 40, 560, 520, 260, [('Clients at t = 10', 'finalClients', 'darkOrange')],
                  unit='YEAR', point='CIRCLE', line_width='1.0', draw_line=True, legend=False),
]
pv = param_variation(
    ids, main_id, 'AdEffectivenessSweep', 'Bass_Diffusion : AdEffectivenessSweep',
    [(vid['ContactRate'], ('FIXED',)), (vid['SalesFraction'], ('FIXED',)),
     (vid['AdEffectiveness'], ('RANGE', '0', '0.2', '0.01')), (vid['TotalPopulation'], ('FIXED',)),
     (vid['exportCSV'], ('FIXED', 'false'))],
    stop_time='10.0', after_run=copy_code, number_of_runs=21,
    variables=[plain_var(ids, 'sweepStarted', -200, 40, 'boolean', 'false'),
               plain_var(ids, 'trajStarted', -200, 70, 'boolean', 'false')],
    analysis=[dataset(ids, 'finalClients', -200, 100, auto=False, unit='YEAR', keep=100, freeze_x=False)],
    shapes=pv_shapes, charts=pv_charts, parallel=False)
exps.append(pv)

save(t, OUT)
print('wrote', OUT)
