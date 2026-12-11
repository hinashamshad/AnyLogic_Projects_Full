package bass_diffusion;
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
  public double SalesFromAd;
  public double SalesFromWOM;
  public double PotentialClients;
  public double Clients;
  public double Sales;
  public double ContactRate;
  public void set_ContactRate(double v) { ContactRate = v; }
  public double SalesFraction;
  public void set_SalesFraction(double v) { SalesFraction = v; }
  public double AdEffectiveness;
  public void set_AdEffectiveness(double v) { AdEffectiveness = v; }
  public double TotalPopulation;
  public void set_TotalPopulation(double v) { TotalPopulation = v; }
  public boolean exportCSV;
  public void set_exportCSV(boolean v) { exportCSV = v; }
  public boolean csvStarted = false;
  public DataSet ClientsDS = new DataSet(100);
  public DataSet SalesDS = new DataSet(100);
  // AuxVariable SalesFromAd Formula
  double __s1() {
    return (double)(AdEffectiveness * PotentialClients);
  }
  // AuxVariable SalesFromWOM Formula
  double __s2() {
    return (double)(Clients * ContactRate * SalesFraction * PotentialClients / TotalPopulation);
  }
  // StockVariable PotentialClients InitialValue
  double __s3() {
    return (double)(TotalPopulation);
  }
  // StockVariable Clients InitialValue
  double __s4() {
    return (double)(0);
  }
  // Flow Sales Formula
  double __s5() {
    return (double)(SalesFromAd + SalesFromWOM);
  }
  // default ContactRate
  double __s6() {
    return (double)(100);
  }
  // default SalesFraction
  double __s7() {
    return (double)(0.011);
  }
  // default AdEffectiveness
  double __s8() {
    return (double)(0.015);
  }
  // default TotalPopulation
  double __s9() {
    return (double)(10000);
  }
  // default exportCSV
  boolean __s10() {
    return (true);
  }
  // dataset
  double __s11() {
    return (double)(Clients);
  }
  // dataset
  double __s12() {
    return (double)(Sales);
  }
  // event first
  double __s13() {
    return (double)(0);
  }
  // event recurrence
  double __s14() {
    return (double)(0.1);
  }
  // event action
  void __s15() {
    exportTrajectoryRow();
  }
  public void exportTrajectoryRow() {
    if (!exportCSV) return;
    try {
        java.io.File dir = new java.io.File("../results/anylogic");
        dir.mkdirs();
        java.io.File f = new java.io.File(dir, "bass_simulation_trajectory.csv");
        boolean append = csvStarted;
        java.io.PrintWriter w = new java.io.PrintWriter(new java.io.FileWriter(f, append));
        if (!append) {
            w.println("time_year,potential_clients,clients,sales,sales_from_ad,sales_from_wom,ad_effectiveness,total");
            traceln("CSV results -> " + f.getAbsolutePath());
        }
        w.println((time()) + "," + (PotentialClients) + "," + (Clients) + "," + (Sales) + "," + (SalesFromAd) + "," + (SalesFromWOM) + "," + (AdEffectiveness) + "," + (PotentialClients + Clients));
        w.close();
        csvStarted = true;
    } catch (Exception e) {
        traceln("CSV export to bass_simulation_trajectory.csv failed: " + e);
    }
  }
  // TextCode
  Object __s16() {
    return ("PotentialClients + Clients = " + format(PotentialClients + Clients)
    + "   (TotalPopulation = " + format(TotalPopulation) + ")"
    + "\nConservation error = " + format(abs(PotentialClients + Clients - TotalPopulation))
    + "\nAdEffectiveness now = " + format(AdEffectiveness));
  }
  // EnableExpression
  boolean __s17() {
    return (AdEffectiveness > 0);
  }
  // ActionCode
  void __s18() {
    set_AdEffectiveness(0);
  }
  // chart value
  double __s19() {
    return (double)(PotentialClients);
  }
  // chart value
  double __s20() {
    return (double)(Clients);
  }
  // chart value
  double __s21() {
    return (double)(Sales);
  }
  // chart value
  double __s22() {
    return (double)(SalesFromAd);
  }
  // chart value
  double __s23() {
    return (double)(SalesFromWOM);
  }
}

class Exp_Simulation extends Experiment<Main> {

  // ActionCode
  void __s24() {
    if ( getState() == IDLE )
    	run();
    getPresentation().setPresentable( getEngine().getRoot() );
  }
}

class Exp_AdEffectivenessSweep extends Experiment<Main> {
  public boolean sweepStarted = false;
  public boolean trajStarted = false;
  public DataSet finalClients = new DataSet(100);
  public Plot clientsPlot = new Plot();
  public Plot salesPlot = new Plot();
  public Plot finalClientsPlot = new Plot();
  // AfterSimulationRunCode
  void __s25() {
    DataSet c = new DataSet(200);
    for (int i = 0; i < root.ClientsDS.size(); i++) c.add(root.ClientsDS.getX(i), root.ClientsDS.getY(i));
    DataSet s = new DataSet(200);
    for (int i = 0; i < root.SalesDS.size(); i++) s.add(root.SalesDS.getX(i), root.SalesDS.getY(i));
    String lbl = "Ad=" + format(root.AdEffectiveness);
    clientsPlot.addDataSet(c, lbl);
    salesPlot.addDataSet(s, lbl);
    finalClients.add(root.AdEffectiveness, root.Clients);
    double maxS = 0, tMax = 0;
    for (int i = 0; i < s.size(); i++) if (s.getY(i) > maxS) { maxS = s.getY(i); tMax = s.getX(i); }
    traceln("AdEffectiveness=" + root.AdEffectiveness + "  Clients(10)=" + root.Clients + "  sum=" + (root.Clients + root.PotentialClients));
    try {
        java.io.File dir = new java.io.File("../results/anylogic");
        dir.mkdirs();
        java.io.File f = new java.io.File(dir, "bass_sweep_final.csv");
        boolean append = sweepStarted;
        java.io.PrintWriter w = new java.io.PrintWriter(new java.io.FileWriter(f, append));
        if (!append) {
            w.println("ad_effectiveness,clients_t10,potential_clients_t10,total_t10,max_sales,time_of_max_sales");
            traceln("CSV results -> " + f.getAbsolutePath());
        }
        w.println((root.AdEffectiveness) + "," + (root.Clients) + "," + (root.PotentialClients) + "," + (root.Clients + root.PotentialClients) + "," + (maxS) + "," + (tMax));
        w.close();
        sweepStarted = true;
    } catch (Exception e) {
        traceln("CSV export to bass_sweep_final.csv failed: " + e);
    }
    for (int i = 0; i < c.size(); i++) {
    try {
        java.io.File dir = new java.io.File("../results/anylogic");
        dir.mkdirs();
        java.io.File f = new java.io.File(dir, "bass_sweep_trajectories.csv");
        boolean append = trajStarted;
        java.io.PrintWriter w = new java.io.PrintWriter(new java.io.FileWriter(f, append));
        if (!append) {
            w.println("ad_effectiveness,time_year,clients,sales");
            traceln("CSV results -> " + f.getAbsolutePath());
        }
        w.println((root.AdEffectiveness) + "," + (c.getX(i)) + "," + (c.getY(i)) + "," + (s.getY(i)));
        w.close();
        trajStarted = true;
    } catch (Exception e) {
        traceln("CSV export to bass_sweep_trajectories.csv failed: " + e);
    }
    }
  }
  // TextCode
  Object __s26() {
    return (finalClients.size() == 0 ? "Press Run" : "Runs finished: " + finalClients.size()
    + "\nClients at t=10 with AdEffectiveness = 0: " + format(finalClients.getY(0))
    + "\nClients at t=10 with AdEffectiveness = 0.20: " + format(finalClients.getY(finalClients.size() - 1)));
  }
  // EnableExpression
  boolean __s27() {
    return (getState() == IDLE);
  }
  // ActionCode
  void __s28() {
    run();
  }
}
