package bank_queue;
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

class Main extends Agent {
  public int atmQueueCapacity;
  public void set_atmQueueCapacity(int v) { atmQueueCapacity = v; }
  public int tellerQueueCapacity;
  public void set_tellerQueueCapacity(int v) { tellerQueueCapacity = v; }
  public int nTellers;
  public void set_nTellers(int v) { nTellers = v; }
  public int nArrived = 0;
  public int nToATM = 0;
  public int nToTellersDirect = 0;
  public int nLeaveAfterATM = 0;
  public int nATMToTellers = 0;
  public int nServedATMOnly = 0;
  public int nServedTellers = 0;
  public int nBalkATM = 0;
  public int nBalkTellers = 0;
  public boolean exportCSV;
  public void set_exportCSV(boolean v) { exportCSV = v; }
  public boolean csvStarted = false;
  public HistogramData waitTimeDistr = new HistogramData();
  public HistogramData timeInSystemDistr = new HistogramData();
  public Source<Customer> source;
  public Queue<Customer> queue;
  public Delay<Customer> ATM;
  public Sink<Customer> sink;
  public Service<Customer> service;
  public SelectOutput<Customer> selectOutput;
  public ResourcePool tellers;
  public SelectOutput<Customer> atmQueueCheck;
  public SelectOutput<Customer> afterATM;
  public SelectOutput<Customer> tellerQueueCheck;
  public Sink<Customer> sinkAfterATM;
  public Sink<Customer> balkATM;
  public Sink<Customer> balkTellers;
  // default atmQueueCapacity
  int __s1() {
    return (int)(15);
  }
  // default tellerQueueCapacity
  int __s2() {
    return (int)(20);
  }
  // default nTellers
  int __s3() {
    return (int)(4);
  }
  // default exportCSV
  boolean __s4() {
    return (true);
  }
  // event first
  double __s5() {
    return (double)(60);
  }
  // event recurrence
  double __s6() {
    return (double)(60);
  }
  // event action
  void __s7() {
    exportResults();
  }
  public int customersInBank() {
    return queue.size() + ATM.size() + service.size();
  }
  public void exportResults() {
    if (!exportCSV) return;
    try {
        java.io.File dir = new java.io.File("../results/anylogic");
        dir.mkdirs();
        java.io.File f = new java.io.File(dir, "bank_simulation_hourly.csv");
        boolean append = csvStarted;
        java.io.PrintWriter w = new java.io.PrintWriter(new java.io.FileWriter(f, append));
        if (!append) {
            w.println("time_min,arrived,to_atm,to_tellers_direct,left_after_atm,atm_to_tellers,served_atm_only,served_tellers,balk_atm,balk_tellers,atm_queue_now,teller_queue_now,atm_queue_mean,teller_utilization,time_in_system_mean_min,time_in_system_n");
            traceln("CSV results -> " + f.getAbsolutePath());
        }
        w.println((time()) + "," + (nArrived) + "," + (nToATM) + "," + (nToTellersDirect) + "," + (nLeaveAfterATM) + "," + (nATMToTellers) + "," + (nServedATMOnly) + "," + (nServedTellers) + "," + (nBalkATM) + "," + (nBalkTellers) + "," + (queue.size()) + "," + (service.queueSize()) + "," + (queue.statsSize.mean()) + "," + (tellers.utilization()) + "," + (timeInSystemDistr.mean()) + "," + (timeInSystemDistr.count()));
        w.close();
        csvStarted = true;
    } catch (Exception e) {
        traceln("CSV export to bank_simulation_hourly.csv failed: " + e);
    }
  }
  // source.rate
  double __s8(Customer agent) {
    return (double)(0.75);
  }
  // source.onExit
  void __s9(Customer agent) {
    agent.enteredSystem = time();
    nArrived++;
  }
  // queue.capacity
  double __s10(Customer agent) {
    return (double)(atmQueueCapacity);
  }
  // queue.onEnter
  void __s11(Customer agent) {
    agent.startWaiting=time();
  }
  // queue.onExit
  void __s12(Customer agent) {
    waitTimeDistr.add(time()-agent.startWaiting);
  }
  // ATM.delayTime
  double __s13(Customer agent) {
    return (double)(triangular(1, 2, 4));
  }
  // sink.onEnter
  void __s14(Customer agent) {
    timeInSystemDistr.add(time() - agent.enteredSystem);
    nServedTellers++;
  }
  // service.queueCapacity
  double __s15(Customer agent) {
    return (double)(tellerQueueCapacity);
  }
  // service.delayTime
  double __s16(Customer agent) {
    return (double)(triangular(3, 5, 20));
  }
  // selectOutput.conditionIsProbabilistic
  boolean __s17(Customer agent) {
    return (true);
  }
  // selectOutput.probability
  double __s18(Customer agent) {
    return (double)(0.5);
  }
  // selectOutput.onExitTrue
  void __s19(Customer agent) {
    nToATM++;
  }
  // selectOutput.onExitFalse
  void __s20(Customer agent) {
    nToTellersDirect++;
  }
  // tellers.capacity
  double __s21(Customer agent) {
    return (double)(nTellers);
  }
  // atmQueueCheck.conditionIsProbabilistic
  boolean __s22(Customer agent) {
    return (false);
  }
  // atmQueueCheck.condition
  boolean __s23(Customer agent) {
    return (queue.size() < queue.capacity);
  }
  // afterATM.conditionIsProbabilistic
  boolean __s24(Customer agent) {
    return (true);
  }
  // afterATM.probability
  double __s25(Customer agent) {
    return (double)(0.7);
  }
  // afterATM.onExitTrue
  void __s26(Customer agent) {
    nLeaveAfterATM++;
  }
  // afterATM.onExitFalse
  void __s27(Customer agent) {
    nATMToTellers++;
  }
  // tellerQueueCheck.conditionIsProbabilistic
  boolean __s28(Customer agent) {
    return (false);
  }
  // tellerQueueCheck.condition
  boolean __s29(Customer agent) {
    return (service.queueSize() < tellerQueueCapacity);
  }
  // sinkAfterATM.onEnter
  void __s30(Customer agent) {
    timeInSystemDistr.add(time() - agent.enteredSystem);
    nServedATMOnly++;
  }
  // balkATM.onEnter
  void __s31(Customer agent) {
    nBalkATM++;
  }
  // balkTellers.onEnter
  void __s32(Customer agent) {
    nBalkTellers++;
  }
  // FillColorCode
  Color __s33() {
    return (ATM.size() > 0 ? red : green);
  }
  // TextCode
  Object __s34() {
    return ("Arrived: " + nArrived + "   in bank now: " + customersInBank()
    + "\nRouted to ATM: " + nToATM + "   routed to tellers: " + nToTellersDirect
    + "\nAfter ATM: left " + nLeaveAfterATM + ", to tellers " + nATMToTellers
    + "\nServed: ATM only " + nServedATMOnly + ", tellers " + nServedTellers
    + "\nBalked (queue full): ATM " + nBalkATM + ", tellers " + nBalkTellers
    + "\nAvg ATM queue length: " + format(queue.statsSize.mean())
    + "\nTeller utilization: " + format(tellers.utilization())
    + "\nMean time in system (min): " + format(timeInSystemDistr.mean()));
  }
  // ActionCode
  void __s35() {
    exportResults();
  }
  // bar value
  double __s36() {
    return (double)(tellers.utilization());
  }
  // bar value
  double __s37() {
    return (double)(queue.statsSize.mean());
  }
}

class Customer extends Agent {
  public double startWaiting;
  public void set_startWaiting(double v) { startWaiting = v; }
  public double enteredSystem;
  public void set_enteredSystem(double v) { enteredSystem = v; }
}

class Teller extends Agent {

}

class Exp_Simulation extends Experiment<Main> {

  // ActionCode
  void __s38() {
    if ( getState() == IDLE )
    	run();
    getPresentation().setPresentable( getEngine().getRoot() );
  }
}
