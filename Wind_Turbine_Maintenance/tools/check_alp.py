"""Static checks for generated .alp files (NOT an AnyLogic build):
1. XML parses; element Ids unique; every SourceId/TargetId/Target/PresentationId/ItemName reference resolves.
2. All Java snippets (functions, actions, guards, expressions, chart/text code, block parameters,
   experiment code) are extracted into surrogate Java classes and compiled with javac against
   hand-written stubs of the AnyLogic API calls they use.
"""
import os, re, subprocess, sys, tempfile, textwrap
from lxml import etree

PML_NUMERIC = {'rate', 'delayTime', 'capacity', 'probability', 'queueCapacity', 'interarrivalTime'}
PML_BOOL = {'condition', 'conditionIsProbabilistic'}
PML_SKIP = {'newEntity', 'newUnit', 'resourcePool', 'entityLocation', 'entityLocationQueue', 'entityLocationDelay',
            'homeNodes', 'seizeFromOnePool', 'maximumCapacity'}

STUBS = r'''
import java.awt.Color;
import java.util.*;
class State {}
class Statechart { public void fireEvent(Object o) {} public void receiveMessage(Object o) {} }
class Stat { public double mean(){return 0;} public int count(){return 0;} public void add(double v){} public double max(){return 0;} public void reset(){} }
class StatisticsDiscrete extends Stat {}
class HistogramData extends Stat {}
class DataSet { public DataSet(int c){} public void add(double x,double y){} public int size(){return 0;} public double getX(int i){return 0;} public double getY(int i){return 0;} public void reset(){} }
class Plot { public void addDataSet(DataSet d, String t){} }
class Presentation { public void setPresentable(Object o){} }
class Engine { public Object getRoot(){return null;} }
class Utils {
  public static final Color red=Color.RED, green=Color.GREEN, yellow=Color.YELLOW, blue=Color.BLUE, gray=Color.GRAY, steelBlue=Color.BLUE;
  public double time(){return 0;} public double day(){return 24;} public double week(){return 168;} public double hour(){return 1;}
  public double uniform(double a,double b){return a;} public double triangular(double a,double b,double c){return b;}
  public double exponential(double r){return r;} public boolean randomTrue(double p){return true;}
  public String format(double v){return "";} public static double max(double a,double b){return Math.max(a,b);}
  public static int max(int a,int b){return Math.max(a,b);} public static double abs(double a){return Math.abs(a);}
  public static double min(double a,double b){return Math.min(a,b);} public void traceln(Object o){}
  public Presentation getPresentation(){return null;} public Engine getEngine(){return null;}
}
class Agent extends Utils {
  public Statechart statechart = new Statechart();
  public int getIndex(){return 0;} public double getX(){return 0;} public double getY(){return 0;}
  public void setXY(double x,double y){} public void moveTo(double x,double y){} public boolean inState(State s){return true;}
  public Agent getOwner(){return null;} public Agent getRootAgent(){return null;} public void receive(Object m){}
}
class AgentList<T> extends ArrayList<T> {}
class Experiment<R> extends Utils { public R root; public static final int IDLE=0; public int getState(){return 0;} public void run(){} public int getCurrentIteration(){return 0;} }
// Process Modeling Library stubs (only members used in this course model)
class StatsSize { public double mean(){return 0;} }
class Queue<T> { public int capacity; public StatsSize statsSize=new StatsSize(); public int size(){return 0;} }
class Delay<T> { public int size(){return 0;} public StatsSize statsUtilization=new StatsSize(); }
class Service<T> { public int queueSize(){return 0;} public int size(){return 0;} public double utilization(){return 0;} }
class ResourcePool { public double utilization(){return 0;} }
class SelectOutput<T> {} class Source<T> {} class Sink<T> {}
'''


def jtype(t):
    t = (t or 'double').strip()
    return t


def find_classes(model):
    return [c for c in model.find('ActiveObjectClasses') if isinstance(c.tag, str)]


def check_xml(path):
    errs = []
    t = etree.parse(path)
    root = t.getroot()
    ids = {}
    for e in root.iter('Id'):
        if e.text and e.text.strip() not in ('0',):
            par = e.getparent()
            if par.tag in ('ParameterEditor', 'FreeformParamValue', 'RangeVariationParamValue', 'GenericParameter',
                           'DatasetExpression', 'DataItem', 'HistogramDataExpression', 'PredefParamValue'):
                continue
            ids.setdefault(e.text.strip(), []).append(par.tag)
    dup = {k: v for k, v in ids.items() if len(v) > 1}
    if dup:
        errs.append(f'duplicate Ids: {list(dup.items())[:5]}')
    allids = set(ids)
    for e in root.iter():
        if not isinstance(e.tag, str):
            continue
        for a in ('SourceId', 'TargetId', 'Source', 'Target'):
            v = e.get(a)
            if v and v not in allids:
                errs.append(f'{e.tag} {a}={v} unresolved')
    pres = {e.findtext('Id') for e in root.iter('EmbeddedObjectPresentation')}
    for e in root.iter('PresentationId'):
        if e.text not in pres:
            errs.append(f'PresentationId {e.text} unresolved')
    model = root.find('Model')
    gps = {}
    for c in find_classes(model):
        gp = c.find('GenericParameter')
        if gp is not None:
            gps[c.findtext('Name')] = gp.findtext('Id')
    pkg = model.findtext('JavaPackageName')
    for r in root.iter('GenericParameterSubstituteReference'):
        if r.findtext('PackageName') == pkg and gps.get(r.findtext('ClassName')) != r.findtext('ItemName'):
            errs.append(f'generic ref {r.findtext("ClassName")} {r.findtext("ItemName")} != {gps.get(r.findtext("ClassName"))}')
    for r in root.iter('ExtendsReference'):
        if r.findtext('ClassName') not in gps:
            errs.append('extends unknown ' + r.findtext('ClassName'))
    for r in root.iter('PackageName'):
        if r.text and r.text not in (pkg,) and not r.text.startswith('com.anylogic'):
            errs.append('foreign package ' + r.text)
    mains = [c for c in find_classes(model) if c.findtext('Name') == 'Main']
    main_params = {v.findtext('Id') for v in mains[0].iter('Variable') if v.get('Class') == 'Parameter'} if mains else set()
    for exp in model.find('Experiments'):
        if not isinstance(exp.tag, str):
            continue
        if exp.get('ActiveObjectClassId') != mains[0].findtext('Id'):
            errs.append(f'{exp.tag} not bound to Main')
        for rv in exp.findall('RangeVariationParamValue'):
            if rv.findtext('Id') not in main_params:
                errs.append('range param ' + rv.findtext('Id') + ' not a Main parameter')
        if exp.tag == 'ParamVariationExperiment':
            got = {rv.findtext('Id') for rv in exp.findall('RangeVariationParamValue')}
            if got != main_params:
                errs.append('ParamVariation does not list every Main parameter')
    # connectors reference existing blocks
    for c in find_classes(model):
        names = {e.findtext('Name') for e in c.iter('EmbeddedObject')}
        for con in c.iter('Connector'):
            for tag in ('SourceEmbeddedObjectReference', 'TargetEmbeddedObjectReference'):
                n = con.find(tag).findtext('ItemName')
                if n not in names:
                    errs.append(f'connector to unknown block {n}')
    return t, errs


class JavaGen:
    def __init__(self, model):
        self.model = model
        self.pkg = model.findtext('JavaPackageName')
        self.classes = {c.findtext('Name'): c for c in find_classes(model)}
        self.snip = 0
        self.ext = {}
        for n, c in self.classes.items():
            e = c.find('ExtendsReference')
            self.ext[n] = e.findtext('ClassName') if e is not None else None

    def m(self, kind, code, ret='void', args=''):
        self.snip += 1
        code = code or ''
        if ret == 'void':
            body = code
        else:
            body = f'return ({code});' if code.strip() else f'return ({ret}) null;' if ret != 'boolean' else 'return true;'
            if ret in ('double', 'int'):
                body = f'return ({ret})({code});' if code.strip() else 'return 0;'
        return f'  // {kind}\n  {ret} __s{self.snip}({args}) {{\n{textwrap.indent(body, "    ")}\n  }}\n'

    def agent_class(self, name, c):
        out = []
        sup = self.ext.get(name) or 'Agent'
        fields, meths = [], []
        add = c.findtext('AdditionalClassCode')
        if add:
            fields.append(add)
        for v in c.iter('Variable'):
            if v.getparent().tag != 'Variables' or v.getparent().getparent() is not c:
                continue
            cl, n, p = v.get('Class'), v.findtext('Name'), v.find('Properties')
            if cl == 'Parameter':
                ty = jtype(p.findtext('Type'))
                dv = p.findtext('DefaultValue/Code')
                fields.append(f'  public {ty} {n};\n  public void set_{n}({ty} v) {{ {n} = v; }}')
                if dv:
                    meths.append(self.m(f'default {n}', dv, ty))
            elif cl == 'PlainVariable':
                ty = jtype(p.findtext('Type'))
                iv = p.findtext('InitialValue/Code')
                fields.append(f'  public {ty} {n}' + (f' = {iv};' if iv else ';'))
            elif cl == 'CollectionVariable':
                fields.append(f'  public {p.findtext("CollectionClass")}<{p.findtext("ElementClass")}> {n} = new {p.findtext("CollectionClass")}<>();')
            elif cl in ('StockVariable', 'Flow', 'AuxVariable'):
                fields.append(f'  public double {n};')
                for tag in ('Formula', 'InitialValue'):
                    code = p.findtext(tag)
                    if code:
                        meths.append(self.m(f'{cl} {n} {tag}', code, 'double'))
        for a in c.iter('Statistics'):
            fields.append(f'  public StatisticsDiscrete {a.findtext("Name")} = new StatisticsDiscrete();')
        for a in c.iter('HistogramData'):
            if a.getparent().tag == 'AnalysisData':
                fields.append(f'  public HistogramData {a.findtext("Name")} = new HistogramData();')
        for a in c.iter('DataSet'):
            if a.getparent().tag == 'AnalysisData':
                fields.append(f'  public DataSet {a.findtext("Name")} = new DataSet(100);')
                if a.findtext('VerticalAxisExpression'):
                    meths.append(self.m('dataset', a.findtext('VerticalAxisExpression'), 'double'))
        cl_ = c.find('ContainerLinks')
        if cl_ is not None:
            for l in cl_:
                fields.append(f'  public {l.findtext("ActiveObjectClass/ClassName")} {l.findtext("Name")};')
        # statechart
        sc = c.find('StatechartElements')
        if sc is not None:
            types = {}
            for e in sc:
                if e.get('Class') in ('State', 'FinalState'):
                    fields.append(f'  public static final State {e.findtext("Name")} = new State();')
                    for tag in ('EntryAction', 'ExitAction'):
                        if e.find('Properties').findtext(tag):
                            meths.append(self.m(f'{e.findtext("Name")} {tag}', e.find('Properties').findtext(tag)))
            for e in sc:
                if e.get('Class') != 'Transition':
                    continue
                p = e.find('Properties')
                trig = p.get('Trigger')
                mt = p.findtext('MessageType') or 'Object'
                arg = f'{mt} msg'
                meths.append(self.m(f'{e.findtext("Name")} guard', p.findtext('Condition'), 'boolean', arg))
                if trig == 'timeout':
                    meths.append(self.m(f'{e.findtext("Name")} timeout', p.findtext('Timeout/Code'), 'double', arg))
                if trig == 'rate':
                    meths.append(self.m(f'{e.findtext("Name")} rate', p.findtext('Rate/Code'), 'double', arg))
                if trig == 'message' and p.findtext('FilterType') == 'equalsTo':
                    meths.append(self.m(f'{e.findtext("Name")} equals', f'msg.equals({p.findtext("EqualsExpression")})', 'boolean', arg))
                if p.findtext('Action'):
                    meths.append(self.m(f'{e.findtext("Name")} action', p.findtext('Action'), 'void', arg))
        for ev in c.iter('Event'):
            p = ev.find('Properties')
            meths.append(self.m('event first', p.findtext('OccurrenceTime/Code'), 'double'))
            meths.append(self.m('event recurrence', p.findtext('RecurrenceCode/Code'), 'double'))
            meths.append(self.m('event action', ev.findtext('Action')))
        for f in c.iter('Function'):
            args = ', '.join(f'{a.findtext("Type")} {a.findtext("Name")}' for a in f.findall('Parameter'))
            ret = f.findtext('ReturnType') if f.findtext('ReturnModificator') == 'RETURNS_VALUE' else 'void'
            meths.append(f'  public {ret} {f.findtext("Name")}({args}) {{\n{textwrap.indent(f.findtext("Body") or "", "    ")}\n  }}\n')
        if c.findtext('StartupCode'):
            meths.append(self.m('startup', c.findtext('StartupCode')))
        # embedded objects
        eo = c.find('EmbeddedObjects')
        if eo is not None:
            for e in eo:
                n = e.findtext('Name')
                pk = e.findtext('ActiveObjectClass/PackageName')
                cn = e.findtext('ActiveObjectClass/ClassName')
                if pk == self.pkg:
                    if e.findtext('ReplicationFlag') == 'true':
                        pc = f'Pop_{n}'
                        st = ''.join(f'    int {s.findtext("Name")}() {{ return 0; }}\n' for s in e.findall('StatisticsItem'))
                        out.append(f'class {pc} extends AgentList<{cn}> {{\n{st}}}\n')
                        fields.append(f'  public {pc} {n} = new {pc}();')
                        meths.append(self.m(f'{n} count', e.findtext('Replication/Code'), 'int'))
                        for s in e.findall('StatisticsItem'):
                            meths.append(self.m(f'{n} stat', s.findtext('Condition'), 'boolean', f'{cn} item'))
                    else:
                        fields.append(f'  public {cn} {n};')
                else:  # Process Modeling Library block
                    g = e.findtext('GenericParameterSubstitute/GenericParameterSubstituteValue/Code') or 'Customer'
                    if cn == 'ResourcePool':
                        fields.append(f'  public ResourcePool {n};')
                    else:
                        fields.append(f'  public {cn}<{g}> {n};')
                    for p in e.find('Parameters'):
                        pn, v = p.findtext('Name'), p.find('Value')
                        if v is None or pn in PML_SKIP or v.get('Class') == 'EntityCodeValue':
                            continue
                        code = v.findtext('Code') or ''
                        ag = f'{g} agent'
                        if pn in PML_NUMERIC:
                            meths.append(self.m(f'{n}.{pn}', code, 'double', ag))
                        elif pn in PML_BOOL:
                            meths.append(self.m(f'{n}.{pn}', code, 'boolean', ag))
                        elif pn.startswith('on'):
                            meths.append(self.m(f'{n}.{pn}', code, 'void', ag))
        self.presentation(c, meths)
        cls = f'class {name} extends {sup} {{\n' + '\n'.join(fields) + '\n' + ''.join(meths) + '}\n'
        return ''.join(out) + cls

    def presentation(self, c, meths):
        for e in c.iter():
            if not isinstance(e.tag, str):
                continue
            if e.tag in ('FillColorCode', 'ColorCode', 'LineColorCode') and e.text:
                meths.append(self.m(e.tag, e.text, 'Color'))
            elif e.tag == 'TextCode' and e.text:
                meths.append(self.m('TextCode', e.text, 'Object'))
            elif e.tag == 'ActionCode' and e.text:
                meths.append(self.m('ActionCode', e.text))
            elif e.tag == 'EnableExpression' and e.text:
                meths.append(self.m('EnableExpression', e.text, 'boolean'))
            elif e.tag == 'Expression2' and e.text and (e.getparent().findtext('Expression2Flag') == 'true'):
                meths.append(self.m('chart value', e.text, 'double'))
            elif e.tag == 'Expression' and e.getparent().tag in ('DataItem',):
                meths.append(self.m('bar value', e.text, 'double'))

    def experiment(self, exp):
        name = exp.findtext('Name')
        fields, meths = [], []
        for v in exp.iter('Variable'):
            p = v.find('Properties')
            iv = p.findtext('InitialValue/Code')
            fields.append(f'  public {p.findtext("Type")} {v.findtext("Name")}' + (f' = {iv};' if iv else ';'))
        for a in exp.iter('DataSet'):
            fields.append(f'  public DataSet {a.findtext("Name")} = new DataSet(100);')
        for a in exp.iter('Plot'):
            fields.append(f'  public Plot {a.findtext("Name")} = new Plot();')
        for tag in ('AfterSimulationRunCode', 'BeforeSimulationRunCode', 'AfterIterationCode', 'InitialSetupCode'):
            if exp.findtext(tag):
                meths.append(self.m(tag, exp.findtext(tag)))
        self.presentation(exp, meths)
        return (f'class Exp_{name} extends Experiment<Main> {{\n' + '\n'.join(fields) + '\n' + ''.join(meths) + '}\n')

    def source(self):
        parts = [f'package {self.pkg};\nimport java.awt.Color;\nimport java.util.*;\n', STUBS.replace('import java.awt.Color;\nimport java.util.*;\n', '')]
        ol = self.model.find('OptionLists')
        if ol is not None:
            for o in ol:
                parts.append(f'enum {o.findtext("Name")} {{ ' + ', '.join(x.findtext('Name') for x in o.findall('Option')) + ' }\n')
        for n, c in self.classes.items():
            parts.append(self.agent_class(n, c))
        for e in self.model.find('Experiments'):
            if isinstance(e.tag, str):
                parts.append(self.experiment(e))
        return '\n'.join(parts)


def main(paths, keep_dir=None):
    ok = True
    for p in paths:
        t, errs = check_xml(p)
        print(f'== {os.path.basename(p)}: XML parsed; reference check: {"OK" if not errs else "FAIL"}')
        for e in errs:
            print('   ', e)
            ok = False
        g = JavaGen(t.getroot().find('Model'))
        src = g.source()
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, g.pkg))
        jf = os.path.join(d, g.pkg, 'Surrogate.java')
        open(jf, 'w').write(src)
        if keep_dir:
            os.makedirs(keep_dir, exist_ok=True)
            open(os.path.join(keep_dir, 'Surrogate.java'), 'w').write(src)
        r = subprocess.run(['javac', '-nowarn', '-Xlint:none', '-d', d, jf], capture_output=True, text=True)
        msg = '\n'.join(l for l in r.stderr.splitlines() if not l.startswith('Picked up'))
        print(f'   javac on {g.snip} extracted snippets + functions: {"OK" if r.returncode == 0 else "FAIL"}')
        if r.returncode:
            ok = False
            print(msg[:6000])
            open(f'/tmp/{g.pkg}_Surrogate.java', 'w').write(src)
    return ok


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('alp', nargs='+')
    ap.add_argument('--keep-java', help='folder to keep the generated surrogate Java source in')
    a = ap.parse_args()
    sys.exit(0 if main(a.alp, a.keep_java) else 1)
