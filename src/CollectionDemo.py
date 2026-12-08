# Run with HEC-DSSVue.exe CollectionDemo.py (Jython 2.7).
# Reference: https://www.hec.usace.army.mil/confluence/dssdocs/dssjavaprogrammer/collections
from hec.dssgui import PathnamePanel, SelectionAndFilterPanel
from hec.heclib.dss import DSSPathname, HecDss, HecDssCatalog
from hec.heclib.util import HecTime
from hec.io import TimeSeriesContainer
from java.lang import Runnable
from javax.swing import JScrollPane, SwingUtilities
import os


directory = os.path.dirname(os.path.abspath(
    globals().get("__file__", "CollectionDemo.py")))
dss_filename = os.path.join(directory, "CollectionDemo.dss")
report_filename = os.path.join(directory, "CollectionDemo-output.txt")
output = []


def report(message):
    print(message)
    output.append(message)


class GroupCatalog(Runnable):
    def __init__(self, entries):
        self.entries = entries

    def run(self):
        # Use DSSVue's catalog view without displaying a window.
        panel = PathnamePanel("CollectionDemo",
                              SelectionAndFilterPanel.CONDENSED_GROUP_COLLECTIONS,
                              False, JScrollPane())
        panel.setCondensedCatalog(self.entries, None)
        self.entries = panel.getCondensedCatalog()


def write_member(dss, station, sequence, member_index):
    pathname = "//%s/Flow//1Day/C:%s|ensemble-data/" % (station, sequence)
    report("  %s  recognized=%s" %
           (pathname, DSSPathname.isaCollectionPath(pathname)))
    series = TimeSeriesContainer()
    series.fullName = pathname
    series.interval = 1440
    time = HecTime("01Jan2026", "2400")
    times = []
    values = []
    for day in range(10):
        times.append(time.value())
        values.append(100.0 + member_index * 10.0 + day * 2.0)
        time.add(series.interval)
    series.times = times
    series.values = values
    series.numberValues = len(values)
    series.units = "CFS"
    series.type = "PER-AVER"
    dss.put(series)
    # Read back to check that the generated values were stored.
    stored = dss.get(pathname, True)
    if list(stored.values) != values:
        raise RuntimeError("Read-back mismatch: " + pathname)
    report("    Wrote and read back %d daily values" % stored.numberValues)


collections = [
    ("Station1", ["000001", "000002", "000003"]),
    # Deliberately write these out of order, with gaps.
    ("Station2", ["000042", "000003", "000017"]),
    ("Station3", ["0PER02", "0PER01", "0PER10"]),
]

report("DSS file: " + dss_filename)
dss = HecDss.open(dss_filename)
try:
    for station, sequences in collections:
        report("\nWriting " + station)
        for member_index, sequence in enumerate(sequences):
            write_member(dss, station, sequence, member_index)

finally:
    dss.close()

catalog = HecDssCatalog(dss_filename)
try:
    entries = catalog.getCondensedCatalog("")
    for grouped in [False, True]:
        if grouped:
            grouping = GroupCatalog(entries)
            if SwingUtilities.isEventDispatchThread():
                grouping.run()
            else:
                SwingUtilities.invokeAndWait(grouping)
            entries = grouping.entries
        report("\nCondensed catalog (group collections=%s): %d entries" %
               (grouped, len(entries)))
        for entry in entries:
            report("  " + entry.getNominalPathname())
            if entry.isaCollection():
                members = entry.getCollection()
                report("    %d members:" % members.size())
finally:
    catalog.done()

with open(report_filename, "w") as report_file:
    report_file.write("\n".join(output) + "\n")
print("\nReport saved to " + report_filename)

# Sample output from DSSVue 4.2.4's bundled Jython/HEC-DSS libraries (excerpt):
# All nine members wrote and read back 10 daily values each.
#
# Condensed catalog (group collections=False): 9 entries
#   //Station1/Flow/01Jan2026 - 10Jan2026/1Day/C:000001|ensemble-data/
#   //Station1/Flow/01Jan2026 - 10Jan2026/1Day/C:000002|ensemble-data/
#   //Station1/Flow/01Jan2026 - 10Jan2026/1Day/C:000003|ensemble-data/
#   //Station2/Flow/01Jan2026 - 10Jan2026/1Day/C:000003|ensemble-data/
#   //Station2/Flow/01Jan2026 - 10Jan2026/1Day/C:000017|ensemble-data/
#   //Station2/Flow/01Jan2026 - 10Jan2026/1Day/C:000042|ensemble-data/
#   //Station3/Flow/01Jan2026 - 10Jan2026/1Day/C:0PER01|ensemble-data/
#   //Station3/Flow/01Jan2026 - 10Jan2026/1Day/C:0PER02|ensemble-data/
#   //Station3/Flow/01Jan2026 - 10Jan2026/1Day/C:0PER10|ensemble-data/
#
# Condensed catalog (group collections=True): 3 entries
#   //Station1/Flow/01Jan2026 - 10Jan2026/1Day/C:000001 - 000003|ensemble-data/
#     3 members:
#   //Station2/Flow/01Jan2026 - 10Jan2026/1Day/C:000003 - 000042|ensemble-data/
#     3 members:
#   //Station3/Flow/01Jan2026 - 10Jan2026/1Day/C:0PER01 - 0PER10|ensemble-data/
#     3 members:
