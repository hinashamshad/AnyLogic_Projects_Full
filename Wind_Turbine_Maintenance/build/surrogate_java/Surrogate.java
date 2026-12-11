package wind_turbine_maintenance;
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

enum TransportType { AUTO, AVIA }

class Pop_turbines extends AgentList<Turbine> {
    int NOperating() { return 0; }
    int NScheduled() { return 0; }
    int NFailure() { return 0; }
}
class Pop_trucks extends AgentList<Truck> {
    int NActive() { return 0; }
}
class Pop_helicopters extends AgentList<Helicopter> {
    int NActive() { return 0; }
}
class Main extends Agent {
  public int nHelicopters;
  public void set_nHelicopters(int v) { nHelicopters = v; }
  public int nTrucks;
  public void set_nTrucks(int v) { nTrucks = v; }
  public boolean exportCSV;
  public void set_exportCSV(boolean v) { exportCSV = v; }
  public boolean csvStarted = false;
  public StatisticsDiscrete repairTimeData = new StatisticsDiscrete();
  public MC center;
  public Pop_turbines turbines = new Pop_turbines();
  public Pop_trucks trucks = new Pop_trucks();
  public Pop_helicopters helicopters = new Pop_helicopters();
  // default nHelicopters
  int __s1() {
    return (int)(2);
  }
  // default nTrucks
  int __s2() {
    return (int)(5);
  }
  // default exportCSV
  boolean __s3() {
    return (true);
  }
  // event first
  double __s4() {
    return (double)(24);
  }
  // event recurrence
  double __s5() {
    return (double)(24);
  }
  // event action
  void __s6() {
    exportDaily();
  }
  public void exportDaily() {
    if (!exportCSV) return;
    try {
        java.io.File dir = new java.io.File("../results/anylogic");
        dir.mkdirs();
        java.io.File f = new java.io.File(dir, "wind_simulation_daily.csv");
        boolean append = csvStarted;
        java.io.PrintWriter w = new java.io.PrintWriter(new java.io.FileWriter(f, append));
        if (!append) {
            w.println("time_h,operating,scheduled_service,failure,helicopters_active,trucks_active,queue_auto,queue_avia,repairs,mean_failure_to_repair_h,downtime_share,helicopter_utilization,truck_utilization");
            traceln("CSV results -> " + f.getAbsolutePath());
        }
        w.println((time()) + "," + (turbines.NOperating()) + "," + (turbines.NScheduled()) + "," + (turbines.NFailure()) + "," + (helicopters.NActive()) + "," + (trucks.NActive()) + "," + (center.autoRequests.size()) + "," + (center.aviaRequests.size()) + "," + (repairTimeData.count()) + "," + (repairTimeData.count() > 0 ? repairTimeData.mean() : 0) + "," + (failureFraction()) + "," + (helicopterUtilization()) + "," + (truckUtilization()));
        w.close();
        csvStarted = true;
    } catch (Exception e) {
        traceln("CSV export to wind_simulation_daily.csv failed: " + e);
    }
  }
  public void setTransportBase() {
    center.setXY(500, 300);                 // maintenance centre in the middle of the 100 x 60 km area
    for (Helicopter h : helicopters) {
        h.type = TransportType.AVIA;
        h.setXY(center.getX(), center.getY());
    }
    for (Truck t : trucks) {
        t.type = TransportType.AUTO;
        t.setXY(center.getX(), center.getY());
    }
  }
  public double helicopterUtilization() {
    double s = 0;
    for (Helicopter h : helicopters) s += h.busyTime();
    return helicopters.size() == 0 || time() <= 0 ? 0 : s / (helicopters.size() * time());
  }
  public double truckUtilization() {
    double s = 0;
    for (Truck t : trucks) s += t.busyTime();
    return trucks.size() == 0 || time() <= 0 ? 0 : s / (trucks.size() * time());
  }
  public double failureFraction() {
    double s = 0;
    for (Turbine t : turbines) s += t.downTime();
    return time() <= 0 ? 0 : s / (turbines.size() * time());
  }
  // startup
  void __s7() {
    setTransportBase();
  }
  // turbines count
  int __s8() {
    return (int)(10);
  }
  // turbines stat
  boolean __s9(Turbine item) {
    return (item.inState(item.Operating));
  }
  // turbines stat
  boolean __s10(Turbine item) {
    return (item.inState(item.ScheduledService));
  }
  // turbines stat
  boolean __s11(Turbine item) {
    return (item.inState(item.Failure));
  }
  // trucks count
  int __s12() {
    return (int)(nTrucks);
  }
  // trucks stat
  boolean __s13(Truck item) {
    return (!item.inState(item.AtCenter));
  }
  // helicopters count
  int __s14() {
    return (int)(nHelicopters);
  }
  // helicopters stat
  boolean __s15(Helicopter item) {
    return (!item.inState(item.AtCenter));
  }
  // TextCode
  Object __s16() {
    return ("Mean time from failure to repair: " + (repairTimeData.count() > 0 ? String.format("%.1f", repairTimeData.mean()) : "-") + " h"
    + "   (repairs: " + repairTimeData.count() + ")"
    + "\nActive helicopters: " + helicopters.NActive() + " of " + helicopters.size()
    + "   active trucks: " + trucks.NActive() + " of " + trucks.size()
    + "\nQueued requests: AUTO " + center.autoRequests.size() + ", AVIA " + center.aviaRequests.size()
    + "\nTurbine downtime share: " + String.format("%.1f %%", 100 * failureFraction())
    + "\nHelicopter utilization: " + String.format("%.0f %%", 100 * helicopterUtilization())
    + "   truck utilization: " + String.format("%.0f %%", 100 * truckUtilization()));
  }
  // chart value
  double __s17() {
    return (double)(turbines.NOperating());
  }
  // chart value
  double __s18() {
    return (double)(turbines.NScheduled());
  }
  // chart value
  double __s19() {
    return (double)(turbines.NFailure());
  }
  // chart value
  double __s20() {
    return (double)(helicopters.NActive());
  }
}

class ServiceRequest extends Agent {
  public TransportType type;
  public void set_type(TransportType v) { type = v; }
  public Turbine turbine;
  public void set_turbine(Turbine v) { turbine = v; }
  public double requestTime = 0;
}

class Transport extends Agent {
  public TransportType type;
  public ServiceRequest request;
  public double busyHours = 0;
  public double tripStart = 0;
  public int nJobs = 0;
  public static final State AtCenter = new State();
  public static final State MovingToTurbine = new State();
  public static final State Servicing = new State();
  public static final State MovingToMC = new State();
  // AtCenter EntryAction
  void __s21() {
    // back at the maintenance centre: take the oldest waiting request of my type (FIFO)
    if (type != null && request == null && mainAgent().center != null) {
        LinkedList<ServiceRequest> list = type == TransportType.AUTO
            ? mainAgent().center.autoRequests : mainAgent().center.aviaRequests;
        if (!list.isEmpty()) {
            ServiceRequest r = list.removeFirst();
            r.turbine.sendTransport(this, r);
        }
    }
  }
  // dispatched guard
  boolean __s22(ServiceRequest msg) {
    return (true);
  }
  // dispatched action
  void __s23(ServiceRequest msg) {
    tripStart = time();
    moveTo(msg.turbine.getX(), msg.turbine.getY());
  }
  // arrivedAtTurbine guard
  boolean __s24(Object msg) {
    return (true);
  }
  // serviceDone guard
  boolean __s25(Object msg) {
    return (true);
  }
  // serviceDone timeout
  double __s26(Object msg) {
    return (double)(type == TransportType.AVIA ? uniform(10, 20) : 10);
  }
  // serviceDone action
  void __s27(Object msg) {
    ServiceRequest done = request;
    request = null;
    nJobs++;
    done.turbine.serviceCompleted(done);   // turbine decides what this completion clears
    moveTo(mainAgent().center.getX(), mainAgent().center.getY());
  }
  // arrivedAtCenter guard
  boolean __s28(Object msg) {
    return (true);
  }
  // arrivedAtCenter action
  void __s29(Object msg) {
    busyHours += time() - tripStart;
  }
  public Main mainAgent() {
    return (Main) getOwner();
  }
  public boolean isAvailable() {
    return inState(AtCenter) && request == null;
  }
  public double busyTime() {
    return busyHours + (inState(AtCenter) ? 0 : time() - tripStart);
  }
}

class Truck extends Transport {
  public Main main;
  // startup
  void __s30() {
    type = TransportType.AUTO;
  }
}

class Helicopter extends Transport {
  public Main main;
  // startup
  void __s31() {
    type = TransportType.AVIA;
  }
}

class MC extends Agent {
  public LinkedList<ServiceRequest> autoRequests = new LinkedList<>();
  public LinkedList<ServiceRequest> aviaRequests = new LinkedList<>();
  public Main main;
  public Transport findTransport(ServiceRequest request) {
    if (request.type == TransportType.AUTO) {
        for (Truck t : main.trucks)
            if (t.isAvailable()) return t;          // idle truck at the centre
    } else {
        for (Helicopter h : main.helicopters)
            if (h.isAvailable()) return h;          // idle helicopter at the centre
    }
    return null;                                     // nothing free: caller queues the request
  }
}

class Turbine extends Agent {
  public double MTTF;
  public void set_MTTF(double v) { MTTF = v; }
  public double serviceTimeout;
  public void set_serviceTimeout(double v) { serviceTimeout = v; }
  public boolean operating = true;
  public boolean waitingForService = false;
  public double failTime = 0;
  public double failHours = 0;
  public ServiceRequest activeAutoRequest;
  public ServiceRequest activeAviaRequest;
  public int nFailures = 0;
  public int nScheduled = 0;
  public int nSkippedSchedules = 0;
  public Main main;
  public static final State Operating = new State();
  public static final State ScheduledService = new State();
  public static final State Failure = new State();
  // default MTTF
  double __s32() {
    return (double)(250);
  }
  // default serviceTimeout
  double __s33() {
    return (double)(2*week());
  }
  // Operating EntryAction
  void __s34() {
    operating = true;
    waitingForService = false;
  }
  // ScheduledService EntryAction
  void __s35() {
    operating = true;
    waitingForService = true;
  }
  // Failure EntryAction
  void __s36() {
    operating = false;
    waitingForService = true;
    failTime = time();
    nFailures++;
    sendRequest(TransportType.AVIA);
  }
  // scheduled guard
  boolean __s37(String msg) {
    return (true);
  }
  // scheduled equals
  boolean __s38(String msg) {
    return (msg.equals("scheduled"));
  }
  // scheduled action
  void __s39(String msg) {
    nScheduled++;
    sendRequest(TransportType.AUTO);
  }
  // serviced guard
  boolean __s40(String msg) {
    return (true);
  }
  // serviced equals
  boolean __s41(String msg) {
    return (msg.equals("serviced"));
  }
  // failure guard
  boolean __s42(Object msg) {
    return (true);
  }
  // failure rate
  double __s43(Object msg) {
    return (double)(1 / MTTF);
  }
  // failureWhileWaiting guard
  boolean __s44(Object msg) {
    return (true);
  }
  // failureWhileWaiting rate
  double __s45(Object msg) {
    return (double)(1 / week());
  }
  // repaired guard
  boolean __s46(String msg) {
    return (true);
  }
  // repaired equals
  boolean __s47(String msg) {
    return (msg.equals("repaired"));
  }
  // repaired action
  void __s48(String msg) {
    double dt = time() - failTime;
    failHours += dt;
    main.repairTimeData.add(dt);
  }
  // backToWaiting guard
  boolean __s49(Object msg) {
    return (activeAutoRequest != null);
  }
  // backToWaiting timeout
  double __s50(Object msg) {
    return (double)(1);
  }
  // backToOperating guard
  boolean __s51(Object msg) {
    return (true);
  }
  // backToOperating timeout
  double __s52(Object msg) {
    return (double)(1);
  }
  // event first
  double __s53() {
    return (double)(1 + getIndex() * day());
  }
  // event recurrence
  double __s54() {
    return (double)(serviceTimeout);
  }
  // event action
  void __s55() {
    // one scheduled request at a time; skip this cycle if the previous one is still open
    if (activeAutoRequest == null) statechart.fireEvent("scheduled");
    else nSkippedSchedules++;
  }
  public void sendRequest(TransportType type) {
    ServiceRequest r = new ServiceRequest();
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
        main.center.aviaRequests.addLast(r);
  }
  public void sendTransport(Transport t, ServiceRequest request) {
    t.request = request;                     // reserve the vehicle immediately
    t.statechart.fireEvent(request);         // vehicle leaves on this message
  }
  public void serviceCompleted(ServiceRequest r) {
    // Only the request that is currently open for this turbine may change its state.
    if (r == activeAviaRequest) {
        activeAviaRequest = null;
        statechart.fireEvent("repaired");    // emergency repair finished
    } else if (r == activeAutoRequest) {
        activeAutoRequest = null;
        statechart.fireEvent("serviced");    // scheduled maintenance finished (ignored while in Failure)
    }
  }
  public double downTime() {
    return failHours + (inState(Failure) ? time() - failTime : 0);
  }
  // FillColorCode
  Color __s56() {
    return (operating ? (waitingForService ? yellow : green) : red);
  }
}

class Exp_Simulation extends Experiment<Main> {

  // ActionCode
  void __s57() {
    if ( getState() == IDLE )
    run();
    getPresentation().setPresentable( getEngine().getRoot() );
  }
}

class Exp_HelicopterComparison extends Experiment<Main> {
  public double[] sumRepair = new double[4];
  public double[] sumDown = new double[4];
  public double[] sumHeli = new double[4];
  public double[] sumTruck = new double[4];
  public int[] nRuns = new int[4];
  public boolean runsStarted = false;
  public DataSet resultDS = new DataSet(100);
  public Plot resultPlot = new Plot();
  // AfterSimulationRunCode
  void __s58() {
    int h = root.nHelicopters;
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
    try {
        java.io.File dir = new java.io.File("../results/anylogic");
        dir.mkdirs();
        java.io.File f = new java.io.File(dir, "wind_helicopter_comparison_runs.csv");
        boolean append = runsStarted;
        java.io.PrintWriter w = new java.io.PrintWriter(new java.io.FileWriter(f, append));
        if (!append) {
            w.println("helicopters,trucks,replication,repairs,mean_failure_to_repair_h,downtime_share,helicopter_utilization,truck_utilization,failures,scheduled_services,skipped_schedules");
            traceln("CSV results -> " + f.getAbsolutePath());
        }
        w.println((h) + "," + (root.nTrucks) + "," + (nRuns[h]) + "," + (root.repairTimeData.count()) + "," + (m) + "," + (root.failureFraction()) + "," + (root.helicopterUtilization()) + "," + (root.truckUtilization()) + "," + (nf) + "," + (ns) + "," + (skipped));
        w.close();
        runsStarted = true;
    } catch (Exception e) {
        traceln("CSV export to wind_helicopter_comparison_runs.csv failed: " + e);
    }
  }
  // TextCode
  Object __s59() {
    return (nRuns[1] + nRuns[2] + nRuns[3] == 0 ? "Press Run (3 settings x 10 replications x 8760 h)" :
      "Helicopters | runs | mean failure-to-repair (h) | downtime share | heli util. | truck util."
    + "\n1 | " + nRuns[1] + " | " + String.format("%.1f", sumRepair[1] / max(1, nRuns[1])) + " | " + String.format("%.1f %%", 100 * sumDown[1] / max(1, nRuns[1])) + " | " + String.format("%.0f %%", 100 * sumHeli[1] / max(1, nRuns[1])) + " | " + String.format("%.0f %%", 100 * sumTruck[1] / max(1, nRuns[1]))
    + "\n2 | " + nRuns[2] + " | " + String.format("%.1f", sumRepair[2] / max(1, nRuns[2])) + " | " + String.format("%.1f %%", 100 * sumDown[2] / max(1, nRuns[2])) + " | " + String.format("%.0f %%", 100 * sumHeli[2] / max(1, nRuns[2])) + " | " + String.format("%.0f %%", 100 * sumTruck[2] / max(1, nRuns[2]))
    + "\n3 | " + nRuns[3] + " | " + String.format("%.1f", sumRepair[3] / max(1, nRuns[3])) + " | " + String.format("%.1f %%", 100 * sumDown[3] / max(1, nRuns[3])) + " | " + String.format("%.0f %%", 100 * sumHeli[3] / max(1, nRuns[3])) + " | " + String.format("%.0f %%", 100 * sumTruck[3] / max(1, nRuns[3]))
    + "\nGuide reference (20 runs, Python): 1 heli ~21.8 h, 2 heli ~15.3 h, 3 heli ~14.8 h");
  }
  // EnableExpression
  boolean __s60() {
    return (getState() == IDLE);
  }
  // ActionCode
  void __s61() {
    run();
  }
}
