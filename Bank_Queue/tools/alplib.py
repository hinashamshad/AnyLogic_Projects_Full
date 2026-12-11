"""Helpers for writing AnyLogic 8 .alp XML (8.0.4 / 8.3.1 single-file format).

Every element template below is copied from a public AnyLogic model saved by
AnyLogic 8.2.x / 8.3.x (AlpVersion 8.0.4 / 8.3.1) and only parameterised.
"""
import copy, re
from xml.sax.saxutils import escape
from lxml import etree

PARSER = etree.XMLParser(strip_cdata=False, huge_tree=True)

HEADER = ('<?xml version="1.0" encoding="UTF-8"?>\n<!--\n'
          '*************************************************\n'
          '\t         AnyLogic Project File \n'
          '*************************************************\t         \n-->\n')


META = {}


class Ids:
    def __init__(self, start):
        self.n = start

    def __call__(self):
        self.n += 7
        return self.n


def cd(s):
    """CDATA section text (AnyLogic stores names/code as CDATA)."""
    s = '' if s is None else str(s)
    return '<![CDATA[' + s.replace(']]>', ']]]]><![CDATA[>') + ']]>'


def frag(xml):
    return etree.fromstring(xml, PARSER)


def load(path):
    return etree.parse(path, PARSER)


def save(tree, path):
    body = etree.tostring(tree.getroot(), encoding='unicode')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(HEADER + body + '\n')


def set_cdata(el, tag, text):
    """Set (or create) child <tag> with CDATA text."""
    c = el.find(tag)
    if c is None:
        c = etree.SubElement(el, tag)
    for ch in list(c):
        c.remove(ch)
    c.text = etree.CDATA('' if text is None else str(text))
    return c


def set_text(el, tag, text):
    c = el.find(tag)
    if c is None:
        c = etree.SubElement(el, tag)
    c.text = str(text)
    return c


def color(name):
    table = {
        'black': -16777216, 'white': -1, 'red': -65536, 'green': -16744448, 'lime': -16711936,
        'blue': -16776961, 'navy': -16777088, 'orange': -23296, 'darkOrange': -29696,
        'yellow': -256, 'gold': -10496, 'gray': -8355712, 'silver': -4144960,
        'dodgerBlue': -14774017, 'steelBlue': -12156236, 'purple': -8388480,
        'lightGray': -2894893, 'wheat': -663885, 'lavender': -1644806,
        'forestGreen': -14513374, 'darkRed': -7667712, 'teal': -16744320,
    }
    return table[name]


def label():
    return '<Label><X>10</X><Y>0</Y></Label>'


def head(id_, name, x, y, public=False, show_label=True, lab='<Label><X>10</X><Y>0</Y></Label>'):
    return (f'<Id>{id_}</Id>\n<Name>{cd(name)}</Name>\n<X>{x}</X><Y>{y}</Y>\n{lab}\n'
            f'<PublicFlag>{str(public).lower()}</PublicFlag>\n<PresentationFlag>true</PresentationFlag>\n'
            f'<ShowLabel>{str(show_label).lower()}</ShowLabel>\n')


def cuv(tag, code, unit, unit_class='TimeUnits'):
    return f'<{tag} Class="CodeUnitValue">\n<Code>{cd(code)}</Code>\n<Unit Class="{unit_class}">{cd(unit)}</Unit>\n</{tag}>\n'


# ---------------------------------------------------------------- variables
def parameter(ids, name, x, y, type_, default=None, editor='TEXT_BOX', smin=0, smax=100, unit_type='NONE'):
    dv = '' if default is None else f'<DefaultValue Class="CodeValue">\n<Code>{cd(default)}</Code>\n</DefaultValue>\n'
    pid = ids(); eid = ids()
    return frag(f'''<Variable Class="Parameter">
{head(pid, name, x, y)}<Properties SaveInSnapshot="true" ModificatorType="STATIC">
<Type>{cd(type_)}</Type>
<UnitType>{cd(unit_type)}</UnitType>
<SdArray>false</SdArray>
{dv}<ParameterEditor>
<Id>{eid}</Id>
<EditorContolType>{editor}</EditorContolType>
<MinSliderValue>{cd(smin)}</MinSliderValue>
<MaxSliderValue>{cd(smax)}</MaxSliderValue>
<DelimeterType>NO_DELIMETER</DelimeterType>
</ParameterEditor>
</Properties>
</Variable>''')


def plain_var(ids, name, x, y, type_, init=None):
    iv = '' if init is None else f'<InitialValue Class="CodeValue">\n<Code>{cd(init)}</Code>\n</InitialValue>\n'
    return frag(f'''<Variable Class="PlainVariable">
{head(ids(), name, x, y)}<Properties SaveInSnapshot="true" Constant="false" AccessType="public" StaticVariable="false">
<Type>{cd(type_)}</Type>
{iv}</Properties>
</Variable>''')


def collection_var(ids, name, x, y, coll, elem):
    return frag(f'''<Variable Class="CollectionVariable">
{head(ids(), name, x, y)}<Properties SaveInSnapshot="true" AccessType="public" StaticVariable="false">
<CollectionClass>{cd(coll)}</CollectionClass>
<ElementClass>{cd(elem)}</ElementClass>
<ValueElementClass>{cd('String')}</ValueElementClass>
</Properties>
</Variable>''')


def function(ids, name, x, y, body, args=(), returns=None):
    mod = 'RETURNS_VALUE' if returns else 'VOID'
    a = ''.join(f'<Parameter>\n<Name>{cd(n)}</Name>\n<Type>{cd(t)}</Type>\n</Parameter>\n' for n, t in args)
    return frag(f'''<Function AccessType="default" StaticFunction="false">
<ReturnModificator>{mod}</ReturnModificator>
<ReturnType>{cd(returns or 'double')}</ReturnType>
{head(ids(), name, x, y)}{a}<Body>{cd(body)}</Body>
</Function>''')


def event_cyclic(ids, name, x, y, first_code, recur_code, action, unit='HOUR', rate_unit='PER_HOUR'):
    return frag(f'''<Event>
{head(ids(), name, x, y)}<Properties TriggerType="timeout" Mode="cyclic">
{cuv('Timeout', '1', unit)}{cuv('Rate', '1', rate_unit, 'RateUnits')}<OccurrenceAtTime>true</OccurrenceAtTime>
<OccurrenceDate>1765411200000</OccurrenceDate>
{cuv('OccurrenceTime', first_code, unit)}{cuv('RecurrenceCode', recur_code, unit)}<Condition>{cd('false')}</Condition>
</Properties>
<Action>{cd(action)}</Action>
</Event>''')


def statistics(ids, name, x, y, value='', auto=False, discrete=True, unit='HOUR'):
    return frag(f'''<Statistics>
{head(ids(), name, x, y, lab='<Label><X>15</X><Y>0</Y></Label>')}<AutoUpdate>{str(auto).lower()}</AutoUpdate>
<OccurrenceAtTime>true</OccurrenceAtTime>
<OccurrenceDate>1765411200000</OccurrenceDate>
{cuv('OccurrenceTime', '0', unit)}{cuv('RecurrenceCode', '1', unit)}<Discrete>{str(discrete).lower()}</Discrete>
<ValueCode>{cd(value)}</ValueCode>
</Statistics>''')


def dataset(ids, name, x, y, vert='', auto=True, recur='1', unit='HOUR', keep=100, freeze_x=True, horiz=None):
    h = '' if horiz is None else f'<HorizontalAxisExpression>{cd(horiz)}</HorizontalAxisExpression>\n'
    v = f'<VerticalAxisExpression>{cd(vert)}</VerticalAxisExpression>\n' if vert else ''
    return frag(f'''<DataSet>
{head(ids(), name, x, y, lab='<Label><X>15</X><Y>0</Y></Label>')}<AutoUpdate>{str(auto).lower()}</AutoUpdate>
<OccurrenceAtTime>true</OccurrenceAtTime>
<OccurrenceDate>1765411200000</OccurrenceDate>
{cuv('OccurrenceTime', '0', unit)}{cuv('RecurrenceCode', recur, unit)}<FreezeXAxis>{str(freeze_x).lower()}</FreezeXAxis>
{h}{v}<SamplesToKeep>{keep}</SamplesToKeep>
</DataSet>''')


# ------------------------------------------------------------------ shapes
def text(ids, name, x, y, txt, code=None, size=12, col='black', align='LEFT', style=0):
    tc = '' if code is None else f'<TextCode>{cd(code)}</TextCode>\n'
    return frag(f'''<Text>
{head(ids(), name, x, y, public=True, show_label=False)}<DrawMode>SHAPE_DRAW_2D3D</DrawMode>
<AsObject>true</AsObject>
<EmbeddedIcon>false</EmbeddedIcon>
<Z>0</Z>
<Rotation>0.0</Rotation>
<Color>{color(col)}</Color>
<Text>{cd(txt)}</Text>
{tc}<Font>
<Name>SansSerif</Name>
<Size>{size}</Size>
<Style>{style}</Style>
</Font>
<Alignment>{align}</Alignment>
</Text>''')


def oval(ids, name, x, y, rx, ry, fill='white', fill_code=None, line='black', line_width=1):
    fc = '' if fill_code is None else f'<FillColorCode>{cd(fill_code)}</FillColorCode>\n'
    lc = '<LineColor/>' if line is None else f'<LineColor>{color(line)}</LineColor>'
    return frag(f'''<Oval>
{head(ids(), name, x, y, public=True, show_label=False)}<DrawMode>SHAPE_DRAW_2D3D</DrawMode>
<AsObject>true</AsObject>
<EmbeddedIcon>false</EmbeddedIcon>
<Z>0</Z>
<ZHeight>5</ZHeight>
<LineWidth>{line_width}</LineWidth>
{lc}
<LineMaterial>null</LineMaterial>
<LineStyle>SOLID</LineStyle>
<RadiusX>{rx}</RadiusX>
<RadiusY>{ry}</RadiusY>
<Rotation>0.0</Rotation>
<FillColor>{color(fill)}</FillColor>
{fc}<FillMaterial>null</FillMaterial>
</Oval>''')


def rectangle(ids, name, x, y, w, h, fill='white', line='black', fill_code=None, line_width=1):
    fc = '' if fill_code is None else f'<FillColorCode>{cd(fill_code)}</FillColorCode>\n'
    f_ = '<FillColor/>' if fill is None else f'<FillColor>{color(fill)}</FillColor>'
    return frag(f'''<Rectangle>
{head(ids(), name, x, y, public=True, show_label=False)}<DrawMode>SHAPE_DRAW_2D3D</DrawMode>
<AsObject>true</AsObject>
<EmbeddedIcon>false</EmbeddedIcon>
<Z>0</Z>
<ZHeight>10</ZHeight>
<LineWidth>{line_width}</LineWidth>
<LineColor>{color(line)}</LineColor>
<LineMaterial>null</LineMaterial>
<LineStyle>SOLID</LineStyle>
<Width>{w}</Width>
<Height>{h}</Height>
<Rotation>0.0</Rotation>
{f_}
{fc}<FillMaterial>null</FillMaterial>
</Rectangle>''')


def line(ids, name, x, y, dx, dy, col='black', width=1):
    return frag(f'''<Line>
{head(ids(), name, x, y, public=True, show_label=False)}<DrawMode>SHAPE_DRAW_2D3D</DrawMode>
<AsObject>true</AsObject>
<EmbeddedIcon>false</EmbeddedIcon>
<Z>0</Z>
<ZHeight>10</ZHeight>
<LineWidth>{width}</LineWidth>
<LineColor>{color(col)}</LineColor>
<LineMaterial>null</LineMaterial>
<LineStyle>SOLID</LineStyle>
<BeginArrowSize>1</BeginArrowSize>
<BeginArrowStyle>0</BeginArrowStyle>
<EndArrowSize>1</EndArrowSize>
<EndArrowStyle>0</EndArrowStyle>
<Dx>{dx}</Dx>
<Dy>{dy}</Dy>
<Dz>0</Dz>
</Line>''')


def button(ids, name, x, y, label_text, action, w=160, h=30, enable=None, id_=None):
    en = '' if enable is None else f'<EnableExpression>{cd(enable)}</EnableExpression>\n'
    return frag(f'''<Control Type="Button">
<EmbeddedIcon>false</EmbeddedIcon>
{head(ids() if id_ is None else id_, name, x, y, public=True, show_label=False)}<BasicProperties Width="{w}" Height="{h}" AsObject="true">
<EmbeddedIcon>false</EmbeddedIcon>
<FillColor/>
<TextColor/>
<Enabled>true</Enabled>
{en}<ActionCode>{cd(action)}</ActionCode>
</BasicProperties>
<ExtendedProperties>
<Font Name="Dialog" Size="11" Style="0"/>
<LabelText>{cd(label_text)}</LabelText>
</ExtendedProperties>
</Control>''')


def _chart_head(ids, name, x, y, w, h, unit, recur='1', auto=True, cw=None, ch=None, legend=True):
    cw = cw if cw is not None else w - 80
    ch = ch if ch is not None else h - 90
    return f'''{head(ids(), name, x, y, public=True, show_label=False, lab='<Label><X>0</X><Y>-10</Y></Label>')}<AutoUpdate>{str(auto).lower()}</AutoUpdate>
<OccurrenceAtTime>true</OccurrenceAtTime>
<OccurrenceDate>1765411200000</OccurrenceDate>
{cuv('OccurrenceTime', '0', unit)}{cuv('RecurrenceCode', recur, unit)}<EmbeddedIcon>false</EmbeddedIcon>
<Width>{w}</Width>
<Height>{h}</Height>
<BackgroundColor/>
<BorderColor/>
<ChartArea>
<XOffset>50</XOffset>
<YOffset>30</YOffset>
<Width>{cw}</Width>
<Height>{ch}</Height>
<BackgroundColor>-1</BackgroundColor>
<BorderColor>-16777216</BorderColor>
<GridColor>-12566464</GridColor>
</ChartArea>
<Legend>
<Place>SOUTH</Place>
<TextColor>-16777216</TextColor>
<Size>30</Size>
</Legend>
<Labels>
<HorLabelsPosition>DEFAULT</HorLabelsPosition>
<VerLabelsPosition>DEFAULT</VerLabelsPosition>
<TextColor>-12566464</TextColor>
</Labels>
<Persistent>true</Persistent>
<ShowLegend>{str(legend).lower()}</ShowLegend>
'''


def time_plot(ids, name, x, y, w, h, items, unit, window, recur='1', keep=1000):
    """items: list of (title, expression, colour-name)."""
    ds = ''.join(f'''<DatasetExpression>
<Title>{cd(t)}</Title>
<Expression>{cd('my_dataset' + (str(i) if i else ''))}</Expression>
<Color>{color(c)}</Color>
<Expression2>{cd(e)}</Expression2>
<Expression2Flag>true</Expression2Flag>
<PointStyle>NONE</PointStyle>
<LineWidth>2.0</LineWidth>
</DatasetExpression>
''' for i, (t, e, c) in enumerate(items))
    return frag(f'''<TimePlot>
{_chart_head(ids, name, x, y, w, h, unit, recur)}<TimeWindowsMovementType>MOVEMENT_WITH_TIME</TimeWindowsMovementType>
<TimeWindowUnits>MODEL_TIME_UNIT</TimeWindowUnits>
<VerScaleFromExpression>{cd('0')}</VerScaleFromExpression>
<VerScaleToExpression>{cd('1')}</VerScaleToExpression>
<VerScaleType>AUTO</VerScaleType>
<DrawLine>true</DrawLine>
<Interpolation>LINEAR</Interpolation>
{ds}<SamplesToKeep>{keep}</SamplesToKeep>
<TimeWindowExpression>{cd(window)}</TimeWindowExpression>
<FillAreaUnderLine>false</FillAreaUnderLine>
<LabelFormat>MODEL_TIME_UNITS</LabelFormat>
</TimePlot>''')


def time_stack(ids, name, x, y, w, h, items, unit, window, recur='1', keep=1000, scale_to='10', scale_type='FIXED'):
    ds = ''.join(f'''<DatasetExpression>
<Expression>{cd('my_dataset')}</Expression>
<Color>{color(c)}</Color>
<Expression2>{cd(e)}</Expression2>
<Expression2Flag>true</Expression2Flag>
<Title>{cd(t)}</Title>
</DatasetExpression>
''' for (t, e, c) in items)
    return frag(f'''<TimeStackChart>
{_chart_head(ids, name, x, y, w, h, unit, recur)}<TimeWindowsMovementType>MOVEMENT_WITH_TIME</TimeWindowsMovementType>
<TimeWindowUnits>MODEL_TIME_UNIT</TimeWindowUnits>
<TimeWindowExpression>{cd(window)}</TimeWindowExpression>
{ds}<SamplesToKeep>{keep}</SamplesToKeep>
<VerScaleToExpression>{cd(scale_to)}</VerScaleToExpression>
<VerScaleType>{scale_type}</VerScaleType>
<LabelFormat>MODEL_TIME_UNITS</LabelFormat>
</TimeStackChart>''')


def plot_datasets(ids, name, x, y, w, h, items, unit='HOUR', point='CIRCLE', line_width='0.0', draw_line=False, legend=True):
    """Plot that shows DataSet objects. items: list of (title, datasetName, colour)."""
    ds = ''.join(f'''<DatasetExpression>
<Title>{cd(t)}</Title>
<Expression>{cd(e)}</Expression>
<Color>{color(c)}</Color>
<Expression2>{cd('0')}</Expression2>
<Expression2Flag>false</Expression2Flag>
<PointStyle>{point}</PointStyle>
<LineWidth>{line_width}</LineWidth>
</DatasetExpression>
''' for (t, e, c) in items)
    return frag(f'''<Plot>
{_chart_head(ids, name, x, y, w, h, unit, auto=False, legend=legend)}<VerScaleFromExpression>{cd('0')}</VerScaleFromExpression>
<VerScaleToExpression>{cd('1')}</VerScaleToExpression>
<VerScaleType>AUTO</VerScaleType>
<DrawLine>{str(draw_line).lower()}</DrawLine>
<Interpolation>LINEAR</Interpolation>
{ds}<SamplesToKeep>100</SamplesToKeep>
<HorScaleFromExpression>{cd('0')}</HorScaleFromExpression>
<HorScaleToExpression>{cd('1')}</HorScaleToExpression>
<HorScaleType>AUTO</HorScaleType>
</Plot>''')


# -------------------------------------------------------------- statecharts
def sc_entry(ids, name, x, y, target, parent='ROOT_NODE', dy=30):
    return frag(f'''<StatechartElement Class="EntryPoint" ParentState="{parent}">
{head(ids(), name, x, y)}<Points>
<Point><X>0</X><Y>0</Y></Point>
<Point><X>0</X><Y>{dy}</Y></Point>
</Points>
<Properties Target="{target}">
</Properties>
</StatechartElement>''')


def sc_state(id_, name, x, y, w, h, entry=None, exit_=None, fill='lavender'):
    ea = '' if entry is None else f'<EntryAction>{cd(entry)}</EntryAction>\n'
    xa = '' if exit_ is None else f'<ExitAction>{cd(exit_)}</ExitAction>\n'
    return frag(f'''<StatechartElement Class="State" ParentState="ROOT_NODE">
{head(id_, name, x, y, lab='<Label><X>10</X><Y>10</Y></Label>')}<Properties Width="{w}" Height="{h}">
{ea}{xa}<FillColor>{color(fill)}</FillColor>
</Properties>
</StatechartElement>''')


def sc_branch(id_, name, x, y):
    return frag(f'''<StatechartElement Class="Branch" ParentState="ROOT_NODE">
{head(id_, name, x, y, show_label=False)}<Properties>
</Properties>
</StatechartElement>''')


def sc_transition(ids, name, x, y, points, source, target, trigger, *, timeout='1', timeout_unit='HOUR',
                  rate='1', rate_unit='PER_HOUR', condition='true', message_type='Object',
                  default=True, filter_type='unconditionally', equals='"text"', action=None):
    pts = ''.join(f'<Point><X>{px}</X><Y>{py}</Y></Point>\n' for px, py in points)
    act = '' if action is None else f'<Action>{cd(action)}</Action>\n'
    return frag(f'''<StatechartElement Class="Transition" ParentState="ROOT_NODE">
{head(ids(), name, x, y, show_label=False)}<Points>
{pts}</Points>
<IconOffset>20.0</IconOffset>
<Properties Source="{source}" Target="{target}" Trigger="{trigger}">
{act}{cuv('Timeout', timeout, timeout_unit)}<Condition>{cd(condition)}</Condition>
{cuv('Rate', rate, rate_unit, 'RateUnits')}<MessageType>{cd(message_type)}</MessageType>
<DefaultTransition>{str(default).lower()}</DefaultTransition>
<FilterType>{cd(filter_type)}</FilterType>
<EqualsExpression>{cd(equals)}</EqualsExpression>
<SatisfiesExpression>{cd('true')}</SatisfiesExpression>
</Properties>
</StatechartElement>''')


# -------------------------------------------------------- agents / classes
def agent_class(ids, name, pkg, *, gp_id=None, extends=None, startup=None, import_=None,
                space='CONTINUOUS', width=500, height=500, layout='USER_DEF',
                speed=('10', 'MPS'), scale=('10', 'METER'), time_unit='HOUR', main_link=False,
                additional_code=None):
    cid = ids()
    gp_id = gp_id or ids()
    sid = ids(); conn = ids()
    ext = '' if extends is None else (f'<ExtendsReference>\n<PackageName>{cd(pkg)}</PackageName>\n'
                                      f'<ClassName>{cd(extends)}</ClassName>\n</ExtendsReference>\n')
    st = '' if startup is None else f'<StartupCode>{cd(startup)}</StartupCode>\n'
    im = '' if import_ is None else f'<Import>{cd(import_)}</Import>\n'
    ac = '' if additional_code is None else f'<AdditionalClassCode>{cd(additional_code)}</AdditionalClassCode>\n'
    cls = frag(f'''<ActiveObjectClass>
<Id>{cid}</Id>
<Name>{cd(name)}</Name>
{ac}<ClientAreaTopLeft><X>0</X><Y>0</Y></ClientAreaTopLeft>
<PresentationTopGroupPersistent>true</PresentationTopGroupPersistent>
<IconTopGroupPersistent>true</IconTopGroupPersistent>
{ext}{im}{st}<Generic>false</Generic>
<GenericParameter>
<Id>{gp_id}</Id>
<Name>{cd(gp_id)}</Name>
<GenericParameterValue Class="CodeValue">
<Code>{cd('T extends Agent')}</Code>
</GenericParameterValue>
<GenericParameterLabel>{cd('Generic parameter:')}</GenericParameterLabel>
</GenericParameter>
<FlowChartsUsage>ENTITY</FlowChartsUsage>
<SamplesToKeep>100</SamplesToKeep>
<LimitNumberOfArrayElements>false</LimitNumberOfArrayElements>
<ElementsLimitValue>100</ElementsLimitValue>
<MakeDefaultViewArea>true</MakeDefaultViewArea>
<SceneGridColor/>
<SceneBackgroundColor/>
<AgentProperties>
<SpaceType>{space}</SpaceType>
<EnvironmentDefinesInitialLocation>true</EnvironmentDefinesInitialLocation>
<RotateAnimationTowardsMovement>false</RotateAnimationTowardsMovement>
<RotateAnimationVertically>false</RotateAnimationVertically>
{cuv('VelocityCode', speed[0], speed[1], 'SpeedUnits')}</AgentProperties>
<EnvironmentProperties>
<EnableSteps>false</EnableSteps>
{cuv('StepDurationCode', '1.0', time_unit)}<SpaceType>{space}</SpaceType>
<WidthCode>{cd(width)}</WidthCode>
<HeightCode>{cd(height)}</HeightCode>
<ZHeightCode>{cd('0')}</ZHeightCode>
<ColumnsCountCode>{cd('100')}</ColumnsCountCode>
<RowsCountCode>{cd('100')}</RowsCountCode>
<NeigborhoodType>MOORE</NeigborhoodType>
<LayoutType>{layout}</LayoutType>
<LayoutTypeApplyOnStartup>true</LayoutTypeApplyOnStartup>
<NetworkType>USER_DEF</NetworkType>
<NetworkTypeApplyOnStartup>true</NetworkTypeApplyOnStartup>
<ConnectionsPerAgentCode>{cd('2')}</ConnectionsPerAgentCode>
<ConnectionsRangeCode>{cd('50')}</ConnectionsRangeCode>
<NeighborLinkFractionCode>{cd('0.95')}</NeighborLinkFractionCode>
<MCode>{cd('10')}</MCode>
</EnvironmentProperties>
<DatasetsCreationProperties>
<AutoCreate>false</AutoCreate>
<OccurrenceAtTime>true</OccurrenceAtTime>
<OccurrenceDate>1765411200000</OccurrenceDate>
{cuv('OccurrenceTime', '0', time_unit)}{cuv('RecurrenceCode', '1', time_unit)}</DatasetsCreationProperties>
<ScaleRuler>
<Id>{sid}</Id>
<Name>{cd('scale')}</Name>
<X>0</X><Y>-150</Y>
<PublicFlag>false</PublicFlag>
<PresentationFlag>false</PresentationFlag>
<ShowLabel>false</ShowLabel>
<DrawMode>SHAPE_DRAW_2D3D</DrawMode>
<Length>100</Length>
<Rotation>0</Rotation>
<ScaleType>BASED_ON_LENGTH</ScaleType>
<ModelLength>{scale[0]}</ModelLength>
<LengthUnits>{scale[1]}</LengthUnits>
<Scale>10</Scale>
<InheritedFromParentAgentType>true</InheritedFromParentAgentType>
</ScaleRuler>
<ConnectionsId>{conn}</ConnectionsId>
</ActiveObjectClass>''')
    META[name] = {'gp_id': gp_id, 'cid': cid, 'conn_id': conn}
    return cls


def agent_links(ids_conn):
    return frag(f'''<AgentLinks>
<AgentLink>
<Id>{ids_conn}</Id>
<Name>{cd('connections')}</Name>
<X>50</X><Y>-50</Y>
<Label><X>15</X><Y>0</Y></Label>
<PublicFlag>false</PublicFlag>
<PresentationFlag>true</PresentationFlag>
<ShowLabel>true</ShowLabel>
<HandleReceiveInConnections>false</HandleReceiveInConnections>
<AgentLinkType>COLLECTION_OF_LINKS</AgentLinkType>
<AgentLinkBidirectional>true</AgentLinkBidirectional>
<MessageType>{cd('Object')}</MessageType>
<LineStyle>SOLID</LineStyle>
<LineWidth>1</LineWidth>
<LineColor>-16777216</LineColor>
<LineZOrder>UNDER_AGENTS</LineZOrder>
<LineArrow>NONE</LineArrow>
<LineArrowPosition>END</LineArrowPosition>
</AgentLink>
</AgentLinks>''')


def container_links(ids, pkg, x=50, y=-100):
    return frag(f'''<ContainerLinks>
<ContainerLink>
{head(ids(), 'main', x, y)}<ActiveObjectClass>
<PackageName>{cd(pkg)}</PackageName>
<ClassName>{cd('Main')}</ClassName>
</ActiveObjectClass>
</ContainerLink>
</ContainerLinks>''')


def embedded_agent(name, x, y, pkg, cls_name, gp_id, pres_id, *, population=True, count='1',
                   speed=('10', 'MPS'), stats=(), params=()):
    st = ''.join(f'''<StatisticsItem>
<Name>{cd(n)}</Name>
<Type>count</Type>
<Expression>{cd('')}</Expression>
<Condition>{cd(c)}</Condition>
</StatisticsItem>
''' for n, c in stats)
    ps = ''.join(f'<Parameter>\n<Name>{cd(n)}</Name>\n' + ('' if v is None else f'<Value Class="CodeValue">\n<Code>{cd(v)}</Code>\n</Value>\n') + '</Parameter>\n' for n, v in params)
    return frag(f'''<EmbeddedObject>
<Id>0</Id>
<Name>{cd(name)}</Name>
<X>{x}</X><Y>{y}</Y>
<Label><X>10</X><Y>0</Y></Label>
<PublicFlag>false</PublicFlag>
<PresentationFlag>true</PresentationFlag>
<ShowLabel>true</ShowLabel>
<PresentationId>{pres_id}</PresentationId>
<ActiveObjectClass>
<PackageName>{cd(pkg)}</PackageName>
<ClassName>{cd(cls_name)}</ClassName>
</ActiveObjectClass>
<GenericParameterSubstitute>
<GenericParameterSubstituteReference>
<PackageName>{cd(pkg)}</PackageName>
<ClassName>{cd(cls_name)}</ClassName>
<ItemName>{cd(gp_id)}</ItemName>
</GenericParameterSubstituteReference>
</GenericParameterSubstitute>
<Parameters>
{ps}</Parameters>
<ReplicationFlag>{str(population).lower()}</ReplicationFlag>
<Replication Class="CodeValue">
<Code>{cd(count)}</Code>
</Replication>
<CollectionType>ARRAY_LIST_BASED</CollectionType>
{st}<InEnvironment>true</InEnvironment>
{cuv('InitialSpeedCode', speed[0], speed[1], 'SpeedUnits')}<InitialLocationType>AT_ANIMATION_POSITION</InitialLocationType>
<XCode Class="CodeValue">
<Code>{cd('0')}</Code>
</XCode>
<YCode Class="CodeValue">
<Code>{cd('0')}</Code>
</YCode>
<ZCode Class="CodeValue">
<Code>{cd('0')}</Code>
</ZCode>
<ColumnCode Class="CodeValue">
<Code>{cd('0')}</Code>
</ColumnCode>
<RowCode Class="CodeValue">
<Code>{cd('0')}</Code>
</RowCode>
<LatitudeCode Class="CodeValue">
<Code>{cd('0')}</Code>
</LatitudeCode>
<LongitudeCode Class="CodeValue">
<Code>{cd('0')}</Code>
</LongitudeCode>
<LocationNameCode Class="CodeValue">
<Code>{cd('""')}</Code>
</LocationNameCode>
<InitializationType>SPECIFIED_NUMBER</InitializationType>
<InitializationDatabaseTableQuery>
<TableReference>
</TableReference>
</InitializationDatabaseTableQuery>
<InitializationDatabaseType>ONE_AGENT_PER_DATABASE_RECORD</InitializationDatabaseType>
<QuantityColumn>
</QuantityColumn>
</EmbeddedObject>''')


def eo_presentation(pres_id, name, x=0, y=0):
    return frag(f'''<EmbeddedObjectPresentation>
<Id>{pres_id}</Id>
<Name>{cd(name)}</Name>
<X>{x}</X><Y>{y}</Y>
<Label><X>10</X><Y>0</Y></Label>
<PublicFlag>true</PublicFlag>
<PresentationFlag>true</PresentationFlag>
<ShowLabel>false</ShowLabel>
<DrawMode>SHAPE_DRAW_2D3D</DrawMode>
<AsObject>true</AsObject>
<EmbeddedIcon>false</EmbeddedIcon>
<Z>0</Z>
<Rotation>0.0</Rotation>
<DrawingMode>AGENT_CURRENT_POSITION</DrawingMode>
<ScaleType>AUTOMATICALLY_CALCULATED</ScaleType>
<GISScaleForRealEmbeddedObjectPresentationSize>1000</GISScaleForRealEmbeddedObjectPresentationSize>
<GISScaleForFixedEmbeddedObjectPresentationSize>1000000000</GISScaleForFixedEmbeddedObjectPresentationSize>
<Latitude>0.0</Latitude>
<Longitude>0.0</Longitude>
</EmbeddedObjectPresentation>''')


# ---------------------------------------------------------- experiments
UI_PROPS = '''<UIProperty Name="Experiment Progress" Value="false"/>
<UIProperty Name="Simulation Progress" Value="true"/>
<UIProperty Name="Statusbar Events Per Second" Value="false"/>
<UIProperty Name="Statusbar Frames Per Second" Value="false"/>
<UIProperty Name="Statusbar Memory" Value="true"/>
<UIProperty Name="Statusbar Model Date" Value="true"/>
<UIProperty Name="Statusbar Model Step" Value="false"/>
<UIProperty Name="Statusbar Model Time" Value="true"/>
<UIProperty Name="Statusbar Real Time Of Simulation" Value="false"/>
<UIProperty Name="Statusbar Status" Value="true"/>
<UIProperty Name="Toolbar Animation setup" Value="false"/>
<UIProperty Name="Toolbar Execution control" Value="true"/>
<UIProperty Name="Toolbar File" Value="false"/>
<UIProperty Name="Toolbar Model navigation" Value="true"/>
<UIProperty Name="Toolbar Time scale setup" Value="true"/>
<UIProperty Name="Toolbar View" Value="false"/>
'''


def model_time(stop, final_time, initial_date='1765411200000'):
    opt = 'Stop at specified time' if stop else 'Never'
    return (f'<ModelTimeProperties>\n<StopOption>{cd(opt)}</StopOption>\n<InitialDate>{cd(initial_date)}</InitialDate>\n'
            f'<InitialTime>{cd("0.0")}</InitialTime>\n<FinalDate>{cd(initial_date)}</FinalDate>\n'
            f'<FinalTime>{cd(final_time)}</FinalTime>\n</ModelTimeProperties>\n')


def simulation_experiment(ids, main_id, title, params, stop_time=None, seed_type='fixedSeed', real_time_scale='1.0'):
    tid = ids(); bid = ids(); eid = ids()
    ps = ''.join(f'<Parameter>\n<ParameterName>{cd(p)}</ParameterName>\n</Parameter>\n' for p in params)
    return frag(f'''<SimulationExperiment ActiveObjectClassId="{main_id}">
<Id>{eid}</Id>
<Name>{cd('Simulation')}</Name>
<ClientAreaTopLeft><X>0</X><Y>0</Y></ClientAreaTopLeft>
<PresentationTopGroupPersistent>true</PresentationTopGroupPersistent>
<IconTopGroupPersistent>true</IconTopGroupPersistent>
<CommandLineArguments>{cd('')}</CommandLineArguments>
<MaximumMemory>512</MaximumMemory>
<RandomNumberGenerationType>{seed_type}</RandomNumberGenerationType>
<CustomGeneratorCode>new Random()</CustomGeneratorCode>
<SeedValue>1</SeedValue>
<SelectionModeForSimultaneousEvents>LIFO</SelectionModeForSimultaneousEvents>
<VmArgs>{cd('')}</VmArgs>
<LoadRootFromSnapshot>false</LoadRootFromSnapshot>
<SnapshotFile></SnapshotFile>
<Shapes>
{etree.tostring(text(ids, 'text', 40, 30, title, size=24, col='steelBlue'), encoding='unicode')}
</Shapes>
<Controls>
{etree.tostring(button(ids, 'button', 40, 80, 'Run', 'if ( getState() == IDLE )' + chr(10) + 'run();' + chr(10) + 'getPresentation().setPresentable( getEngine().getRoot() );', w=100), encoding='unicode')}
</Controls>
<Parameters>
{ps}</Parameters>
<PresentationProperties EnableAdaptiveFrameManagement="true" EnableAntiAliasing="true" EnableEnhancedModelElementsAnimation="true" ToolbarCustomizableAtRuntime="true">
<Maximized>false</Maximized>
<CloseConfirmation>false</CloseConfirmation>
<EnableZoomAndPanning>true</EnableZoomAndPanning>
<ExecutionMode>{cd('realTimeScaled')}</ExecutionMode>
<CpuRatio>{cd('ratio_1_2')}</CpuRatio>
<Title>{cd(title + ' : Simulation')}</Title>
<FramesPerSecond>{cd('20.0')}</FramesPerSecond>
<RealTimeScale>{real_time_scale}</RealTimeScale>
{UI_PROPS}</PresentationProperties>
{model_time(stop_time is not None, stop_time if stop_time is not None else '100.0')}</SimulationExperiment>''')


def run_configuration(ids, main_id, final_time):
    return frag(f'''<RunConfiguration ActiveObjectClassId="{main_id}">
<Id>{ids()}</Id>
<Name>{cd('RunConfiguration')}</Name>
{model_time(True, final_time)}<AnimationProperties>
<StopNever>true</StopNever>
<ExecutionMode>realTimeScaled</ExecutionMode>
<RealTimeScale>1.0</RealTimeScale>
<EnableZoomAndPanning>true</EnableZoomAndPanning>
<Maximized>false</Maximized>
</AnimationProperties>
<Inputs>
</Inputs>
<Outputs>
</Outputs>
</RunConfiguration>''')


def param_variation(ids, main_id, name, title, param_specs, *, stop_time, after_run='', after_iteration='',
                    before_run=None, variables=(), analysis=(), shapes=(), charts=(), replications=None,
                    parallel=False, seed_type='fixedSeed', number_of_runs=10, initial_setup=None):
    """param_specs: list of (paramId, ('FIXED',) | ('FIXED', expr) | ('RANGE', from, to, step))."""
    free = ''.join(f'<FreeformParamValue>\n<Id>{pid}</Id>\n</FreeformParamValue>\n' for pid, _ in param_specs)
    rng = ''
    for pid, spec in param_specs:
        if spec[0] == 'FIXED':
            ex = '' if len(spec) == 1 else f'<Expression Class="CodeValue">\n<Code>{cd(spec[1])}</Code>\n</Expression>\n'
            rng += f'<RangeVariationParamValue>\n<Id>{pid}</Id>\n<Type>FIXED</Type>\n{ex}</RangeVariationParamValue>\n'
        else:
            _, a, b, s = spec
            rng += (f'<RangeVariationParamValue>\n<Id>{pid}</Id>\n<Type>RANGE</Type>\n'
                    f'<From Class="CodeValue">\n<Code>{cd(a)}</Code>\n</From>\n'
                    f'<To Class="CodeValue">\n<Code>{cd(b)}</Code>\n</To>\n'
                    f'<Step Class="CodeValue">\n<Code>{cd(s)}</Code>\n</Step>\n</RangeVariationParamValue>\n')
    tostr = lambda els: ''.join(etree.tostring(e, encoding='unicode') + '\n' for e in els)
    vars_ = f'<Variables>\n{tostr(variables)}</Variables>\n' if variables else ''
    ad = f'<AnalysisData>\n{tostr(analysis)}</AnalysisData>\n' if analysis else ''
    shp = f'<Shapes>\n{tostr(shapes)}</Shapes>\n'
    ctl = button(ids, 'button', 40, 80, 'Run', 'run();', w=100, enable='getState() == IDLE')
    ch = f'<Charts>\n{tostr(charts)}</Charts>\n' if charts else ''
    br = '' if before_run is None else f'<BeforeSimulationRunCode>{cd(before_run)}</BeforeSimulationRunCode>\n'
    isc = '' if initial_setup is None else f'<InitialSetupCode>{cd(initial_setup)}</InitialSetupCode>\n'
    use_rep = replications is not None
    return frag(f'''<ParamVariationExperiment ActiveObjectClassId="{main_id}">
<Id>{ids()}</Id>
<Name>{cd(name)}</Name>
<ClientAreaTopLeft><X>0</X><Y>0</Y></ClientAreaTopLeft>
<PresentationTopGroupPersistent>true</PresentationTopGroupPersistent>
<IconTopGroupPersistent>true</IconTopGroupPersistent>
<CommandLineArguments>{cd('')}</CommandLineArguments>
{isc}<MaximumMemory>512</MaximumMemory>
<RandomNumberGenerationType>{seed_type}</RandomNumberGenerationType>
<CustomGeneratorCode>new Random()</CustomGeneratorCode>
{br}<AfterSimulationRunCode>{cd(after_run)}</AfterSimulationRunCode>
<SeedValue>1</SeedValue>
<SelectionModeForSimultaneousEvents>LIFO</SelectionModeForSimultaneousEvents>
<VmArgs>{cd('')}</VmArgs>
<LoadRootFromSnapshot>false</LoadRootFromSnapshot>
<SnapshotFile></SnapshotFile>
{vars_}{ad}{shp}<Controls>
{etree.tostring(ctl, encoding='unicode')}
</Controls>
{ch}<AfterIterationCode>{cd(after_iteration)}</AfterIterationCode>
<AllowParallelEvaluations>{str(parallel).lower()}</AllowParallelEvaluations>
<UseFreeformParameters>false</UseFreeformParameters>
<NumberOfRuns>{number_of_runs}</NumberOfRuns>
{free}{rng}{model_time(True, stop_time)}<PresentationProperties EnableAdaptiveFrameManagement="true" EnableAntiAliasing="true" EnableEnhancedModelElementsAnimation="true" ToolbarCustomizableAtRuntime="true">
<Maximized>false</Maximized>
<CloseConfirmation>false</CloseConfirmation>
<EnableZoomAndPanning>true</EnableZoomAndPanning>
<CpuRatio>{cd('ratio_1_2')}</CpuRatio>
<Title>{cd(title)}</Title>
<FramesPerSecond>{cd('20.0')}</FramesPerSecond>
</PresentationProperties>
<ReplicationsProperties>
<UseReplication>{str(use_rep).lower()}</UseReplication>
<FixedReplicationsNumber>true</FixedReplicationsNumber>
<ReplicationPerIteration>{replications or 10}</ReplicationPerIteration>
<MinimumReplication>2</MinimumReplication>
<MaximumReplication>10</MaximumReplication>
<ConfidenceLevel>LEVEL_80</ConfidenceLevel>
<ErrorPercent>0.5</ErrorPercent>
<ExpressionForConfidenceComputation>{cd('0')}</ExpressionForConfidenceComputation>
</ReplicationsProperties>
</ParamVariationExperiment>''')


def child(parent, tag, before=None):
    """Get or create child container <tag>; if creating, insert before the first of `before` tags present."""
    c = parent.find(tag)
    if c is not None:
        return c
    c = etree.Element(tag)
    if before:
        for b in before:
            ref = parent.find(b)
            if ref is not None:
                ref.addprevious(c)
                return c
    parent.append(c)
    return c


def csv_append_java(started_var, filename, header, fields, guard='exportCSV', folder='../results/anylogic'):
    """Java that appends one row to <project>/results/anylogic/<filename> (header + overwrite on first write).
    The model file lives in <project>/model/, which is AnyLogic's working directory for desktop runs."""
    row = ' + "," + '.join(f'({f})' for f in fields)
    g = f'if (!{guard}) return;\n' if guard else ''
    return (f'''{g}try {{
    java.io.File dir = new java.io.File("{folder}");
    dir.mkdirs();
    java.io.File f = new java.io.File(dir, "{filename}");
    boolean append = {started_var};
    java.io.PrintWriter w = new java.io.PrintWriter(new java.io.FileWriter(f, append));
    if (!append) {{
        w.println("{header}");
        traceln("CSV results -> " + f.getAbsolutePath());
    }}
    w.println({row});
    w.close();
    {started_var} = true;
}} catch (Exception e) {{
    traceln("CSV export to {filename} failed: " + e);
}}''')
